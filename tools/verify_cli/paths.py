from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
OPENAPI_PATH = REPO_ROOT / "docs" / "openapi.yaml"
STATE_DIR = REPO_ROOT / ".verify"
STATE_FILE = STATE_DIR / "server.json"
ARTIFACTS_DIR = REPO_ROOT / "artifacts" / "verify"
