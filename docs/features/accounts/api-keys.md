- **Status:** accepted
- **Last reviewed:** 2026-12-08
- **Owner:** Nebiyu
- **Implementation:** implemented
- **Milestone:** M0

# Feature: API Keys (`accounts`)

## What it does

Lets a workspace create, list, and revoke API keys, and checks the key on every public API request. A key is how a customer's code proves which workspace it is sending for. `lk_live_` keys send real email (once the workspace is `ACTIVE`, from M1); `lk_test_` keys go to the Sandbox Inbox (M3). The rules for keys are fixed in [ADR-0013](../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md).

## Who can use it

| Caller | How they authenticate | Allowed ([role table](../../architecture/tenancy.md#who-may-do-what)) |
| :--- | :--- | :--- |
| Dashboard user | Session cookie + CSRF | List: `OWNER`, `ADMIN`, `DEVELOPER`. Create `sending_access`: same three. Create `full_access` and revoke any key: `OWNER`, `ADMIN` |
| Customer's code | `Authorization: Bearer lk_live_…` or `lk_test_…` | Whatever the key's scopes allow on `/v1/*` (from M1) |

`VIEWER` and `ACCOUNTANT` cannot see keys at all.

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| `workspaces` | Membership, role, workspace state | Who may manage keys; suspended and archived limits |
| `core` | Keyed hashing helper and peppers | Keys are stored only as hashes |
| `audit` | Record events in the same transaction | Key history, including refused attempts |

## Inputs

| Endpoint | Purpose |
| :--- | :--- |
| `POST /api/workspaces/{id}/api-keys` | Create a key: `name`, `environment` (`LIVE` / `TEST`), `scopes` (exactly one access level), optional `expires_in_days` |
| `GET /api/workspaces/{id}/api-keys` | List keys (never the secret or hash); revoked keys stay listed |
| `DELETE /api/workspaces/{id}/api-keys/{key_id}` | Revoke (repeating it is harmless) |
| Any `/v1/*` request | `Authorization: Bearer <key>` is checked |

**Access level:** each key has one: `sending_access` ("Sending only" in the dashboard: send email only) or `full_access` ("Full access": send plus manage domains and webhooks). The dashboard shows one choice; the API takes a `scopes` list holding exactly one of them ([ADR-0017](../../architecture/decisions/0017-one-access-level-per-api-key.md)).

**Expiry:** omit `expires_in_days` (or send `null`) for a key that never expires (the default), or send a whole number from 1 to 3650. The dashboard offers No expiry, 30, 60, 90 days, and Custom. The server computes `expires_at`; clients never send it.

Example: `POST /api/workspaces/{id}/api-keys`

    { "name": "Local Dev Sandbox", "environment": "TEST", "scopes": ["sending_access"], "expires_in_days": 30 }

## Outputs

| Kind | What |
| :--- | :--- |
| HTTP response (create) | `201` with the key's details and the full `secret`, **shown this one time only** |
| HTTP response (list) | Name, environment, `prefix`, scopes, creator, `last_used_at`, `expires_at`, `revoked_at` |
| HTTP response (revoke) | `204`, every time |
| For `/v1` requests | The resolved key and its workspace, attached to the request |
| Audit events | `api_key.created`, `api_key.revoked` (with the workspace state at the time), `api_key.create_denied`, `api_key.revoke_denied` |

Example response (`201`):

    { "name": "Local Dev Sandbox", "environment": "TEST", "prefix": "lk_test_a1b2c3d4",
      "scopes": ["sending_access"], "secret": "lk_test_a1b2c3d4e5f60718293a4b5c6d7e8f90",
      "expires_at": "2027-01-02T10:20:00Z", "revoked_at": null }

## Data it owns

**`ApiKey`**

| Field | Meaning |
| :--- | :--- |
| `workspace` | The one workspace the key acts for; keys are deleted with the workspace |
| `name` | Label, trimmed, up to 100 characters |
| `environment` | `LIVE` (`lk_live_`) or `TEST` (`lk_test_`) |
| `key_hash` | Keyed hash of the secret; unique; the fast lookup used on every request |
| `pepper_version` | Which server secret made the hash, so the secret can be rotated |
| `prefix` | First 16 characters, for display only; **not unique** on purpose |
| `scopes` | One access level: `sending_access` or `full_access`; `full_access` includes sending. Keys made before ADR-0017 may hold both and work as `full_access` |
| `created_by`, `revoked_by` | Who; kept empty if that user is deleted |
| `last_used_at` | Last successful use, updated at most every 5 minutes. The dashboard shows "2 hours ago" within the last 24 hours, the full date and time after that, and "Not used yet" when empty |
| `expires_at` | Empty means never |
| `revoked_at` | When revoked; revoked keys are kept for history in v1 |

The secret is `lk_live_` or `lk_test_` followed by 32 random hex characters (40 in total). Only its hash is stored.

## State changes

| From | To | Triggered by |
| :--- | :--- | :--- |
| — | Active | Create |
| Active | Expired | `expires_at` passes |
| Active | Revoked | Revoke; removing its creator with that key chosen; archiving the workspace |

Expired and revoked keys fail authentication but stay listed.

**Workspace state:** while `SUSPENDED`, keys can be revoked (to contain a leak) but not created. While `ARCHIVED`, the list stays readable and nothing can change. A `lk_live_` key may be created before the workspace is `ACTIVE`; only real sending waits for `ACTIVE`.

## How a `/v1` request is checked

1. The header must be `Bearer` followed by a key starting `lk_live_` or `lk_test_`.
2. The key is hashed with each active pepper (newest first), and the hash is looked up directly.
3. The key must not be revoked or expired.
4. The key and its workspace are attached to the request; the endpoint then checks the workspace state and the key's scope.
5. `last_used_at` is refreshed if it is more than 5 minutes old.

Any failure in steps 1–3 gives the same `401 INVALID_API_KEY`. Failed `/v1` logins are kept out of the audit log (there is no trusted workspace yet); ADR-0013 plans structured server logs for them, not built yet.

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| Bad, unknown, revoked, or expired key on `/v1` | `401 INVALID_API_KEY` (identical for all) | Nothing is written |
| `DEVELOPER` asks for `full_access`, or tries to revoke | `403 INSUFFICIENT_ROLE` with `required_roles` | Writes a `…_denied` audit event |
| `VIEWER` or `ACCOUNTANT` | `403 PERMISSION_DENIED` | Writes a `…_denied` audit event for create or revoke |
| Create while `SUSPENDED`; create or revoke while `ARCHIVED` | `403 WORKSPACE_DISABLED` | Writes a `…_denied` audit event |
| Key or workspace from elsewhere | `404 NOT_FOUND` | Reveals nothing |
| Bad environment, no access level or both, `expires_in_days` outside 1–3650 | `400 VALIDATION_ERROR` | Nothing |

## Security and tenancy

- A database leak does not expose working keys: only keyed hashes are stored, and the pepper lives outside the database.
- One identical `401` for every bad key means a guesser learns nothing about which keys exist.
- Key authentication is an allowed unscoped lookup: the key itself names its workspace ([`tenancy.md`](../../architecture/tenancy.md#the-only-allowed-unscoped-lookups)).
- Dashboard routes accept only sessions; API keys work only on `/v1/*`.
- Security checklist items: credentials, hashing, tenancy, audit ([`../../development/security-guidelines.md`](../../development/security-guidelines.md)).

## How it works (concepts)

- **Two ways to log in** and **hashing with a pepper:** [concepts](../../development/concepts.md#foundations-m0).
- **Pepper rotation:** each key remembers which pepper made its hash, and authentication tries every active pepper, so a new pepper can be introduced without breaking existing keys.
- **Why not a slow password hash:** keys are long random strings that cannot be guessed, so a fast keyed hash is safe, and it keeps every `/v1` request quick.

## Decisions and rejected alternatives

| Decision | Why | Rejected alternatives | Record |
| :--- | :--- | :--- | :--- |
| Store only a keyed hash; show the secret once | A lost key is replaced, never recovered | Plunk's plaintext `sk_` key on the project, visible to every member | [ADR-0007](../../architecture/decisions/0007-api-key-lookup-and-sandbox-keys.md) |
| Direct hash lookup with pepper versions | Fast, rotatable | Slow password hashing per request; lookup by prefix (collisions) | ADR-0007 |
| `lk_live_` / `lk_test_` prefixes | Clear environment at a glance | The earlier `eg_` prefixes | [ADR-0010](../../architecture/decisions/0010-lakio-naming-and-key-prefixes.md) |
| Expiry, scopes, revoke authority, archived reads, denied-attempt audit, history kept | Recorded together | — | [ADR-0013](../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) |
| One access level per key, chosen with a single choice | `full_access` already includes sending, so tick boxes for both confused people | Combinable tick boxes (ADR-0013 decision 3) | [ADR-0017](../../architecture/decisions/0017-one-access-level-per-api-key.md) |
| Revoke allowed while suspended; create not | Contain leaks without letting a suspended tenant mint keys | Blocking revoke too; allowing create | [ADR-0011](../../architecture/decisions/0011-suspended-workspace-recovery-and-archiving.md) |
| `last_used_at` at most every 5 minutes | Useful signal without a write on every request | Writing on every request | ADR-0013 |

## Tests that prove it

- [x] Create shows the secret once; the list never shows the secret or hash
- [x] `full_access` needs `ADMIN` or `OWNER`; `VIEWER` and `ACCOUNTANT` are refused
- [x] Revoke is idempotent, audited, and tenant-scoped
- [x] `SUSPENDED` allows revoke but blocks create; `ARCHIVED` blocks writes but allows reading
- [x] Validation errors (including both access levels at once), expiry presets, custom expiry, and no expiry
- [x] The dashboard offers one access choice, sends only that level, and labels older two-level keys "Full access"
- [x] Expired keys are listed but fail authentication
- [x] `lk_test_` keys resolve as the test environment
- [x] Keys made with an older pepper still authenticate
- [x] Refused management attempts are audited
- [x] Authentication resolves good keys, rejects bad and revoked ones, and throttles `last_used_at`

**Optional manual check in the browser** (not required for done): create `lk_test_` and `lk_live_` keys; pick Sending only, then Full access; `DEVELOPER` can create but not revoke; the tab is hidden for `VIEWER` and `ACCOUNTANT`; suspended and archived behavior; expiry choices and the `Expired` badge; CSRF on create and revoke; 390 px mobile width; audit rows after create, revoke, and refused attempts.

## Known gaps

Found during the manual check design; not fixed yet:

- The one-time secret dialog can be closed (Esc, outside click, back button) without warning before the secret is copied.
- The copied team-page link ignores a non-root base path (it uses the site origin only).
- Failed `/v1` key logins are not logged yet (planned in ADR-0013 as structured server logs); needed before M1 goes live.
- The dashboard assumes every role string is known; an unknown role should be treated as "no permissions".

## Where the code is

- Backend endpoints, rules, and the `/v1` key check (`authentication.py`): [`backend/apps/accounts/features/api_keys/`](../../../backend/apps/accounts/features/api_keys/)
- Backend model: [`backend/apps/accounts/models/api_key.py`](../../../backend/apps/accounts/models/api_key.py)
- Key hashing helpers: [`backend/core/crypto.py`](../../../backend/core/crypto.py)
- Backend tests: [`backend/apps/accounts/tests/test_api_keys.py`](../../../backend/apps/accounts/tests/test_api_keys.py)
- Dashboard API Keys tab and create dialog: [`frontend/src/modules/accounts/features/api_keys/`](../../../frontend/src/modules/accounts/features/api_keys/); access-level labels: [`frontend/src/modules/accounts/lib/apiKeyAccess.ts`](../../../frontend/src/modules/accounts/lib/apiKeyAccess.ts)
- Dashboard tests: [`frontend/src/modules/accounts/features/api_keys/__tests__/apiKeysTab.test.tsx`](../../../frontend/src/modules/accounts/features/api_keys/__tests__/apiKeysTab.test.tsx)

## Related

- Rules: [ADR-0013](../../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md), [ADR-0017](../../architecture/decisions/0017-one-access-level-per-api-key.md)
- Members and offboarding: [`workspaces.md`](workspaces.md)
- Plunk's approach: [`../../research/plunk/workflows/authentication.md`](../../research/plunk/workflows/authentication.md)
