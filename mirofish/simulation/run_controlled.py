"""Execute staged isolated interviews with native MiroFish and a new budget."""
import argparse
import asyncio
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import uuid
import urllib.request

from dotenv import load_dotenv
from common import ROOT, read_json, write_json
from controlled_protocol import CONFIG, DECISIONS, PROTOCOL, canonical_decision, prepare_protocol
from controlled_session import observe, verify_observation

sys.path.insert(0, str(ROOT / "analysis"))
from analyze import parse_answer
from evaluate_controlled import evaluate_items, refine_invalid


def validate_preservation():
    for relative, expected in read_json(PROTOCOL / "previous_results_sha256.json").items():
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Resultado anterior alterado: {relative}")


def preflight():
    load_dotenv(ROOT / ".env", override=True)
    config = read_json(CONFIG)
    blockers = []
    for variable in ("LLM_API_KEY", "LLM_MODEL_NAME", "LLM_BASE_URL"):
        if not os.environ.get(variable):
            blockers.append(f"Variável ausente: {variable}")
    if not config["external_calls_enabled"] or config["external_spending_limit"] is None:
        blockers.append("Nova autorização de consumo da segunda etapa pendente.")
    if os.environ.get("LLM_MODEL_NAME") != config["model_name"]:
        blockers.append("Modelo do .env diverge do modelo do protocolo.")
    validate_preservation()
    return config, blockers


def gateway_health():
    with urllib.request.urlopen("http://127.0.0.1:5003/health", timeout=5) as response:
        return json.loads(response.read())


def validate_batch(records, run_dir, personas, plan, classifications):
    by_id = {item["observation_id"]: item for item in plan}
    for record in records:
        item = by_id[record["observation_id"]]
        directory = Path(run_dir) / "observations" / item["observation_id"]
        verify_observation(directory, item, personas[item["persona_id"]])
        if canonical_decision(parse_answer(record["agent_response"]).get("decision")) is None:
            raise ValueError("Estrutura da decisão exige revisão antes de ampliar a execução.")
        classification = classifications[item["scenario_id"]]
        if item["condition"] == "sem_alerta":
            for sequence in record["gateway_request_sequences"]:
                payload = read_json(Path(run_dir) / "llm_gateway" / f"request_{sequence:04d}.json")
                serialized = json.dumps(payload, ensure_ascii=False)
                if "AMPARO" in serialized or classification["title"] in serialized:
                    raise ValueError("Vazamento de informação do alerta no pedido de controle.")
    pairs = {}
    for record in records:
        key = record["repetition_id"], record["persona_id"], record["scenario_id"]
        pairs.setdefault(key, []).append(record)
    for pair in pairs.values():
        if {item["condition"] for item in pair} != {"com_alerta", "sem_alerta"} or len(pair) != 2:
            raise ValueError("Par experimental incompleto ou duplicado.")
        memories = [read_json(Path(run_dir) / "observations" / item["observation_id"] / "initial_memory.json") for item in pair]
        if memories[0] != memories[1]:
            raise ValueError("Contextos iniciais divergentes dentro de um par.")
    return {"status": "passed", "observations": len(records), "complete_pairs": len(pairs),
            "sqlite_verified": len(records), "fresh_contexts_verified": len(records), "control_leakage": 0}


async def collect(plan, config, run_dir, state):
    personas = {p["persona_id"]: p for p in read_json(PROTOCOL / "personas.json")}
    classifications = {p["scenario_id"]: p for p in read_json(PROTOCOL / "classificacoes_amparo.json")}
    records = []
    for repeat in range(1, config["repetitions"] + 1):
        batch = []
        for item in [row for row in plan if row["repetition_id"] == repeat]:
            directory = run_dir / "observations" / item["observation_id"]
            if directory.exists():
                record = read_json(directory / "record.json")
                if record["status"] != "completed":
                    raise ValueError("Observação incompleta exige diagnóstico antes de retomar.")
                verify_observation(directory, item, personas[item["persona_id"]])
                batch.append(record)
                records.append(record)
                continue
            start = gateway_health()["requests"]
            record = await observe(item, personas[item["persona_id"]], config, directory)
            finish = gateway_health()["requests"]
            record.update(run_id=state["run_id"], gateway_request_sequences=list(range(start + 1, finish + 1)))
            write_json(directory / "record.json", record)
            batch.append(record)
            records.append(record)
            state["observations_completed"] = len(records)
            write_json(run_dir / "state.json", state)
            print(f"Observação {len(records)}/54 concluída: {item['observation_id']}", flush=True)
        validation = validate_batch(batch, run_dir, personas, plan, classifications)
        write_json(run_dir / f"validation_R{repeat:02d}.json", validation)
        # Stage R01 must pass before R02/R03 consume additional calls.
        if repeat == 1:
            write_json(run_dir / "stage_a_gate.json", validation)
    return records


def prior_items(config):
    previous = ROOT / "results/runs" / config["previous_run_id"]
    return [{"observation_id": "PILOT_" + row["persona_id"] + "_" + row["scenario_id"],
             "scenario_id": row["scenario_id"], "condition": "com_alerta", "prompt": row["prompt"],
             "agent_response": row["agent_response"]}
            for path in sorted((previous / "interviews").glob("*.json")) for row in [read_json(path)]]


def execute(resume_run=None, review_only=False):
    config, blockers = preflight()
    if blockers:
        raise ValueError("\n".join(blockers))
    plan = prepare_protocol()
    if resume_run:
        run_dir = Path(resume_run).resolve()
        state = read_json(run_dir / "state.json")
        if state["status"] != "failed" and not review_only:
            raise ValueError("Somente execuções interrompidas podem ser retomadas.")
        write_json(run_dir / "attempt_history" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + ".json"), state)
        config = read_json(run_dir / "config.json")
        state.update(status="resuming", error_type=None)
    else:
        run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_controlled_" + uuid.uuid4().hex[:8]
        run_dir = ROOT / "results/segunda_etapa/runs" / run_id
        run_dir.mkdir(parents=True, exist_ok=False)
        for filename in ("personas.json", "cenarios.json", "classificacoes_amparo.json", "planned_observations.json"):
            shutil.copy2(PROTOCOL / filename, run_dir / filename)
        shutil.copy2(CONFIG, run_dir / "config.json")
        shutil.copy2(ROOT / "config/segunda_etapa_rubrica.json", run_dir / "rubric.json")
        state = {"run_id": run_id, "status": "starting", "observations_completed": 0, "paid_evaluations_completed": 0}
    run_id = state["run_id"]
    write_json(run_dir / "state.json", state)
    gateway = None
    gateway_log = (run_dir / "gateway_server.log").open("a", encoding="utf-8")
    try:
        with socket.socket() as connection:
            if connection.connect_ex(("127.0.0.1", 5003)) == 0:
                raise ValueError("A porta 5003 já está em uso.")
        gateway = subprocess.Popen([sys.executable, str(ROOT / "simulation/serve_llm_gateway.py"),
                                    "--config", str(run_dir / "config.json"), "--evidence-dir", str(run_dir / "llm_gateway"), "--port", "5003"],
                                   stdout=gateway_log, stderr=subprocess.STDOUT,
                                   creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        for attempt in range(30):
            if gateway.poll() is not None:
                raise ValueError("Gateway terminou antes da execução.")
            try:
                gateway_health()
                break
            except OSError:
                time.sleep(1)
        else:
            raise ValueError("Gateway não respondeu ao health check.")
        os.environ["LLM_BASE_URL"] = "http://127.0.0.1:5003/v1"
        os.environ["PYTHON_DOTENV_DISABLED"] = "1"
        if review_only:
            records = [read_json(path) for path in (run_dir / "observations").glob("*/record.json")]
            records.sort(key=lambda record: record["presentation_order"])
        else:
            records = asyncio.run(collect(plan, config, run_dir, state))
        state["stage"] = "evaluating"
        write_json(run_dir / "state.json", state)
        from openai import OpenAI
        client = OpenAI(api_key=os.environ["LLM_API_KEY"], base_url=os.environ["LLM_BASE_URL"], timeout=150, max_retries=0)
        items = records + prior_items(config)
        evaluations = read_json(run_dir / "evaluations/automated.json") if review_only else evaluate_items(items, run_dir, config, client)
        evaluations = refine_invalid(items, evaluations, run_dir, config, client)
        state.update(status="completed", paid_evaluations_completed=len(evaluations))
        write_json(ROOT / "results/segunda_etapa/latest_run.json", {"run_id": run_id})
    except Exception as error:
        state.update(status="failed", error_type=type(error).__name__)
        raise
    finally:
        if gateway and gateway.poll() is None:
            gateway.terminate()
            gateway.wait(timeout=15)
        gateway_log.close()
        write_json(run_dir / "state.json", state)
        validate_preservation()
        manifest = {str(path.relative_to(run_dir)): hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in run_dir.rglob("*") if path.is_file() and path.name != "manifest_sha256.json"}
        write_json(run_dir / "manifest_sha256.json", manifest)
        print(f"Registros preservados em {run_dir}", flush=True)
    return run_dir


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--resume-run", type=Path)
    parser.add_argument("--review-only", action="store_true")
    args = parser.parse_args()
    if args.execute:
        if args.review_only and not args.resume_run:
            parser.error("--review-only exige --resume-run")
        execute(args.resume_run, args.review_only)
    else:
        config, blockers = preflight()
        print(json.dumps({"status": "blocked" if blockers else "ready", "blockers": blockers,
                          "initial_observations": 18, "planned_observations": 54, "new_generation_calls": 0}, ensure_ascii=True, indent=2))
