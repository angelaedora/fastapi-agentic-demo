import io
import tokenize
from pathlib import Path

from verify_cli.paths import REPO_ROOT

ALLOWED_COMMENT_PREFIXES = ("# noqa", "# type: ignore")


def comments_in(path: Path) -> list[str]:
    tokens = tokenize.generate_tokens(io.StringIO(path.read_text()).readline)
    return [
        f"{path.relative_to(REPO_ROOT)}:{tok.start[0]}: {tok.string}"
        for tok in tokens
        if tok.type == tokenize.COMMENT and not tok.string.startswith(ALLOWED_COMMENT_PREFIXES)
    ]


def test_no_explanatory_comments_in_src() -> None:
    offenders = [c for p in sorted((REPO_ROOT / "src").rglob("*.py")) for c in comments_in(p)]
    assert offenders == [], "Delete these comments; rename or add a test instead."
