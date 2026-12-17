"""Scan source files for environment variable reads."""
from __future__ import annotations

import os
import re
from collections import defaultdict
from pathlib import Path

NAME = r"([A-Za-z_][A-Za-z0-9_]*)"

PATTERNS = [
    re.compile(rf"""os\.(?:getenv|environ\.get|environ\.pop)\(\s*['"]{NAME}['"]"""),
    re.compile(rf"""os\.environ\[\s*['"]{NAME}['"]\s*\]"""),
    re.compile(rf"""process\.env\.{NAME}"""),
    re.compile(rf"""process\.env\[\s*['"]{NAME}['"]\s*\]"""),
    re.compile(rf"""import\.meta\.env\.{NAME}"""),
    re.compile(rf"""os\.(?:Getenv|LookupEnv)\(\s*"{NAME}"\s*\)"""),
    re.compile(rf"""\bENV(?:\.fetch\(|\[)\s*['"]{NAME}['"]"""),
    re.compile(rf"""env::var(?:_os)?\(\s*"{NAME}"\s*\)"""),
    re.compile(rf"""System\.getenv\(\s*"{NAME}"\s*\)"""),
    re.compile(rf"""\bgetenv\(\s*['"]{NAME}['"]\s*\)"""),
]

EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".go", ".rb",
    ".rs", ".java", ".kt", ".php", ".vue", ".svelte",
}
SKIP_DIRS = {
    ".git", "node_modules", "venv", ".venv", "__pycache__", "dist", "build",
    "target", ".next", ".tox", "vendor", ".mypy_cache", ".pytest_cache",
}
MAX_BYTES = 1_000_000


def scan(root: Path) -> dict[str, list[str]]:
    """Return {VAR_NAME: ["path:line", ...]} for env reads found under root."""
    found: dict[str, list[str]] = defaultdict(list)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for filename in filenames:
            path = Path(dirpath) / filename
            if path.suffix not in EXTENSIONS:
                continue
            try:
                if path.stat().st_size > MAX_BYTES:
                    continue
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            rel = path.relative_to(root)
            for lineno, line in enumerate(text.splitlines(), start=1):
                for pattern in PATTERNS:
                    for match in pattern.finditer(line):
                        loc = f"{rel}:{lineno}"
                        if loc not in found[match.group(1)]:
                            found[match.group(1)].append(loc)
    return dict(found)
