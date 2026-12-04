from __future__ import annotations

import subprocess
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
BIN_DIR = Path(sys.executable).resolve().parent


def _tool(name: str) -> str:
    """Resolve an executable installed alongside the active Python interpreter."""
    exe = BIN_DIR / (f"{name}.exe" if sys.platform == "win32" else name)
    return str(exe) if exe.exists() else name


CHECKS: tuple[tuple[str, list[str]], ...] = (
    ("Django system check", [sys.executable, "manage.py", "check"]),
    ("Ruff lint", [_tool("ruff"), "check", "."]),
    ("Ruff format", [_tool("ruff"), "format", "--check", "."]),
    ("Mypy type check", [_tool("mypy"), "."]),
    ("Import Linter", [_tool("lint-imports"), "--cache-dir", ".cache/import_linter"]),
    (
        "Migration drift check",
        [sys.executable, "manage.py", "makemigrations", "--check", "--dry-run"],
    ),
    ("Docs consistency", [sys.executable, "scripts/check_docs.py"]),
    ("Pytest suite", [_tool("pytest"), "-v"]),
)


def main() -> int:
    """Run all backend verification checks sequentially, stopping on first failure."""
    for label, command in CHECKS:
        print(f"\n==> {label}", flush=True)
        result = subprocess.run(command, cwd=BACKEND_DIR, check=False)
        if result.returncode != 0:
            print(f"\nFAILED: {label} (exit code {result.returncode})", file=sys.stderr, flush=True)
            return result.returncode
    print("\nAll backend checks passed!", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
