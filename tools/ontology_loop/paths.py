from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
KIT_DIRNAME = "ontology"
APP_DIRNAME = "tasks-app"
CACHE_DIRNAME = ".ontology-cache"
NAMESPACE = "https://github.com/angelaedora/fastapi-agentic-demo/ontology/tasks-app#"
ONTOLOGY_IRI = "https://github.com/angelaedora/fastapi-agentic-demo/ontology/tasks-app"


@dataclass(frozen=True)
class Layout:
    root: Path

    @property
    def kit(self) -> Path:
        return self.root / KIT_DIRNAME

    @property
    def app(self) -> Path:
        return self.kit / APP_DIRNAME

    @property
    def core(self) -> Path:
        return self.app / "core.ttl"

    @property
    def ontology(self) -> Path:
        return self.app / "ontology.ttl"

    @property
    def registry(self) -> Path:
        return self.app / "learned.json"

    @property
    def config(self) -> Path:
        return self.app / "loop.toml"

    @property
    def changelog(self) -> Path:
        return self.app / "CHANGELOG.md"

    @property
    def validator(self) -> Path:
        return self.kit / "validate.py"

    @property
    def cache(self) -> Path:
        return self.root / CACHE_DIRNAME
