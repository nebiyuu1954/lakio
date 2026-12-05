- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu
- **Implementation:** partial

# System Map

Which part of Lakio talks to which, and what passes between them. What is built so far is tracked in the milestone files ([`../../PLAN.md`](../../PLAN.md)), not here.

## The parts

```mermaid
flowchart LR
  Browser["Dashboard (React)"] -- "session cookie, /api/*" --> Web
  Client["Customer's code"] -- "API key, /v1/*" --> Web
  subgraph Lakio["Lakio (one Django project)"]
    Web["Web: accounts, mail, billing"]
    Workers["Celery workers + Beat"]
  end
  Web -- "job ids, after commit" --> Redis[(Redis)]
  Redis --> Workers
  Web <--> DB[(PostgreSQL)]
  Workers <--> DB
  Workers -- "send email" --> SES["Amazon SES"]
  SES -- "delivery / bounce / complaint events" --> SNS["Amazon SNS"] --> Web
  Web <--> S3[("S3 / MinIO: attachments, receipts")]
  Workers -- "signed webhooks" --> CustomerURL["Customer's webhook URL"]
  Staff["Platform staff"] -- "Django Admin" --> Web
```

## Who talks to whom

| From | To | What passes | Since |
| :--- | :--- | :--- | :--- |
| Dashboard | Web (`/api/*`) | Logins, workspace and team changes, keys, billing actions | M0 |
| Customer's code | Web (`/v1/*`) | Send requests; replies with message ids and status | M1 |
| Web | Redis → workers | Only ids: `(workspace_id, object_id)`, queued after the database commit | M1 |
| Workers | PostgreSQL | Re-read the real state before acting; never trust the job's copy | M1 |
| Workers | Amazon SES | The finished email, tagged with Lakio's message id | M1 |
| Amazon SNS | Web | Signed delivery, bounce, and complaint events | M2 |
| Web | S3 / MinIO | Attachments (M2) and payment receipts (M4), in private storage | M2 |
| Workers | Customer's webhook URL | Signed event notifications | M3 |
| Platform staff | Django Admin | Approve top-ups (M4) and go-live requests (M5) | M4 |
| `mail` | `billing` | Reserve, commit, release credit, through `billing/facade.py` | M1 (stub), M4 |
| `mail`, `billing` | `accounts` | Workspace and API key facts, through `accounts/facade.py` | M1 |

## Trust boundaries

1. **Dashboard:** a server-side session plus CSRF protection; every workspace route checks membership, role, and workspace state ([`tenancy.md`](tenancy.md)).
2. **Public API:** a hashed API key identifies exactly one workspace; live sending needs the workspace to be `ACTIVE` ([`../features/accounts/api-keys.md`](../features/accounts/api-keys.md)).
3. **Workers:** trust only PostgreSQL, never data inside the queued job ([ADR-0006](decisions/0006-background-jobs.md)).
4. **Incoming provider events (SNS, later Chapa):** rejected unless the cryptographic signature is valid and the message is fresh.

## Apps

| App | Owns | Decision |
| :--- | :--- | :--- |
| `accounts` | Users, workspaces, memberships, invitations, API keys, audit log | [ADR-0005](decisions/0005-tenancy-model.md), [ADR-0008](decisions/0008-workspace-ownership-and-lifecycle.md) |
| `mail` | Domains, messages, events, suppressions, idempotency keys, webhooks, request logs | [ADR-0009](decisions/0009-p0-delivery-core-scope.md) |
| `billing` | Wallet, ledger, top-ups, quota reservations, invoices | M4 |
| `marketing`, `workflows` | Added in v2 and v3 | [ADR-0009](decisions/0009-p0-delivery-core-scope.md) |


### `accounts` tables

Each table's fields and rules live in the feature file that owns it.

```mermaid
erDiagram
    User ||--o{ WorkspaceMembership : "is a member through"
    Workspace ||--o{ WorkspaceMembership : "has members"
    Workspace ||--o{ WorkspaceInvitation : "has invitations"
    Workspace ||--o{ ApiKey : "has keys"
    Workspace ||--o{ AuditEvent : "has history (never deleted with it)"
    User ||--o{ AuditEvent : "acted"
```

| Table | Owning feature | Holds |
| :--- | :--- | :--- |
| `User` | auth | A person who logs in with an email |
| `Workspace` | workspaces | The tenant: name, state, billing email |
| `WorkspaceMembership` | workspaces | Which user is in which workspace, with which role |
| `WorkspaceInvitation` | invitations | A pending invite by email, with a one-time token (stored hashed) |
| `ApiKey` | api_keys | A hashed key with environment, scopes, expiry |
| `AuditEvent` | audit | Who did what, when, to which object |

Frontend structure: [`frontend/structure-and-conventions.md`](frontend/structure-and-conventions.md). Backend rules: [`backend/conventions.md`](backend/conventions.md). Which tool does each job, and why: [`backend/technology.md`](backend/technology.md) and [`frontend/technology-and-ui.md`](frontend/technology-and-ui.md).
