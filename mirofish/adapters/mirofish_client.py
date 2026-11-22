"""HTTP contracts inspected at upstream commit 7657031."""
import json
import os
import time
from pathlib import Path

import requests


class MiroFishError(RuntimeError):
    pass


def redact(value):
    text = json.dumps(value, ensure_ascii=False)
    for name in ("LLM_API_KEY", "ZEP_API_KEY", "LLM_BOOST_API_KEY"):
        secret = os.environ.get(name)
        if secret:
            text = text.replace(secret, "[REDACTED]")
    return json.loads(text)


class MiroFishClient:
    def __init__(self, evidence_dir, base_url="http://127.0.0.1:5001"):
        self.base_url = base_url.rstrip("/")
        self.evidence_dir = Path(evidence_dir)
        self.evidence_dir.mkdir(parents=True, exist_ok=True)
        self.session = requests.Session()
        self.session.trust_env = False
        self.session.headers["Accept-Language"] = "pt"
        self.sequence = max((int(path.stem.split("_")[1]) for path in self.evidence_dir.glob("http_*.json")), default=0)

    def request(self, method, path, payload=None, files=None, form=None):
        self.sequence += 1
        record = {"method": method, "path": path, "request": payload or form}
        try:
            response = self.session.request(
                method, self.base_url + path, json=payload,
                files=files, data=form, timeout=(10, 180),
            )
            record["status_code"] = response.status_code
            try:
                data = response.json()
            except ValueError:
                record["response_text"] = response.text
                raise MiroFishError("Resposta HTTP sem JSON válido.") from None
            record["response"] = data
            if not isinstance(data, dict):
                raise MiroFishError("Resposta JSON com contrato inesperado.")
            if not response.ok or data.get("success") is False:
                raise MiroFishError(f"MiroFish falhou em {path}, HTTP {response.status_code}.")
            return data.get("data", data)
        except requests.RequestException as error:
            record["transport_error_type"] = type(error).__name__
            raise MiroFishError(f"Falha de transporte em {path}. Operação sem repetição automática.") from None
        finally:
            target = self.evidence_dir / f"http_{self.sequence:04d}.json"
            target.write_text(json.dumps(redact(record), ensure_ascii=False, indent=2), encoding="utf-8")

    def wait_for(self, method, path, payload=None, field="status", completed=("completed", "ready"), timeout=900):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            data = self.request(method, path, payload)
            if data.get(field) in completed:
                return data
            if data.get(field) in ("failed", "error", "stopped") or data.get("runner_status") in ("failed", "stopped"):
                raise MiroFishError(f"Etapa {path} terminou em falha.")
            time.sleep(3)
        raise MiroFishError(f"Tempo limite em {path}. Consulte os registros antes de repetir.")
