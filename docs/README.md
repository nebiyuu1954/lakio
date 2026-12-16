- **Status:** accepted
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu

# Documentation Map

**One fact, one home.** Every rule, decision, or status lives in exactly one file; every other file links to it instead of copying it ([ADR-0014](architecture/decisions/0014-documentation-structure.md)).

## Where things live

| Question | Folder |
| :--- | :--- |
| Where are we right now? | [`../PLAN.md`](../PLAN.md) |
| What are we building, and for whom? | [`product/`](product/) |
| What is next, and what is done? | [`roadmap/`](roadmap/README.md): one file per milestone; its checklist is the only progress tracker |
| What is not decided yet, and what could go wrong? | [`product/open-questions-and-risks.md`](product/open-questions-and-risks.md) |
| What does this word mean? | [`product/domain-glossary.md`](product/domain-glossary.md); the ideas behind the words are in [`development/concepts.md`](development/concepts.md) |
| How does feature X work, and where is its code? | [`features/`](features/): one file per feature, using the [template](features/_template.md); its "Where the code is" section links the folders |
| How does the whole system fit together? | [`architecture/`](architecture/): cross-cutting design only |
| Why did we choose this? | [`architecture/decisions/`](architecture/decisions/README.md): ADRs, never rewritten |
| How do I run, test, and review? | [`development/`](development/) |
| What does Plunk do? | [`research/plunk/`](research/plunk/README.md): read-only snapshots, not our design |
| Who are the competitors, what do they charge, how are their websites built, and what are Ethiopia's money and tax rules? | [`research/market/`](research/market/README.md): research from November 2026, check before relying on it |

## Starting a session

Open [`../PLAN.md`](../PLAN.md), then the current milestone file in [`roadmap/`](roadmap/README.md). The milestone file links to the feature files, questions, and decisions you need; load only those.

## File headers

Every doc outside `research/` starts with this header, checked by `backend/scripts/check_docs.py` (run by the root `python check.py`):

| Field | Values |
| :--- | :--- |
| `Status` | `planned`, `draft`, `proposed`, `accepted`, `stale`, `snapshot`, `superseded` |
| `Last reviewed` | ISO date of the last real review |
| `Owner` | `Nebiyu` |
| `Implementation` | `design`, `partial`, or `implemented`. Required on architecture docs (not ADRs); feature files carry it too |

The same script fails on any relative link that points to a missing file, so moved or deleted docs cannot leave dead links behind.

## Size limits

About **1,600 words** for a feature file and **1,500 words** for an architecture doc (ADRs and the feature template are exempt). `check_docs.py` prints a warning, not a failure, when a doc goes past its limit. A doc that grows past it is usually repeating another one: link instead.
