- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

> **Updated 2026-12-06 (size limits, decision 6):** raised to about 1,600 words for a feature file and 1,500 for an architecture doc, because the finished M0 docs needed that room. The current numbers live in [`docs/README.md`](../../README.md#size-limits), and `backend/scripts/check_docs.py` warns when a doc goes past them.

# ADR-0014: Documentation Structure: One Fact, One Home

- **Status:** Accepted (narrows the documentation-gate part of [ADR-0013](0013-api-key-lifecycle-scope-and-expiry.md))
- **Date:** 2026-12-06

## Context

Before any `mail` or `billing` code existed, the docs had grown to about 70 files and 46,000 words. The same facts were copied across many files (the workspace states appeared in 15 files, session cookie rules in 10), and project status was tracked in five places (`PLAN.md`, the system overview, the docs index, the roadmap, and the feature map). Every decision change had to be repeated in each copy, and copies drifted. The hand-kept inventory table in `docs/README.md` also meant every edit needed the same date bumped in two places. The owner does not read code, so the docs are the main way the project is understood; they need to be short and trustworthy.

## Decision

1. **One fact, one home.** Each rule, decision, or status lives in exactly one file. Other files link to it instead of restating it.
2. **Folders by question:**

   | Question | Home |
   | :--- | :--- |
   | Where are we right now? | `PLAN.md` (short: vision, milestone list, current milestone) |
   | What are we building, and for whom? | `docs/product/` |
   | What is next, and what is done? | `docs/roadmap/`: the milestone checklist is the only progress tracker |
   | What is not decided yet, and what could go wrong? | `docs/product/open-questions-and-risks.md` |
   | How does feature X work? | `docs/features/<app>/<feature>.md` (one file per feature) |
   | How does the whole system fit together? | `docs/architecture/` (cross-cutting design only) |
   | Why did we choose this? | `docs/architecture/decisions/` |
   | How do I run, test, and review? | `docs/development/` |
   | What does Plunk do? | `docs/research/plunk/` (read-only) |

3. **Shared concepts page.** Plain-language explanations of ideas used by several features (transactions, background jobs, tenancy, hashing, idempotency) live once in `docs/development/concepts.md`. Feature files link to it and only explain how that feature uses the idea.
4. **No hand-kept inventory.** `docs/README.md` is a short folder map. `backend/scripts/check_docs.py` checks each file's own header and fails on relative links to missing files.
5. **No docs for unstarted work.** A placeholder page is not written for a feature whose milestone has not started; its open questions live in `docs/product/open-questions-and-risks.md`.
6. **Size limits.** About 800 words for a feature file and 600 for an architecture doc.

## Consequences

- **Positive:** a rule can only be wrong in one place; status cannot disagree with itself; restructuring cannot leave dead links; fewer words to read.
- **Negative:** reading one topic sometimes means following a link; existing docs must be migrated in batches; `check_docs.py` no longer gives a single table of every file's status (each file's header holds it).

## Alternatives Considered

- **Keep the inventory table, checked by the script:** rejected; double date edits for little value once headers are enforced.
- **Concepts explained inside every feature file:** rejected; the same idea would be explained many times and copies drift.
- **Move docs to an external wiki (Notion, Google Docs):** rejected; docs would drift from the code and AI agents could not load them at session start.

## Links to Affected Docs

- [`../../README.md`](../../README.md)
- [`../../../CLAUDE.md`](../../../CLAUDE.md) (was `AGENTS.md`)
- [`../../roadmap/README.md`](../../roadmap/README.md)
- [`../../features/_template.md`](../../features/_template.md)
