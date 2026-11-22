"""Initialize fresh native MiroFish/OASIS interview environments."""
import asyncio
import json
from datetime import datetime, timezone
import os
from pathlib import Path
import random
import sqlite3
import sys

from common import ROOT, read_json, write_json


def load_native_runtime():
    backend = ROOT / "vendor/MiroFish/backend"
    sys.path.insert(0, str(backend / "scripts"))
    sys.path.insert(0, str(backend))
    import run_reddit_simulation as native
    from app.services.oasis_profile_generator import OasisAgentProfile
    from app.api.simulation import optimize_interview_prompt
    return native, OasisAgentProfile, optimize_interview_prompt


async def observe(observation, persona, config, directory, generate=True):
    directory = Path(directory).resolve()
    directory.mkdir(parents=True, exist_ok=False)
    previous_cwd = Path.cwd()
    os.chdir(directory)
    environment = None
    try:
        native, profile_class, optimize = load_native_runtime()
        native.setup_oasis_logging(str(directory / "log"))
        random.seed(observation["seed"])
        import numpy
        numpy.random.seed(observation["seed"])
        profile = profile_class(
            user_id=0, user_name=persona["persona_id"], name=persona["persona_id"],
            bio=persona["description"], persona=persona["description"], age=persona["age"],
        ).to_reddit_format()
        for field in ("mbti", "gender", "country"):
            profile.setdefault(field, None)
        # OASIS 0.2.5 opens this file with the Windows default encoding.
        # ASCII JSON escapes preserve the exact UTF-8 persona after decoding.
        (directory / "reddit_profiles.json").write_text(json.dumps([profile], ensure_ascii=True, indent=2), encoding="ascii")
        runner_config = {"simulation_id": observation["observation_id"], "llm_model": config["model_name"],
                         "event_config": {"initial_posts": []}, "time_config": {}, "agent_configs": []}
        write_json(directory / "simulation_config.json", runner_config)
        runner = native.RedditSimulationRunner(str(directory / "simulation_config.json"), wait_for_commands=False)
        model = runner._create_model()
        model.model_config_dict.update(seed=observation["seed"], temperature=config["temperature"], max_tokens=1200)
        graph = await native.generate_reddit_agent_graph(
            profile_path=str(directory / "reddit_profiles.json"), model=model,
            available_actions=runner.AVAILABLE_ACTIONS,
        )
        environment = native.oasis.make(agent_graph=graph, platform=native.oasis.DefaultPlatformType.REDDIT,
                                        database_path=str(directory / "reddit_simulation.db"), semaphore=1)
        await environment.reset()
        agent = graph.get_agent(0)
        if persona["description"] not in agent.system_message.content:
            raise ValueError("Texto da persona alterado ao carregar o perfil no OASIS.")
        context, _ = agent.memory.get_context()
        if agent.interview_record or any(message["role"] != "system" for message in context):
            raise ValueError("Contexto inicial contém memória de interação ou gravação de entrevistas ativada.")
        write_json(directory / "initial_memory.json", {"messages": context, "interview_record": agent.interview_record,
                                                       "system_message": agent.system_message.content})
        result = {**observation, "engine_agent_id": 0, "model_name": config["model_name"],
                  "memory_config": config["isolation"], "temperature": config["temperature"],
                  "timestamp": datetime.now(timezone.utc).isoformat(), "agent_response": None,
                  "status": "initialized", "native_handler": "run_reddit_simulation.IPCHandler.handle_interview"}
        if generate:
            actual_prompt = optimize(observation["prompt"])
            write_json(directory / "interview_command.json", {"command_id": observation["observation_id"], "agent_id": 0, "prompt": actual_prompt})
            handler = native.IPCHandler(str(directory), environment, graph)
            ok = await asyncio.wait_for(handler.handle_interview(observation["observation_id"], 0, actual_prompt), timeout=180)
            response = read_json(directory / "ipc_responses" / (observation["observation_id"] + ".json"))
            answer = (response.get("result") or {}).get("response")
            if not ok or not isinstance(answer, str) or not answer.strip():
                raise ValueError("Entrevista nativa terminou sem resposta válida.")
            result.update(agent_response=answer, actual_prompt=actual_prompt, status="completed")
        write_json(directory / "record.json", result)
        return result
    finally:
        if environment is not None:
            await environment.close()
        os.chdir(previous_cwd)


def verify_observation(directory, observation, persona):
    directory = Path(directory)
    profile = read_json(directory / "reddit_profiles.json")[0]
    if profile["persona"] != persona["description"] or profile["age"] != persona["age"]:
        raise ValueError("Atributos de persona divergentes.")
    record = read_json(directory / "record.json")
    if record["observation_id"] != observation["observation_id"]:
        raise ValueError("Identificador de observação divergente.")
    with sqlite3.connect("file:" + (directory / "reddit_simulation.db").resolve().as_posix() + "?mode=ro", uri=True) as database:
        rows = database.execute("SELECT info FROM trace WHERE action='interview'").fetchall()
        if len(rows) != 1:
            raise ValueError("Cada ambiente deve conter exatamente uma entrevista.")
        import json
        original = json.loads(rows[0][0])
        if original["response"] != record["agent_response"] or original["prompt"] != record["actual_prompt"]:
            raise ValueError("Dados consolidados divergentes do SQLite original.")
    return True
