"""Command line interface."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .parser import parse_env
from .scanner import scan

DEFAULT_IGNORE = {
    "NODE_ENV", "PATH", "HOME", "USER", "PWD", "SHELL", "TERM", "LANG",
    "CI", "TZ", "TMPDIR", "HOSTNAME",
}


def analyze(root: Path, example: str, env: str, ignore: set[str]) -> dict:
    used = {k: v for k, v in scan(root).items() if k not in ignore}
    example_path, env_path = root / example, root / env
    documented = (
        {k for k in parse_env(example_path.read_text(encoding="utf-8")) if k not in ignore}
        if example_path.exists() else set()
    )
    env_present = env_path.exists()
    local = (
        {k for k in parse_env(env_path.read_text(encoding="utf-8")) if k not in ignore}
        if env_present else set()
    )
    return {
        "example_found": example_path.exists(),
        "env_found": env_present,
        "undocumented": {k: used[k] for k in sorted(set(used) - documented)},
        "unused": sorted(documented - set(used)),
        "unset": sorted(documented - local) if env_present else [],
        "extra": sorted(local - documented) if env_present else [],
    }


def render_text(report: dict) -> str:
    lines: list[str] = []
    if not report["example_found"]:
        lines.append("warning: example file not found; every variable counts as undocumented")
    if report["undocumented"]:
        lines.append("Used in code but missing from the example file:")
        for name, locs in report["undocumented"].items():
            lines.append(f"  {name}  ({', '.join(locs[:3])}{', ...' if len(locs) > 3 else ''})")
    for key, title in (
        ("unset", "Documented but not set in your env file:"),
        ("unused", "Documented but never read in code (stale?):"),
        ("extra", "Set in your env file but not documented:"),
    ):
        if report[key]:
            lines.append(title)
            lines.extend(f"  {name}" for name in report[key])
    return "\n".join(lines) if lines else "No drift detected."


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="envdrift", description=__doc__)
    p.add_argument("path", nargs="?", default=".", help="project root (default: .)")
    p.add_argument("--example", default=".env.example", help="example env file name")
    p.add_argument("--env", default=".env", help="local env file name")
    p.add_argument("--ignore", action="append", default=[], metavar="VAR",
                   help="variable to ignore (repeatable)")
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--strict", action="store_true",
                   help="also fail on unused and extra variables")
    p.add_argument("--version", action="version", version=f"envdrift {__version__}")
    args = p.parse_args(argv)

    root = Path(args.path).resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2

    report = analyze(root, args.example, args.env, DEFAULT_IGNORE | set(args.ignore))
    print(json.dumps(report, indent=2) if args.format == "json" else render_text(report))

    failing = bool(report["undocumented"] or report["unset"])
    if args.strict:
        failing = failing or bool(report["unused"] or report["extra"])
    return 1 if failing else 0


if __name__ == "__main__":
    sys.exit(main())
