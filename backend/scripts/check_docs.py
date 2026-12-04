from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = BACKEND_DIR.parent
DOCS_DIR = REPO_ROOT / "docs"
DOC_INDEX = DOCS_DIR / "README.md"
ROOT_DOCS: tuple[Path, ...] = (
    REPO_ROOT / "README.md",
    REPO_ROOT / "PLAN.md",
    REPO_ROOT / "AGENTS.md",
    REPO_ROOT / "CONTRIBUTING.md",
)
EXCLUDED_PREFIXES: tuple[str, ...] = ("research/",)
REQUIRED_HEADER_KEYS: tuple[str, ...] = ("status", "last reviewed", "owner")
IMPLEMENTATION_VALUES: frozenset[str] = frozenset({"implemented", "partial", "design"})
SUPPORTED_STATUS_PREFIXES: frozenset[str] = frozenset(
    {"accepted", "proposed", "draft", "planned", "stale", "snapshot", "superseded"}
)

HEADER_RE = re.compile(r"^- \*\*(?P<key>[^*]+):\*\*\s*(?P<value>.+?)\s*$")
INVENTORY_RE = re.compile(
    r"^\| \[`(?P<path>[^`]+)`\]\((?P<link>[^)]+)\) "
    r"\| (?P<status>[^|]+?) \| (?P<owner>[^|]+?) \| (?P<reviewed>[^|]+?) \|$"
)


def _relative(path: Path) -> str:
    """Return a stable, POSIX-style path relative to the repository."""
    return path.relative_to(REPO_ROOT).as_posix()


def _inventory_key(path: Path) -> str:
    """Return the path form used by `docs/README.md` inventory rows."""
    if path.is_relative_to(DOCS_DIR):
        return path.relative_to(DOCS_DIR).as_posix()
    return f"../{path.relative_to(REPO_ROOT).as_posix()}"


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


def _validate_inventory(paths: list[Path]) -> list[str]:
    errors: list[str] = []
    if not DOC_INDEX.is_file():
        return [f"{_relative(DOC_INDEX)}: file is missing"]

    text = DOC_INDEX.read_text(encoding="utf-8-sig")
    marker = "## Master File Inventory"
    if marker not in text:
        return [f"{_relative(DOC_INDEX)}: missing `{marker}` section"]
    section = text.split(marker, 1)[1]

    expected = {path.resolve(): path for path in paths}
    listed: set[Path] = set()
    rows = 0
    for line in section.splitlines():
        match = INVENTORY_RE.match(line)
        if not match:
            continue
        rows += 1
        link = match.group("link")
        inventory_path = (DOCS_DIR / link).resolve()
        inventory_key = Path(link).as_posix()
        if _is_excluded(inventory_key.removeprefix("../")):
            continue
        if not inventory_path.is_file():
            errors.append(f"{_relative(DOC_INDEX)}: inventory points to missing `{link}`")
            continue
        if inventory_path in listed:
            errors.append(f"{_relative(DOC_INDEX)}: duplicate inventory row for `{link}`")
            continue
        listed.add(inventory_path)

        path = expected.get(inventory_path)
        if path is None:
            errors.append(f"{_relative(DOC_INDEX)}: inventory row `{link}` is not a project doc")
            continue

        fields = _header(path)
        inventory_owner = match.group("owner").strip()
        inventory_reviewed = match.group("reviewed").strip()
        inventory_status = match.group("status").strip()

        if fields.get("owner") != inventory_owner:
            errors.append(
                f"{_relative(DOC_INDEX)}: owner for `{link}` is "
                f"`{inventory_owner}` but header says `{fields.get('owner')}`"
            )
        if fields.get("last reviewed") != inventory_reviewed:
            errors.append(
                f"{_relative(DOC_INDEX)}: review date for `{link}` is "
                f"`{inventory_reviewed}` but header says `{fields.get('last reviewed')}`"
            )
        if _status_prefix(fields.get("status", "")) != _status_prefix(inventory_status):
            errors.append(
                f"{_relative(DOC_INDEX)}: status for `{link}` is "
                f"`{inventory_status}` but header says `{fields.get('status')}`"
            )

    missing = sorted(set(expected) - listed, key=_relative)
    for path in missing:
        errors.append(f"{_relative(DOC_INDEX)}: missing inventory row for `{_inventory_key(path)}`")

    print(f"Inventory rows checked: {rows}", flush=True)
    return errors


def main() -> int:
    """Verify project documentation headers and the master inventory."""
    paths = _project_docs()
    errors = _validate_headers(paths)
    errors.extend(_validate_inventory(paths))

    if errors:
        print("\nDocs consistency check failed:", file=sys.stderr, flush=True)
        for error in errors:
            print(f"- {error}", file=sys.stderr, flush=True)
        return 1

    print(
        f"Docs consistency check passed: {len(paths)} documents, "
        f"owner `Nebiyu`, ISO review dates, inventory synced.",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
