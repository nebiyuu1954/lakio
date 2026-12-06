- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M0

# Feature: Core Primitives (`core`)

## What it does

Shared building blocks every app uses: workspace scoping for database queries, a request id on every request, one error format for every failure, standard pagination, and the hashing helpers behind API keys. `core` knows nothing about email, money, or accounts; an automated check stops it from importing any app.

## Who can use it

| Caller | How | Notes |
| :--- | :--- | :--- |
| `accounts`, `mail`, `billing` code | Imports `core` directly | `core` may never import them back |
| Every HTTP caller | Indirectly: every response carries a request id and errors use one format | Dashboard and `/v1` alike |

## Needs (dependencies)

None. It depends only on Django and Django REST Framework.

## Inputs

| Kind | Name | Example |
| :--- | :--- | :--- |
| HTTP header (optional) | `X-Request-ID` | `8F14E45F-EAAB-4C1B-9A21-6C7F3B9210AA` |
| Any error raised while handling a request | Lakio's own typed errors (`DomainError`), framework errors, or crashes | A validation failure, a missing object |

## Outputs

| Kind | What | Example |
| :--- | :--- | :--- |
| HTTP header | `X-Request-ID` on every response | `8f14e45f-eaab-4c1b-9a21-6c7f3b9210aa` |
| HTTP error body | The one error format from [`conventions.md`](../../architecture/backend/conventions.md#error-format) | See below |
| Query helper | `.for_workspace(workspace)` on every workspace-owned table | Returns only that workspace's rows; nothing if no workspace is given |
| Pagination | Pages of 25 by default, 100 at most | `?page=2&page_size=50` |

Example (`400`, validation failure):

    {
      "code": "VALIDATION_ERROR",
      "message": "Request validation failed.",
      "details": { "email": ["Enter a valid email address."] },
      "request_id": "8f14e45f-eaab-4c1b-9a21-6c7f3b9210aa"
    }

### Error codes owned by `core`

Features add their own codes (for example `INVALID_API_KEY`, `WORKSPACE_DISABLED`); these are the shared ones:

| Status | Code | When |
| :--- | :--- | :--- |
| `400` | `VALIDATION_ERROR` | The request body is wrong; `details` lists each field's problems |
| `401` | `NOT_AUTHENTICATED` and framework auth codes | No valid session or key |
| `403` | `PERMISSION_DENIED` | Role or permission check failed |
| `403` | `CSRF_FAILED` | A dashboard change arrived without the CSRF token |
| `404` | `NOT_FOUND` | Missing, **or belongs to another workspace** (never reveals which) |
| `429` | `RATE_LIMIT_EXCEEDED` | Too many requests; `details.retry_after_seconds` and a `Retry-After` header |
| `500` | `INTERNAL_ERROR` | A crash; the details are logged with the request id, never sent to the caller |

## Data it owns

None. It provides the base that workspace-owned tables build on: a UUID primary key, the `workspace` link, and the `.for_workspace()` helper.

## State changes

None.

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| `X-Request-ID` is missing or not a UUID (for example `<script>bad`) | A fresh id in the response | Ignores the bad value, so it cannot reach logs |
| Unhandled crash, even in local development | `500 INTERNAL_ERROR` JSON | Logs the full error with the request id |
| Query forgets to scope by workspace | Caught before shipping | A test inspects every workspace-owned model and fails if any lacks scoping |

## Security and tenancy

- Every workspace-owned table inherits the scoping base, and a test checks that in both directions: every model with a `workspace` link uses it, and every model using it has the link.
- Cross-workspace lookups return `404`, not `403`, so an attacker cannot learn whether an id exists.
- Crash details never leave the server.
- Pepper secrets for API key hashing are read only from server settings.

## How it works (concepts)

- **Tenancy:** [concepts](../../development/concepts.md#foundations-m0). The scoping helper is the one place that applies the workspace filter, so features cannot forget it.
- **Hashing with a pepper:** [concepts](../../development/concepts.md#foundations-m0). `core` holds only the generic helper; the API keys feature decides how keys use it.
- **Request ids:** the id is kept for the whole request and cleared afterwards, even after an error, so logs from one request can be matched up and never leak into the next.

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| One database, workspace column on every row, one scoping helper | Simple, one set of migrations | A separate database schema per customer (heavy migrations); Plunk's manual filters (easy to forget) | [ADR-0005](../../architecture/decisions/0005-tenancy-model.md) |
| One error format for every failure | Clients handle errors one way | The framework default, which mixes shapes and shows HTML pages on crashes | [`conventions.md`](../../architecture/backend/conventions.md) |
| Accept only UUIDs as request ids | Stops log and header injection | Accepting any string | — |
| JSON errors even in local development | Developers see what production returns | Django's HTML debug page | — |

## Tests that prove it

- [x] Request ids: a valid UUID is reused (lowercased), a bad or missing one is replaced, and the stored id is cleared after an error
- [x] Each error type produces the right status, code, and body, including crashes with debug mode on
- [x] Every workspace-owned model uses the scoping base, in both directions
- [x] `.for_workspace()` returns only that workspace's rows
- [x] API docs pages: open locally, off in production, staff-only when switched on

## Where the code is

- Workspace scoping, request id, errors, pagination, hashing: [`backend/core/`](../../../backend/core/)
- Backend tests: [`backend/tests/test_core_primitives.py`](../../../backend/tests/test_core_primitives.py), [`backend/tests/test_workspace_scoping.py`](../../../backend/tests/test_workspace_scoping.py), [`backend/tests/test_api_docs.py`](../../../backend/tests/test_api_docs.py)
- Dashboard API client and error handling: [`frontend/src/core/api/`](../../../frontend/src/core/api/)
- Dashboard shared components and UI building blocks: [`frontend/src/core/components/`](../../../frontend/src/core/components/), [`frontend/src/core/ui/`](../../../frontend/src/core/ui/)

## Related

- Rules every feature follows: [`../../architecture/backend/conventions.md`](../../architecture/backend/conventions.md)
- Folder layout: [`../../architecture/backend/application-structure.md`](../../architecture/backend/application-structure.md)
- Health and config endpoints (M3): `features/core/health-and-config.md`
