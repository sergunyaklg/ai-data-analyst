from __future__ import annotations

import fnmatch
import time
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
OUT = DIST / "ai-data-analyst-kaggle.zip"

EXCLUDE_DIRS = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "dist",
    "private",
    "runs",
    "venv",
}

EXCLUDE_PATTERNS = {
    ".env",
    ".env.*",
    "*.pyc",
    "*.pyo",
    "*.sqlite",
    "*.duckdb",
    "config.ini",
    "**/config.ini",
}

INCLUDE_ROOT_FILES = {
    ".env.example",
    ".gitignore",
    "AGENTS.md",
    "KAGGLE_SUBMISSION.md",
    "README.md",
    "pyproject.toml",
}

INCLUDE_DIRS = {
    "assets",
    ".github",
    "docs",
    "evals",
    "fixtures",
    "scripts",
    "semantic",
    "specs",
    "src",
    "tests",
}


def main() -> None:
    DIST.mkdir(exist_ok=True)
    out = OUT
    if out.exists():
        try:
            out.unlink()
        except PermissionError:
            out = DIST / f"ai-data-analyst-kaggle-{int(time.time())}.zip"
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in sorted(ROOT.rglob("*")):
            if path.is_dir():
                continue
            rel = path.relative_to(ROOT).as_posix()
            if not _included(rel):
                continue
            if _excluded(path, rel):
                continue
            zf.write(path, rel)
    print(f"Wrote {out.relative_to(ROOT).as_posix()}")
    print(f"Size: {out.stat().st_size / 1024 / 1024:.2f} MB")


def _included(rel: str) -> bool:
    first = rel.split("/", 1)[0]
    return rel in INCLUDE_ROOT_FILES or first in INCLUDE_DIRS


def _excluded(path: Path, rel: str) -> bool:
    parts = set(path.relative_to(ROOT).parts)
    if parts & EXCLUDE_DIRS:
        return True
    return any(fnmatch.fnmatch(rel, pattern) for pattern in EXCLUDE_PATTERNS)


if __name__ == "__main__":
    main()



