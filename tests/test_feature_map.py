from verify_cli import checks, paths

FEATURE_MAP = paths.REPO_ROOT / "docs" / "FEATURE_MAP.md"


def test_feature_map_names_every_smoke_check() -> None:
    text = FEATURE_MAP.read_text()
    missing = [c.name for c in checks.CHECKS if f"`{c.name}`" not in text]
    assert missing == []


def test_feature_map_names_every_checked_endpoint() -> None:
    text = FEATURE_MAP.read_text()
    missing = sorted({c.endpoint for c in checks.CHECKS if f"`{c.endpoint}`" not in text})
    assert missing == []
