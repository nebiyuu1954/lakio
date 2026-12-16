- **Status:** accepted
- **Last reviewed:** 2026-12-14
- **Owner:** Nebiyu
- **Implementation:** done (real SES verification waits on the AWS setup in the [external track](../../roadmap/external-track.md))
- **Milestone:** M1

# Feature: Sending Domains (`mail`)

## What it does

Lets a workspace prove it owns a domain, such as `addispay.et`, so Lakio sends email from it. A team member adds it on the Settings → Domains tab (`UI-1`), copies the DNS records shown into their DNS provider, and Lakio asks Amazon SES whether they are there. Only a proven domain can send ([ADR-0016](../../architecture/decisions/0016-sending-domain-states.md)).

## Who can use it

Logged-in users with a session and CSRF token, under `/api/workspaces/{workspace_id}/domains` ([role table](../../architecture/tenancy.md#who-may-do-what)):

| Action | Roles |
| :--- | :--- |
| See domains and their DNS records | Any member |
| Add a domain; press "verify" | `DEVELOPER`, `ADMIN`, `OWNER` |
| Delete a domain | `ADMIN`, `OWNER` ([ADR-0018](../../architecture/decisions/0018-sending-domain-ownership-and-removal.md)) |
| API keys | Not in M1. `full_access` keys manage domains through `/v1` later (`DM-8`) |

## Needs (dependencies)

| From | What it needs | Why |
| :--- | :--- | :--- |
| `accounts` | The workspace, its status, and the caller's role ([workspaces](../accounts/workspaces.md)) | To scope every query and check who may act |
| `accounts` | The audit recorder ([audit](../accounts/audit.md)) | Adds, state changes, and deletes are recorded |
| Amazon SES | Create, read, delete an Easy DKIM identity | Tests use fake AWS (`moto`); local stand-in mode fakes it with made-up records that verify at once (`IN-8`) |

## Inputs

| Kind | Name | Example |
| :--- | :--- | :--- |
| HTTP request | `GET .../domains`, `GET .../domains/{domain_id}` | List, or one domain with its records |
| HTTP request | `POST .../domains` | `{ "name": "mail.addispay.et" }` |
| HTTP request | `POST .../domains/{domain_id}/verify` | Ask SES now; at most once every 10 seconds per domain |
| HTTP request | `DELETE .../domains/{domain_id}` | Remove it |
| Background job | `check_pending_domains()` on the `maintenance` queue | About every 10 minutes; `PENDING` domains only (`DM-7`) |
| Background job | `delete_ses_identity(name)` | Queued after a delete commits |

**Name rules:** lowercased, trailing dot removed, international names stored in their ASCII (`xn--`) form, at most 253 characters. Refused with `400 VALIDATION_ERROR`: an IP address, a name without a dot, invalid characters, and Lakio's or Amazon's own domains and their subdomains (`MAIL_RESERVED_DOMAINS`). Bare suffixes such as `com.et` are not checked; they never verify. Each name covers only itself: adding `addispay.et` does not allow sending from `mail.addispay.et` (`DM-3`). The add form suggests a subdomain such as `mail.`, to protect the main domain's reputation.

## Outputs

| Kind | What | Example |
| :--- | :--- | :--- |
| HTTP response | `201` with the new domain, state `PENDING`, and its records | Below |
| HTTP response | `200` with the state after "verify" | |
| HTTP response | `204` after delete | |
| Data written | `Domain` rows | |
| Audit events | `domain.added`, `domain.status_changed`, `domain.deleted`, `domain.released` | `name`, `from_status`, `to_status` |

Example response (`POST .../domains`):

    {
      "id": "9b1c…",
      "name": "mail.addispay.et",
      "status": "PENDING",
      "verified_at": null,
      "records": [
        { "purpose": "dkim", "required": true, "type": "CNAME",
          "name": "abc123._domainkey.mail.addispay.et",
          "value": "abc123.dkim.amazonses.com" },
        { "purpose": "dkim", "required": true, "type": "CNAME", "name": "…", "value": "…" },
        { "purpose": "dkim", "required": true, "type": "CNAME", "name": "…", "value": "…" },
        { "purpose": "dmarc", "required": false, "type": "TXT",
          "name": "_dmarc.mail.addispay.et", "value": "v=DMARC1; p=none;" }
      ]
    }

**Records shown (`DM-4`):** the three Easy DKIM CNAMEs are required; they prove ownership and let SES sign every email. A starter DMARC record is recommended; `p=none` never blocks mail. It sits on the sending domain itself; customers with DMARC on their main domain can skip it. SPF arrives in M5 with the custom `MAIL FROM` domain.

## Data it owns

| Table | Important fields | Notes |
| :--- | :--- | :--- |
| `Domain` | `workspace`, `name`, `status`, `dkim_tokens` (the three tokens from SES), `created_by`, `created_at`, `verified_at`, `last_checked_at` | `name` is unique across Lakio among `PENDING`, `VERIFIED`, and `DEGRADED` rows (`DM-2`). A `FAILED` row does not hold its name |

`Message` keeps its own `from` address, not a link to `Domain`, so deleting a domain never changes sent history.

## State changes

States are defined in [ADR-0016](../../architecture/decisions/0016-sending-domain-states.md). SES's DKIM status maps as: `NOT_STARTED`/`PENDING` → `PENDING`; `SUCCESS` → `VERIFIED`; `TEMPORARY_FAILURE` → `DEGRADED` if the domain was verified, otherwise stays `PENDING`; `FAILED` → `FAILED`.

| From | To | Triggered by |
| :--- | :--- | :--- |
| (new) | `PENDING` | Add |
| `PENDING` | `VERIFIED` | SES reports `SUCCESS` (button or pending check) |
| `PENDING` | `FAILED` | SES reports `FAILED` (it gave up, about 72 hours after the add) |
| `VERIFIED` | `DEGRADED` | SES reports `TEMPORARY_FAILURE` (button in M1; drift check in M5) |
| `DEGRADED` | `VERIFIED` | The record is back |
| `VERIFIED`, `DEGRADED` | `FAILED` | SES reports `FAILED`. In M1 nothing watches verified domains between button presses, so a press can find `FAILED` directly |
| `FAILED` | `PENDING` | "Verify" pressed: SES restarts its check, possibly with new records. Refused if another workspace now holds the name |
| any | (removed) | Delete, or another workspace adds a name whose row here is `FAILED` (`domain.released`) |

Each change is a conditional update, so the button and the pending check cannot overwrite each other.

## Failure cases

| What goes wrong | What the caller sees | What the system does |
| :--- | :--- | :--- |
| Name breaks the rules | `400 VALIDATION_ERROR` | Nothing written |
| Name already in this workspace | `409 DOMAIN_ALREADY_ADDED` | Nothing written |
| Name held by another workspace | `409 DOMAIN_UNAVAILABLE`, never naming who holds it | Nothing written |
| Over the limits ([ADR-0019](../../architecture/decisions/0019-sending-domain-limits.md)) | `409 DOMAIN_LIMIT_REACHED` | Nothing written; restarts count too |
| `DEVELOPER` deletes | `403 INSUFFICIENT_ROLE` with `required_roles` | Nothing changed |
| `VIEWER` or `ACCOUNTANT` adds, verifies, or deletes | `403 PERMISSION_DENIED` | Nothing changed |
| Workspace `SUSPENDED` or `ARCHIVED` | `403 WORKSPACE_DISABLED` | Nothing changed. `SANDBOX` may add and verify, because going live needs a verified domain |
| Domain from another workspace | `404 NOT_FOUND` | Reveals nothing |
| "Verify" pressed again within 10 seconds | `429 RATE_LIMITED` with `Retry-After` | SES not called |
| SES unreachable or throttling on add | `503 SES_UNAVAILABLE` | No row written, so the customer can simply retry |
| SES unreachable on verify or pending check | Verify: `503`; check: nothing | State unchanged; retried later |
| Domain deleted while mail is queued | Those messages fail `DOMAIN_NOT_VERIFIED` | Sent ones untouched (`DM-6`) |
| SES identity delete fails | Nothing | The job retries; skipped if the name was re-added |

## Security and tenancy

- Every query is scoped to the workspace in the URL ([tenancy](../../architecture/tenancy.md)); a domain id from another workspace is `404`.
- One exact name, one workspace ([ADR-0018](../../architecture/decisions/0018-sending-domain-ownership-and-removal.md)); the `409` never reveals the other workspace.
- Sending reads the domain's state from PostgreSQL, never SES; the worker re-checks it before sending ([delivery worker](delivery-worker.md)).
- The pending check re-reads each domain and workspace, skipping `SUSPENDED` and `ARCHIVED` ones.
- Applies: checklists **B** and **C** in [security guidelines](../../development/security-guidelines.md); reviewed 2026-12-09 (`SEC-1`).

## How it works (concepts)

- **DNS records** ([concepts](../../development/concepts.md#sending-m1)): only a domain's owner can write its DNS, so finding Lakio's DKIM records there proves ownership.
- **Easy DKIM:** SES hosts the signing keys and the three CNAMEs point to them, so SES can change keys without DNS edits. Lakio asks for 2048-bit keys.
- **One lock per name:** add, restart, and SES cleanup lock the name, so workspaces never race SES for it.
- **After commit:** the SES identity is deleted only after a delete commits, never for a cancelled one.

## Decisions and rejected alternatives

The states are [ADR-0016](../../architecture/decisions/0016-sending-domain-states.md); ownership, roles, deleting, and the pending check are [ADR-0018](../../architecture/decisions/0018-sending-domain-ownership-and-removal.md), with the rejected alternatives. The easy choices:

| Decision | Why | Rejected | Record |
| :--- | :--- | :--- | :--- |
| Root or subdomain allowed; subdomain suggested | Customer choice, safer default | Subdomain only; root covers subdomains | `DM-3` |
| Three DKIM records plus a DMARC tip | Smallest setup inboxes trust | DKIM only; SPF in M1 | `DM-4` |

## Tests that prove it

- [x] Adding creates the SES identity (fake AWS) and returns three DKIM records plus the DMARC tip
- [x] Name rules: case, trailing dot, international names, IPs, and reserved domains
- [x] A name held by another workspace gets `409 DOMAIN_UNAVAILABLE` without naming it; a `FAILED` holder is released with an audit event
- [x] Each SES status maps to the right state; transitions not listed are refused
- [x] Two simultaneous checks cannot clash
- [x] The pending check skips non-pending domains and disabled workspaces
- [x] Roles: developer adds and verifies but cannot delete; viewer and accountant can only read
- [x] Another workspace's domain id is `404` on every route
- [x] "Verify" is rate-limited per domain
- [x] Deleting leaves sent messages unchanged; a queued message then fails `DOMAIN_NOT_VERIFIED`
- [x] The SES cleanup skips a name that was added again
- [x] Sending from a subdomain of a verified domain is refused unless that subdomain is verified
- [x] The local "any domain" stand-in rule is gone
- [x] Limits: 10 domains per workspace, 10 pending per person
- [x] Dashboard: copyable records, the verify wait, delete confirmation, buttons per role and workspace state, and the Audit Trail's Domains filter

## Where the code is

- Model: [`backend/apps/mail/models/domain.py`](../../../backend/apps/mail/models/domain.py); staff release in Django Admin ([`admin.py`](../../../backend/apps/mail/admin.py))
- Endpoints, rules, SES calls, jobs: [`backend/apps/mail/features/domains/`](../../../backend/apps/mail/features/domains/) (`views.py`, `services.py`, `names.py`, `ses.py`, `tasks.py`); schedule in `CELERY_BEAT_SCHEDULE` ([`base.py`](../../../backend/config/settings/base.py))
- Send rule: `domain_may_send()` in `services.py`, for the [send API](send-email.md) and [worker](delivery-worker.md)
- Dashboard: [`frontend/src/modules/mail/features/domains/`](../../../frontend/src/modules/mail/features/domains/)
- Tests: [`test_domains_api.py`](../../../backend/apps/mail/tests/test_domains_api.py), [`test_domains_services.py`](../../../backend/apps/mail/tests/test_domains_services.py)

## Related

- [ADR-0016](../../architecture/decisions/0016-sending-domain-states.md), [ADR-0018](../../architecture/decisions/0018-sending-domain-ownership-and-removal.md)
- [Send email](send-email.md), [delivery worker](delivery-worker.md)
- [M1 milestone](../../roadmap/m1-first-email.md); DNS drift alerts and custom `MAIL FROM`: [M5](../../roadmap/m5-ops-and-abuse.md)
