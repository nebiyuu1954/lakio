- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu
- **Implementation:** partial

# Backend Conventions: API and Services

The rules every backend feature follows for its HTTP API and its business logic. Which tool does each job is in [`technology.md`](technology.md). Folder layout is in [`application-structure.md`](application-structure.md); the reasons for DRF are in [ADR-0004](../decisions/0004-api-framework.md).

## API surfaces

| Surface | Path | Who calls it | Authentication |
| :--- | :--- | :--- | :--- |
| Dashboard API | `/api/*`, workspace routes under `/api/workspaces/{workspace_id}/...` | The Lakio dashboard | Session cookie + CSRF ([ADR-0002](../decisions/0002-dashboard-auth-sessions.md)) |
| Public API | `/v1/*` (arrives in M1) | Customers' code | `Bearer lk_live_` / `lk_test_` API key ([ADR-0007](../decisions/0007-api-key-lookup-and-sandbox-keys.md)) |

When `/v1/*` ships, it gets its own OpenAPI schema so SDKs and the public reference never include dashboard routes.

## API documentation endpoints

The OpenAPI schema is generated from the code (`drf-spectacular`): `GET /api/schema/` (download), `GET /api/docs/` (Swagger UI, which sends the CSRF token on writes), `GET /api/redoc/` (read-only reference).

- **Local development:** on and open to everyone.
- **Production:** off (`404`) by default; if switched on with `ENABLE_API_DOCS=True`, only staff users may open them.

## Error format

Every `4xx` and `5xx` response has the same body, so clients handle errors one way:

```json
{
  "code": "ERROR_CODE",
  "message": "Human-readable explanation",
  "details": {},
  "request_id": "uuid-correlation-id"
}
```

The `request_id` matches the server logs, so a customer can quote it in a support request.

## Lists and pagination

Long, growing lists (such as audit events) are paginated: 25 per page by default, at most 100. Short, bounded lists (workspaces, members, invitations) return a plain array.

## Where logic lives

| Layer | Owns | Never does |
| :--- | :--- | :--- |
| Serializer | Checking the shape of the request | Business rules |
| View | HTTP only: status codes, sessions, cookies | Business rules |
| Service (`services.py`) | Business rules and every change to data | Return HTTP errors directly |
| Selector (`selectors.py`) | Workspace-scoped reads | Change data |

Services and background tasks raise Lakio's own typed errors (`DomainError` subclasses); one shared handler turns them into the error format above.

## Transactions and side effects

- Changes that touch several rows run inside **one database transaction** (see [concepts](../../development/concepts.md#sending-m1)), so either all of them happen or none do. Rows that two requests could change at once are locked in a fixed order to avoid deadlocks.
- **Audit events are written in the same transaction** as the change they describe: a cancelled change leaves no audit row, and a saved change always has one.
- **Side effects happen only after the transaction commits:** sending an email or queuing a background job never happens for a change that was rolled back.

## Talking to other apps

`accounts`, `mail`, and `billing` call each other only through each app's `facade.py`, which returns simple read-only data objects. An automated check (`import-linter`) fails the build if any app imports another app's internals ([ADR-0001](../decisions/0001-modular-monolith.md)).

## Open questions

`WK-7` (outbox table), `DX-4` (which `/v1` calls are logged), and `DX-5` (rate-limit headers) in [`../../product/open-questions-and-risks.md`](../../product/open-questions-and-risks.md).
