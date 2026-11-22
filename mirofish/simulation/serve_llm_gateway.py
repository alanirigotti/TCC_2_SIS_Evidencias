"""Forward real OpenAI calls with persistent conservative spending accounting."""
from datetime import datetime, timezone
import argparse
import hmac
import json
import os
from pathlib import Path
from threading import Lock

from dotenv import load_dotenv
from flask import Flask, jsonify, request
import requests

from common import ROOT, read_json, write_json


def create_gateway(evidence_dir=None, config_path=None):
    load_dotenv(ROOT / ".env", override=True)
    config = read_json(config_path or ROOT / "config/experiment_config.json")
    limits = config["openai_guard"]
    evidence = Path(evidence_dir) if evidence_dir else ROOT / "results/evidence/llm_gateway"
    evidence.mkdir(parents=True, exist_ok=True)
    ledger_file = evidence / "usage.json"
    ledger = read_json(ledger_file) if ledger_file.exists() else {"requests": [], "accounted_usd": 0.0}
    ceiling = min(limits["operational_limit_usd"], config["external_spending_limit"]["amount"])
    api_key = os.environ["LLM_API_KEY"]
    upstream_url = os.environ["LLM_BASE_URL"].rstrip("/")
    lock = Lock()
    session = requests.Session()
    session.trust_env = False
    app = Flask(__name__)

    def safe(value):
        text = json.dumps(value, ensure_ascii=False)
        for name in ("LLM_API_KEY", "ZEP_API_KEY"):
            if os.getenv(name):
                text = text.replace(os.environ[name], "[REDACTED]")
        return json.loads(text)

    @app.get("/health")
    def health():
        return {"status": "ok", "model": config["model_name"], "accounted_usd": ledger["accounted_usd"],
                "operational_limit_usd": ceiling, "requests": len(ledger["requests"])}

    @app.post("/v1/chat/completions")
    def complete():
        if not hmac.compare_digest(request.headers.get("Authorization", ""), "Bearer " + api_key):
            return jsonify(error={"message": "Local gateway authentication failed."}), 401
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict) or payload.get("model") != config["model_name"] or payload.get("stream"):
            return jsonify(error={"message": "Gateway supports the configured model and nonstreaming requests."}), 400
        requested = payload.get("max_tokens") or limits["max_output_tokens"]
        payload["max_tokens"] = min(int(requested), limits["max_output_tokens"])
        # UTF-8 bytes plus overhead deliberately overestimate text/tool tokens.
        input_bound = len(json.dumps(payload, ensure_ascii=False).encode("utf-8")) + 4096
        worst_cost = (input_bound * limits["input_usd_per_million"] + payload["max_tokens"] * limits["output_usd_per_million"]) / 1_000_000
        with lock:
            if len(ledger["requests"]) >= limits["max_requests"] or ledger["accounted_usd"] + worst_cost > ceiling:
                return jsonify(error={"message": "Conservative experiment budget exhausted."}), 402
            sequence = len(ledger["requests"]) + 1
            entry = {"sequence": sequence, "timestamp": datetime.now(timezone.utc).isoformat(),
                     "reserved_usd": worst_cost, "accounted_usd": worst_cost, "status": "reserved"}
            ledger["requests"].append(entry)
            ledger["accounted_usd"] += worst_cost
            write_json(ledger_file, ledger)
        write_json(evidence / f"request_{sequence:04d}.json", safe(payload))
        try:
            response = session.post(upstream_url + "/chat/completions", json=payload,
                                    headers={"Authorization": "Bearer " + api_key}, timeout=(15, 150))
            data = response.json()
            usage = data.get("usage") or {}
            cost = worst_cost
            if response.ok and "prompt_tokens" in usage and "completion_tokens" in usage:
                cost = (usage["prompt_tokens"] * limits["input_usd_per_million"] + usage["completion_tokens"] * limits["output_usd_per_million"]) / 1_000_000
            elif 400 <= response.status_code < 500:
                cost = 0.0
            with lock:
                ledger["accounted_usd"] += cost - entry["accounted_usd"]
                entry.update(status="returned", http_status=response.status_code, usage=usage, accounted_usd=cost)
                write_json(ledger_file, ledger)
            write_json(evidence / f"response_{sequence:04d}.json", safe(data))
            return jsonify(data), response.status_code
        except Exception as error:
            with lock:
                entry.update(status="uncertain", error_type=type(error).__name__)
                write_json(ledger_file, ledger)
            return jsonify(error={"message": "Provider transport failure, budget reservation retained."}), 502

    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path)
    parser.add_argument("--evidence-dir", type=Path)
    parser.add_argument("--port", type=int, default=5002)
    args = parser.parse_args()
    create_gateway(args.evidence_dir, args.config).run(host="127.0.0.1", port=args.port, debug=False, use_reloader=False, threaded=True)
