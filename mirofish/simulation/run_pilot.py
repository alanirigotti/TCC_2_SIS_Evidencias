"""One official graph/simulation run followed by nine textual interviews."""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import shutil
import sys
import time
import uuid

from common import ROOT, load_inputs, prepare_materials, read_json, write_json

sys.path.insert(0, str(ROOT / "adapters"))
from mirofish_client import MiroFishClient, MiroFishError, redact

REQUIREMENT = (
    "Experimento exploratório textual do AMPARO em português. "
    "Somente P01, P02 e P03 são participantes, do tipo PersonaSintetica. "
    "Cada perfil deve conservar suas características pessoais descritas no documento. "
    "O aplicativo e os cenários são contexto. Use uma rodada Reddit com três participantes. "
    "Após a rodada, cada participante será entrevistado sobre três situações."
)


def wait_for_reddit_round(client, simulation_id, sim_dir, timeout=900):
    # Upstream's single-platform script writes IPC status and stdout, while the
    # HTTP progress counter consumes action_logger events from the parallel script.
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        state = client.request("GET", f"/api/simulation/{simulation_id}/run-status")
        if state.get("runner_status") in ("failed", "stopped", "completed"):
            raise MiroFishError("Processo terminou antes das entrevistas.")
        status_file = sim_dir / "env_status.json"
        log_file = sim_dir / "simulation.log"
        if status_file.exists() and log_file.exists():
            try:
                ipc = read_json(status_file)
            except ValueError:
                ipc = {}
            log = log_file.read_text(encoding="utf-8", errors="replace")
            if ipc.get("status") == "alive" and "Round 1/1" in log:
                return {"confirmed_rounds": 1, "source": "simulation.log + env_status.json", "ipc": ipc, "http_state": state}
        time.sleep(3)
    raise MiroFishError("Tempo limite aguardando a rodada Reddit e seu registro original.")


def preflight():
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env", override=True)
    os.environ["PYTHON_DOTENV_DISABLED"] = "1"
    config, *_ = load_inputs()
    missing = [name for name in ("LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL_NAME", "ZEP_API_KEY") if not os.getenv(name)]
    blockers = [f"Variável ausente: {name}" for name in missing]
    if not config.get("model_name") or config.get("model_name") != os.getenv("LLM_MODEL_NAME"):
        blockers.append("Modelo autorizado precisa corresponder a LLM_MODEL_NAME.")
    if config.get("external_spending_limit") is None:
        blockers.append("Teto de consumo ainda pendente de definição pelo usuário.")
    if not config.get("external_calls_enabled"):
        blockers.append("Configuração de chamadas externas ainda pendente.")
    if config["max_rounds"] != 1 or config["max_interviews"] != 9:
        blockers.append("Este executor implementa somente o piloto de uma rodada e nove entrevistas.")
    return config, blockers


def configure_pilot_ontology(project_id, run_dir):
    # Zep Free supports five custom types. This pilot needs one entity type
    # and one relationship, using the native project's persisted contract.
    sys.path.insert(0, str(ROOT / "vendor/MiroFish/backend"))
    from app.models.project import ProjectManager
    project = ProjectManager.get_project(project_id)
    write_json(run_dir / "ontology_generated.json", project.ontology)
    project.ontology = {
        "entity_types": [{
            "name": "PersonaSintetica",
            "description": "Participante artificial identificado como P01, P02 ou P03.",
            "attributes": [{"name": "profile_details", "type": "text", "description": "Idade, familiaridade e apoio do perfil."}],
            "examples": ["P01", "P02", "P03"],
        }],
        "edge_types": [{
            "name": "PARTICIPATES_WITH",
            "description": "Participantes presentes no mesmo experimento fictício.",
            "source_targets": [{"source": "PersonaSintetica", "target": "PersonaSintetica"}],
            "attributes": [],
        }],
    }
    ProjectManager.save_project(project)
    write_json(run_dir / "ontology_effective.json", project.ontology)


def configure_exact_profiles(simulation_id, run_dir):
    """Use the upstream file contract and serializers after /prepare completes."""
    sys.path.insert(0, str(ROOT / "vendor/MiroFish/backend"))
    from app.services.oasis_profile_generator import OasisAgentProfile
    from app.services.simulation_config_generator import AgentActivityConfig

    _, personas, _, _ = load_inputs()
    sim_dir = ROOT / "vendor/MiroFish/backend/uploads/simulations" / simulation_id
    original = run_dir / "generated_configuration"
    original.mkdir(exist_ok=True)
    for filename in ("state.json", "reddit_profiles.json", "simulation_config.json"):
        if not (original / filename).exists():
            shutil.copy2(sim_dir / filename, original / filename)
    profiles = [
        OasisAgentProfile(
            user_id=p["agent_id"], user_name=p["persona_id"], name=p["persona_id"],
            bio=p["description"], persona=p["description"], age=p["age"],
        ).to_reddit_format() for p in personas
    ]
    for profile in profiles:
        # OASIS requires these keys even when their values are unavailable.
        for field in ("mbti", "gender", "country"):
            profile.setdefault(field, None)
    config = read_json(sim_dir / "simulation_config.json")
    config["agent_configs"] = [
        asdict(AgentActivityConfig(
            agent_id=p["agent_id"], entity_uuid=p["persona_id"],
            entity_name=p["persona_id"], entity_type="PersonaSintetica",
            activity_level=1.0, active_hours=list(range(24)),
        )) for p in personas
    ]
    config["time_config"].update(
        total_simulation_hours=1, minutes_per_round=60,
        agents_per_hour_min=3, agents_per_hour_max=3,
        peak_activity_multiplier=1.0, off_peak_activity_multiplier=1.0,
    )
    # Scenario alerts enter only the interviews, preventing disclosure of all cases beforehand.
    config["event_config"] = {"initial_posts": [], "scheduled_events": [], "hot_topics": [], "narrative_direction": ""}
    config["llm_model"] = os.environ["LLM_MODEL_NAME"]
    config["generation_reasoning"] = "Perfis e limites fixados pelo protocolo experimental AMPARO."
    state = read_json(sim_dir / "state.json")
    state.update(profiles_count=3, status="ready", error=None)
    write_json(sim_dir / "reddit_profiles.json", profiles)
    write_json(sim_dir / "simulation_config.json", config)
    write_json(sim_dir / "state.json", state)
    effective = run_dir / "effective_configuration"
    effective.mkdir(exist_ok=True)
    for filename in ("state.json", "reddit_profiles.json", "simulation_config.json"):
        shutil.copy2(sim_dir / filename, effective / filename)
    return sim_dir


def snapshot_inputs(run_dir):
    inputs = run_dir / "inputs"
    inputs.mkdir()
    for relative in (
        "config/experiment_config.json", "config/planned_combinations.json",
        "personas/personas.json", "scenarios/cenarios.json", "scenarios/gabarito.json",
        "scenarios/classificacoes_amparo.json", "seeds/contexto_amparo.md",
    ):
        shutil.copy2(ROOT / relative, inputs / Path(relative).name)
    write_json(inputs / "simulation_requirement.json", {"text": REQUIREMENT})


def preserve_simulation(sim_dir, run_dir):
    if sim_dir is None:
        return
    for path in sim_dir.rglob("*"):
        if not path.is_file() or path.suffix not in (".json", ".jsonl", ".log", ".csv", ".db", ".sqlite"):
            continue
        destination = run_dir / "raw_simulation" / path.relative_to(sim_dir)
        destination.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix in (".db", ".sqlite"):
            import sqlite3
            with sqlite3.connect(path) as source, sqlite3.connect(destination) as target:
                source.backup(target)
        else:
            text = redact(path.read_text(encoding="utf-8", errors="replace"))
            destination.write_text(text, encoding="utf-8")


def execute(resume_run=None):
    config, blockers = preflight()
    if blockers:
        raise MiroFishError("\n".join(blockers))
    plan = prepare_materials()
    if resume_run:
        run_dir = Path(resume_run).resolve()
        state = read_json(run_dir / "state.json")
        if state["status"] != "failed" or not state.get("simulation_id") or (run_dir / "completed_round.json").exists():
            raise MiroFishError("Retomada automática disponível apenas para falha anterior à rodada em ambiente preparado.")
        attempt = run_dir / "startup_attempts" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        attempt.mkdir(parents=True, exist_ok=False)
        write_json(attempt / "state.json", state)
        if (run_dir / "raw_simulation").exists():
            shutil.copytree(run_dir / "raw_simulation", attempt / "raw_simulation")
        state.update(status="resuming", error=None, error_type=None)
        sim_id = state["simulation_id"]
        sim_dir = ROOT / "vendor/MiroFish/backend/uploads/simulations" / sim_id
    else:
        run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid.uuid4().hex[:8]
        run_dir = ROOT / "results/runs" / run_id
        run_dir.mkdir(parents=True, exist_ok=False)
        snapshot_inputs(run_dir)
        state = {"run_id": run_id, "status": "starting", "model_name": config["model_name"], "completed_interviews": 0}
        sim_id = None
        sim_dir = None
    run_id = state["run_id"]
    client = MiroFishClient(run_dir / "http")
    started = False
    try:
        if not sim_id:
            with (ROOT / "seeds/contexto_amparo.md").open("rb") as handle:
                project = client.request(
                    "POST", "/api/graph/ontology/generate",
                    files={"files": ("contexto_amparo.md", handle, "text/markdown")},
                    form={"project_name": run_id, "simulation_requirement": REQUIREMENT},
                )
            state["project_id"] = project["project_id"]
            write_json(run_dir / "state.json", state)
            configure_pilot_ontology(state["project_id"], run_dir)
            task = client.request("POST", "/api/graph/build", {"project_id": state["project_id"], "chunk_size": 8000, "chunk_overlap": 0})
            client.wait_for("GET", "/api/graph/task/" + task["task_id"])
            simulation = client.request("POST", "/api/simulation/create", {
                "project_id": state["project_id"], "enable_twitter": False, "enable_reddit": True,
            })
            sim_id = simulation["simulation_id"]
            sim_dir = ROOT / "vendor/MiroFish/backend/uploads/simulations" / sim_id
            state["simulation_id"] = sim_id
            write_json(run_dir / "state.json", state)
            entities = client.request("GET", f"/api/simulation/entities/{simulation['graph_id']}?entity_types=PersonaSintetica&enrich=false")
            if entities.get("filtered_count") != 3:
                raise MiroFishError("O grafo precisa conter exatamente três entidades PersonaSintetica. Confira o contexto e os registros.")
            prepared = client.request("POST", "/api/simulation/prepare", {
                "simulation_id": sim_id, "entity_types": ["PersonaSintetica"],
                "use_llm_for_profiles": False, "parallel_profile_count": 1,
            })
            if prepared.get("status") != "ready":
                client.wait_for("POST", "/api/simulation/prepare/status", {"task_id": prepared["task_id"]})
        sim_dir = configure_exact_profiles(sim_id, run_dir)
        started = True
        client.request("POST", "/api/simulation/start", {
            "simulation_id": sim_id, "platform": "reddit", "max_rounds": 1,
            "enable_graph_memory_update": False, "force": False,
        })
        status = wait_for_reddit_round(client, sim_id, sim_dir)
        write_json(run_dir / "completed_round.json", status)
        environment = client.request("POST", "/api/simulation/env-status", {"simulation_id": sim_id})
        if not environment.get("env_alive"):
            raise MiroFishError("Ambiente de entrevistas indisponível após a rodada.")
        for combination in plan:
            reply = client.request("POST", "/api/simulation/interview", {
                "simulation_id": sim_id, "agent_id": combination["agent_id"],
                "prompt": combination["prompt"], "platform": "reddit", "timeout": 120,
            })
            result = reply.get("result") or {}
            record = {
                **combination, "run_id": run_id, "model_name": config["model_name"],
                "timestamp": reply.get("timestamp"), "agent_response": result.get("response"),
                "mirofish_reply": reply,
            }
            write_json(run_dir / "interviews" / f"{combination['persona_id']}_{combination['scenario_id']}.json", redact(record))
            if record["agent_response"]:
                state["completed_interviews"] += 1
            write_json(run_dir / "state.json", state)
        state["status"] = "completed" if state["completed_interviews"] == 9 else "incomplete"
    except Exception as error:
        state.update(status="failed", error_type=type(error).__name__, error=redact(str(error)))
        raise
    finally:
        if started:
            try:
                client.request("POST", "/api/simulation/close-env", {"simulation_id": sim_id})
            except MiroFishError:
                try:
                    client.request("POST", "/api/simulation/stop", {"simulation_id": sim_id})
                    state["environment_close"] = "stopped_after_close_failure"
                except MiroFishError:
                    state["environment_close"] = "failed_requires_inspection"
        try:
            preserve_simulation(sim_dir, run_dir)
        except Exception as error:
            state["snapshot_error"] = type(error).__name__
        gateway_evidence = ROOT / "results/evidence/llm_gateway"
        if gateway_evidence.exists():
            shutil.copytree(gateway_evidence, run_dir / "llm_gateway", dirs_exist_ok=True)
        write_json(run_dir / "state.json", state)
        sys.path.insert(0, str(ROOT / "analysis"))
        from analyze import analyze
        analyze(run_dir)
        if state["status"] == "completed":
            write_json(ROOT / "results/latest_run.json", {"run_id": run_id})
            for filename in ("piloto_resultados.json", "piloto_resultados.csv", "indicadores.json"):
                shutil.copy2(run_dir / "normalized" / filename, ROOT / "results" / filename)
        manifest = {str(path.relative_to(run_dir)): hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in run_dir.rglob("*") if path.is_file() and path.name != "manifest_sha256.json"}
        write_json(run_dir / "manifest_sha256.json", manifest)
        print(f"Registros preservados em {run_dir}")
    return run_dir


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true", help="Executar o piloto com a configuração externa autorizada.")
    parser.add_argument("--resume-run", type=Path, help="Retomar uma falha de inicialização preservando o grafo preparado.")
    args = parser.parse_args()
    if args.execute:
        execute(args.resume_run)
    else:
        _, blockers = preflight()
        prepare_materials()
        write_json(ROOT / "results/preflight.json", {"status": "blocked" if blockers else "ready", "blockers": blockers, "external_calls": 0})
        print("\n".join(blockers) if blockers else "Pré-verificação concluída.")
