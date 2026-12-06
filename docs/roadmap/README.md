- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# Roadmap: How Milestones Work

Lakio is built as an **ordered list of milestones**. There are no dates: sessions can be two hours or eight, so progress is measured by **exit demos**, not calendars.

The short version of the plan lives in [`../../PLAN.md`](../../PLAN.md). This folder holds one file per milestone with the full detail.

## The milestones

The ordered list, with one line per milestone and links to each file, is in [`../product/versions.md`](../product/versions.md). v1 is reached by finishing M0 to M6 in order, with the [External track](external-track.md) running alongside. Later versions: [`v2.md`](v2.md), [`v3.md`](v3.md).

## What every milestone file contains

Each file in this folder uses the same sections, in this order:

| Section | What it answers |
| :--- | :--- |
| **Goal** | One sentence: what is true when this milestone is done. |
| **Status** | `not started`, `in progress`, `built` (all done except a real-AWS demo, see below), `waiting` (blocked outside the code), or `done`. |
| **In scope** | The features this milestone builds, each linking to its feature file in `docs/features/`. |
| **Out of scope** | Things that are deliberately *not* in this milestone, and where they went. Anything new that comes up during the milestone goes here or into a later milestone, never silently into scope. |
| **Questions to decide first** | Links to rows in [`../product/open-questions-and-risks.md`](../product/open-questions-and-risks.md) that must be decided before building. |
| **Concepts to understand** | Plain-language topics (no code) to learn during the milestone, for example "what a database transaction is and why we queue jobs only after it commits". Each concept is explained once in [`../development/concepts.md`](../development/concepts.md); feature files link to it. |
| **Risks** | Links to rows in [`../product/open-questions-and-risks.md`](../product/open-questions-and-risks.md#risks). |
| **Exit demo** | A concrete demonstration that proves the milestone is done, for example "a `curl` request with an `lk_live_` key puts an email in a Gmail inbox". |
| **Checklist** | Every task in the milestone as a checkbox. This is the **only** place progress is tracked. |

## Definition of done

A milestone is `done` only when **all** of these are true:

1. The exit demo works end to end.
2. Every "Questions to decide first" row is `decided` in the register, with hard questions recorded in an ADR.
3. Every feature in scope has its feature file (see [`../features/_template.md`](../features/_template.md)) filled in and matching what was built.
4. Tests exist for every authentication, authorization, tenancy, webhook, and billing behavior in the milestone, and `python check.py` passes.
5. The security checklist in [`../development/security-guidelines.md`](../development/security-guidelines.md) was reviewed for any auth, tenancy, mail, webhook, or billing work.
6. The checklist in the milestone file is fully ticked, and `PLAN.md` points to the next milestone.

**Waiting on AWS.** While the AWS account is delayed (see the [External track](external-track.md)), a milestone whose exit demo needs real SES can be marked `built`: everything above is true except the real demo, which runs against the stand-ins from question `IN-8` instead. The next milestone may start. When AWS works, run the real demo; the milestone then becomes `done`.

## How a working session runs

**Start of session**
1. Open [`../../PLAN.md`](../../PLAN.md) to see the current milestone.
2. Open that milestone's file and pick the next unticked checklist item.
3. If the item needs an undecided question, decide it first (using its tier's research level).

**End of session**
1. Tick what was finished in the milestone checklist.
2. Update any question rows that moved (`researching`, `decided`).
3. Note anything new under the milestone's "Out of scope" or in the risk register.

**Single source of status:** progress lives only in the milestone checklist and the "Current milestone" line of `PLAN.md`. Other documents link there instead of repeating counts such as "number of endpoints" or "number of tests", which go out of date.
