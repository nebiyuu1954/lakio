- **Status:** proposed
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu

# Contributing Guide

## Branching & Commits

- **Branch naming:** `feat/<feat>`, `fix/<feat>`, `docs/<topic>`, `chore/<topic>`, `refactor/<feat>`.
- **Commit style:** Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`). Keep commits focused on one feat or document update.

## Where Decisions Live

- Architectural choices are recorded in [`docs/architecture/decisions/`](docs/architecture/decisions/README.md).
- Technical specifications under [`docs/architecture/backend/`](docs/architecture/backend/application-structure.md) elaborate accepted or proposed ADRs and must stay synchronized whenever an ADR changes or is superseded.

## Explain-Back Rule

After implementing any feature (especially security-critical paths covering authentication, tenancy, webhooks, or billing):

1. Review the entire diff line by line.
2. Rewrite or re-implement the critical 20% yourself if any part is unclear.
3. Update relevant domain docs before merging.

## Testing & Standards Expectations

- Follow formatting, static typing, boundary lint, and naming rules in [`docs/development/coding-standards.md`](docs/development/coding-standards.md).
- Follow test layout and cross-tenant isolation rules in [`docs/development/testing.md`](docs/development/testing.md).
- Run `python check.py` from the repository root before opening a PR. It runs every backend gate plus `frontend/npm run check` and exits non-zero on failure.
