import sys
from pathlib import Path

import yaml

from tasks_api.main import create_app
from tasks_api.settings import Settings

OPENAPI_PATH = Path(__file__).resolve().parents[1] / "docs" / "openapi.yaml"


def render() -> str:
    app = create_app(Settings(db_url="sqlite:///:memory:", log_file=None))
    return yaml.safe_dump(app.openapi(), sort_keys=False, allow_unicode=True)


def main() -> int:
    rendered = render()
    if "--check" in sys.argv:
        if OPENAPI_PATH.read_text() != rendered:
            print("docs/openapi.yaml is stale; run `make openapi`", file=sys.stderr)
            return 1
        return 0
    OPENAPI_PATH.write_text(rendered)
    print(f"wrote {OPENAPI_PATH}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
