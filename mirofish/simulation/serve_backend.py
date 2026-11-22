"""Start the upstream application factory on loopback for local verification."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vendor/MiroFish/backend"))

from dotenv import load_dotenv

# Load only the dedicated experiment file, then disable parent-directory discovery.
load_dotenv(ROOT / ".env", override=True)
os.environ["PYTHON_DOTENV_DISABLED"] = "1"
os.environ["FLASK_DEBUG"] = "False"
os.environ["PYTHONUNBUFFERED"] = "1"
os.environ["LLM_BASE_URL"] = "http://127.0.0.1:5002/v1"

from app import create_app
from app.config import Config

if __name__ == "__main__":
    missing = [name for name in ("LLM_API_KEY", "ZEP_API_KEY") if not getattr(Config, name)]
    print("Missing configuration names: " + ", ".join(missing), flush=True)
    app = create_app()
    app.run(host="127.0.0.1", port=5001, debug=False, use_reloader=False, threaded=True)
