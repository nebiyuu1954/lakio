from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
BACKEND_DIR = REPO_ROOT / "backend"
FRONTEND_DIR = REPO_ROOT / "frontend"
PYTHON_CANDIDATES: tuple[Path, ...] = (
    BACKEND_DIR / ".venv" / "Scripts" / "python.exe",
    BACKEND_DIR / ".venv" / "bin" / "python",
)


def _backend_python() -> str:
    """Use the backend virtualenv when present, otherwise the current interpreter."""
    for candidate in PYTHON_CANDIDATES:
        if candidate.is_file():
            return str(candidate)
    return sys.executable


def _run(label: str, command: list[str], cwd: Path) -> bool:
    print(f"\n==> {label}", flush=True)
    started = time.perf_counter()
    result = subprocess.run(command, cwd=cwd, check=False)
    elapsed = time.perf_counter() - started
    if result.returncode == 0:
        print(f"PASS: {label} ({elapsed:.1f}s)", flush=True)
        return True
    print(f"FAIL: {label} (exit code {result.returncode}, {elapsed:.1f}s)", file=sys.stderr)
    return False


def main() -> int:
    """Run every backend and frontend verification gate from the repository root."""
    results = [
        _run(
            "Backend checks (Django, Ruff, Mypy, imports, migrations, docs, pytest)",
            [_backend_python(), "scripts/check.py"],
            BACKEND_DIR,
        )
    ]

    npm = shutil.which("npm")
    if npm is None:
        print("\nFAIL: npm was not found on PATH.", file=sys.stderr)
        results.append(False)
    else:
        results.append(
            _run(
                "Frontend checks (typecheck, lint, format, tests, build)",
                [npm, "run", "check"],
                FRONTEND_DIR,
            )
        )

    if all(results):
        print("\nAll Lakio checks passed!", flush=True)
        return 0

    print("\nOne or more Lakio checks failed.", file=sys.stderr, flush=True)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
