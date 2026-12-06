- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# Feature File Template

Every feature gets **one file**: `docs/features/<app>/<feature>.md`. It is the feature's **contract**: what it needs, what it receives, what it sends out, and what it expects back. It is also where the feature's concepts are explained in plain language. It contains **no code**: only tables, plain explanations, and example JSON.

Copy everything below the line into the new file and replace the guidance text.

---

```markdown
- **Status:** draft
- **Last reviewed:** YYYY-MM-DD
- **Owner:** Nebiyu
- **Implementation:** design | partial | implemented
- **Milestone:** M?

# Feature: <name> (`<app>`)

## What it does

Two or three plain sentences. Who uses it and what problem it solves.
Example: "Lets a developer send one email through the API using an API key."

## Who can use it

| Caller | How they authenticate | Allowed roles / scopes |
| :--- | :--- | :--- |
| Dashboard user | Session cookie | `OWNER`, `ADMIN`, ... |
| API client | `lk_live_` / `lk_test_` key | `sending_access`, `full_access` |

## Needs (dependencies)

What this feature requires from other features before it can run.

| From | What it needs | Why |
| :--- | :--- | :--- |
| `accounts` | A valid API key and its workspace | To know who is sending |
| `billing` | A quota reservation | So the workspace can't send more than it paid for |

## Inputs

Everything that can start this feature.

| Kind | Name | Example |
| :--- | :--- | :--- |
| HTTP request | `POST /v1/...` | See the request JSON below |
| Background job | `job_name(workspace_id, object_id)` | Queued after the database commit |
| External event | AWS SNS notification | See the event JSON below |

Example request:

    { "from": "...", "to": "...", "subject": "...", "html": "..." }

## Outputs

Everything this feature produces.

| Kind | What | Example |
| :--- | :--- | :--- |
| HTTP response | `202 Accepted` with the new id | See the response JSON below |
| Data written | Rows created or changed (table and key fields) | `Message(status=queued)` |
| Calls to other features | What it asks another app to do | `billing`: commit usage |
| Events sent out | Webhooks, audit events, background jobs | `email.sent` webhook |

Example response:

    { "id": "...", "status": "queued" }

## Data it owns

Tables this feature is responsible for, with the important fields in plain words.

| Table | Important fields | Notes |
| :--- | :--- | :--- |

## State changes

The allowed transitions, and what triggers each one. Anything not listed is rejected.

| From | To | Triggered by |
| :--- | :--- | :--- |

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| Invalid API key | `401` with the standard error body | Nothing is written |

## Security and tenancy

How this feature keeps each workspace's data separate, which checks protect it, and which items from `docs/development/security-guidelines.md` apply.

## How it works (concepts)

How this feature uses the ideas explained once in `docs/development/concepts.md` (link to each one), plus anything only this feature needs, and *why* it was chosen. No code.
Example: "Creating the message and reserving credit happen in one database transaction (see concepts: transactions), so a crash can never leave one without the other."

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| | | | ADR-00xx or open-questions ID |

## Tests that prove it

The behaviors the test suite must cover, in plain words (not test code).

- [ ] ...

## Where the code is

Links to the folders and files that hold this feature, so nobody has to search: backend endpoints and rules, models, backend tests, dashboard screens, dashboard tests. Use relative links; the docs check fails if a path moves. Add this section once code exists.

## Related

Links to ADRs, architecture docs, and other feature files.
```
