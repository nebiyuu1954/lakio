from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_DIR.parent
DOCS_DIR = REPO_ROOT / "docs"
ROOT_DOCS: tuple[Path, ...] = (
    REPO_ROOT / "README.md",
    REPO_ROOT / "PLAN.md",
    REPO_ROOT / "CLAUDE.md",
    REPO_ROOT / "CONTRIBUTING.md",
)
EXCLUDED_PREFIXES: tuple[str, ...] = ("research/",)
REQUIRED_HEADER_KEYS: tuple[str, ...] = ("status", "last reviewed", "owner")
IMPLEMENTATION_VALUES: frozenset[str] = frozenset({"implemented", "partial", "design"})
SUPPORTED_STATUS_PREFIXES: frozenset[str] = frozenset(
    {"accepted", "proposed", "draft", "planned", "stale", "snapshot", "superseded"}
)

HEADER_RE = re.compile(r"^- \*\*(?P<key>[^*]+):\*\*\s*(?P<value>.+?)\s*$")
LINK_RE = re.compile(r"\]\((?P<target>[^)\s]+)\)")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
SCHEME_RE = re.compile(r"^[a-z][a-z0-9+.-]*:", re.IGNORECASE)

# Word limits from docs/README.md ("Size limits"). Going over prints a warning, not a failure.
WORD_LIMITS: tuple[tuple[str, int], ...] = (
    ("docs/features/", 1600),
    ("docs/architecture/", 1500),
)
SIZE_EXEMPT: tuple[str, ...] = ("docs/architecture/decisions/", "docs/features/_template.md")


def _relative(path: Path) -> str:
    """Return a stable, POSIX-style path relative to the repository."""
    return path.relative_to(REPO_ROOT).as_posix()


def _is_excluded(relative: str) -> bool:
    """Ignore read-only third-party research snapshots."""
    return any(relative.startswith(prefix) for prefix in EXCLUDED_PREFIXES)


def _header(path: Path) -> dict[str, str]:
    """Parse the leading metadata block from a Markdown document."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    fields: dict[str, str] = {}
    for line in lines[:10]:
        match = HEADER_RE.match(line)
        if match:
            fields[match.group("key").strip().lower()] = match.group("value").strip()
    return fields


def _status_prefix(value: str) -> str:
    """Normalize annotated statuses such as `accepted *(extended by 0013)*`."""
    cleaned = value.replace("`", "").replace("*", "").strip()
    return re.split(r"[\s(]", cleaned)[0].lower()


def _project_docs() -> list[Path]:
    docs = [
        path
        for path in DOCS_DIR.rglob("*.md")
        if not _is_excluded(path.relative_to(DOCS_DIR).as_posix())
    ]
    return sorted(docs + list(ROOT_DOCS), key=_relative)


def _validate_headers(paths: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in paths:
        relative = _relative(path)
        if not path.is_file():
            errors.append(f"{relative}: file is missing")
            continue

        fields = _header(path)
        for key in REQUIRED_HEADER_KEYS:
            if not fields.get(key):
                errors.append(f"{relative}: missing `{key.title()}` header")

        owner = fields.get("owner")
        if owner and owner != "Nebiyu":
            errors.append(f"{relative}: owner must be `Nebiyu`, found `{owner}`")

        reviewed = fields.get("last reviewed")
        if reviewed:
            try:
                parsed = date.fromisoformat(reviewed)
            except ValueError:
                errors.append(
                    f"{relative}: `Last reviewed` must be an ISO date, found `{reviewed}`"
                )
            else:
                if parsed > date.today():
                    errors.append(f"{relative}: `Last reviewed` is in the future: {reviewed}")

        status = fields.get("status")
        if status and _status_prefix(status) not in SUPPORTED_STATUS_PREFIXES:
            errors.append(f"{relative}: unknown status `{status}`")

        docs_relative = (
            path.relative_to(DOCS_DIR).as_posix() if path.is_relative_to(DOCS_DIR) else ""
        )
        is_architecture = docs_relative.startswith("architecture/")
        is_decision = docs_relative.startswith("architecture/decisions/")
        if is_architecture and not is_decision:
            implementation = fields.get("implementation")
            if implementation not in IMPLEMENTATION_VALUES:
                errors.append(
                    f"{relative}: architecture docs need "
                    "`Implementation: implemented | partial | design`"
                )
    return errors


def _validate_links(paths: list[Path]) -> list[str]:
    """Report relative Markdown links that point to files that do not exist."""
    errors: list[str] = []
    for path in paths:
        text = FENCE_RE.sub("", path.read_text(encoding="utf-8-sig"))
        for match in LINK_RE.finditer(text):
            target = match.group("target").split("#", 1)[0]
            if not target or SCHEME_RE.match(target):
                continue
            if not (path.parent / target).exists():
                errors.append(f"{_relative(path)}: broken link `{target}`")
    return errors


def _size_warnings(paths: list[Path]) -> list[str]:
    """Report feature and architecture docs that are longer than their word limit."""
    warnings: list[str] = []
    for path in paths:
        relative = _relative(path)
        if relative.startswith(SIZE_EXEMPT):
            continue
        limit = next((words for prefix, words in WORD_LIMITS if relative.startswith(prefix)), None)
        if limit is None:
            continue
        body = [
            line
            for line in path.read_text(encoding="utf-8-sig").splitlines()
            if not HEADER_RE.match(line)
        ]
        count = len(" ".join(body).split())
        if count > limit:
            warnings.append(f"{relative}: {count} words (limit {limit}); link instead of repeating")
    return warnings


def main() -> int:
    """Verify project documentation headers and relative links."""
    paths = _project_docs()
    errors = _validate_headers(paths)
    errors.extend(_validate_links(paths))

    if errors:
        print("\nDocs consistency check failed:", file=sys.stderr, flush=True)
        for error in errors:
            print(f"- {error}", file=sys.stderr, flush=True)
        return 1

    for warning in _size_warnings(paths):
        print(f"Warning: {warning}", flush=True)

    print(
        f"Docs consistency check passed: {len(paths)} documents, "
        f"owner `Nebiyu`, ISO review dates, no broken links.",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
