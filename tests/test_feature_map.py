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


SKILL_DIR = paths.REPO_ROOT / ".cursor" / "skills" / "verify-tasks-api"
FEATURE_H2S = [
    "## Sub-features",
    "## How to get to it (user POV)",
    "## Driving it with tools/verify",
    "## Gotchas",
]


def test_verify_skill_feature_files_follow_the_pstack_shape() -> None:
    index = (SKILL_DIR / "features" / "README.md").read_text()
    files = sorted(p for p in (SKILL_DIR / "features").glob("*.md") if p.name != "README.md")
    assert files
    for path in files:
        assert f"](./{path.name})" in index, path.name
        h2s = [line for line in path.read_text().splitlines() if line.startswith("## ")]
        assert h2s == FEATURE_H2S, path.name


def test_verify_skill_covers_every_check_and_endpoint() -> None:
    text = "\n".join(p.read_text() for p in (SKILL_DIR / "features").glob("*.md"))
    missing = [c.name for c in checks.CHECKS if f"`{c.name}`" not in text]
    missing += sorted({c.endpoint for c in checks.CHECKS if f"`{c.endpoint}`" not in text})
    assert missing == []


def test_verify_skill_has_frontmatter() -> None:
    lines = (SKILL_DIR / "SKILL.md").read_text().splitlines()
    assert lines[0] == "---"
    assert "name: verify-tasks-api" in lines[1:4]
