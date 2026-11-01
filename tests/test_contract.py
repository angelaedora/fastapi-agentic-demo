import export_openapi
from verify_cli import checks
from verify_cli.contract import Contract
from verify_cli.paths import OPENAPI_PATH, REPO_ROOT


def test_committed_openapi_matches_the_app() -> None:
    assert OPENAPI_PATH.read_text() == export_openapi.render(), "run `make openapi`"


def test_every_operation_has_a_smoke_check_and_vice_versa() -> None:
    assert checks.coverage(Contract(OPENAPI_PATH)) == {
        "unchecked_operations": [],
        "checks_without_operation": [],
    }


def test_readme_and_feature_map_document_every_operation() -> None:
    readme = (REPO_ROOT / "README.md").read_text()
    feature_map = (REPO_ROOT / "docs" / "FEATURE_MAP.md").read_text()
    for operation in Contract(OPENAPI_PATH).operations():
        assert f"`{operation}`" in readme, operation
        assert f"`{operation}`" in feature_map, operation
