- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# Security Guidelines and Review Checklist

How to review Lakio's security on every feature, and the full audit required before v2. It follows the **security-audit skill** in `C:\Users\Nebiyu\Desktop\Project lakio\security-audit-skill` (last checked at commit `c1c8a8c`, 2026-09-14), adapted to Lakio's stack and to lessons from [Plunk's code](../research/plunk/README.md). When the skill changes, re-check this file against it.

## Two ways to use the skill

| Mode | When | What happens |
| :--- | :--- | :--- |
| **Guidance** | Every auth, tenancy, mail, webhook, billing, or SMTP feature, during design, building, and self-review | Use the method and the checklists below. No audit files are written. |
| **Full audit** | Once when v1 is finished, before any v2 work (and later before major releases) | The skill's complete six-phase audit, described at the [end of this file](#full-audit-before-v2) |

## Review method

For each place where less-trusted input meets a control, write down six things. If one is missing, it is not a confirmed security problem:

1. **Who** is the less-trusted caller (anonymous visitor, member with a lower role, another workspace, an API key, SES/SNS, an uploaded file).
2. **What** they send or do.
3. **Which control** should stop them (login, role check, workspace scope, state rule, quota).
4. **Which boundary** is crossed.
5. **Who or what is harmed** (another workspace's data, an account, money, the shared SES reputation).
6. **The concrete result**, observed in a local test.

Then trace the path end to end: input, serializer, service, background task, and storage, **including** sibling paths (batch, retry, cancel, error, admin). Try empty, zero, negative, very large, duplicate, expired, revoked, concurrent, and out-of-order inputs.

**Proving it safely:**

- Use local tests with dummy workspaces, users, and secrets. Never probe the live server, real AWS, Chapa, or other people's data.
- Stop at the smallest proof (a wrong record returned, a write that should have failed).
- If the answer depends on something not in the repo (proxy, AWS settings, server setup), do not guess. Mark it **needs checking** with the exact fact to confirm.

**Fixing it:** name the rule the code must enforce, fix it at the last trusted decision point with the smallest change, and add a regression test.

**How serious is it?** Only confirmed problems get a severity:

| Severity | Example |
| :--- | :--- |
| Critical | Anyone, without logging in, runs code, reads the whole database, or takes over any account |
| High | A security control is fully defeated: login bypass, reading or changing another workspace's data, stored script running for other users |
| Medium | A real boundary break with limited reach or unusual conditions |
| Low | Leaks non-secret internals, or needs a lot of effort for little gain |
| Informational | Confirmed but minimal; mainly a step in a bigger attack |

**These are not vulnerabilities on their own:** a checklist item not followed with no way to exploit it; a missing second layer when the first layer already stops the attack (write it down as hardening); a user only able to harm their own data.

## Lakio checklists

### A. Login, sessions, CSRF, and API keys

- **Two separate login paths:** the dashboard uses server sessions (`HttpOnly`, `SameSite=Lax`, `Secure` in production) plus CSRF; `/v1/*` uses only `Authorization: Bearer lk_live_…` / `lk_test_…` with session login turned off, so cookies and keys never mix.
- **CSRF on every cookie-authenticated change,** including the logged-out forms (login, register, password reset), because DRF skips Django's CSRF check for anonymous requests. Pair them with `GET /api/auth/csrf`.
- **Sessions:** a new session id on login; logout ends it on the server at once (Plunk's 7-day tokens could not be revoked). Password change ends other sessions; reset and account deactivation end all of them.
- **Cookie scope:** no cookie shared wider than the app's own domain and path.
- **API keys:** store only the keyed hash with its pepper version, and look it up by that hash. Never return the secret after creation, never cache raw keys, and never let a request parameter widen a key's workspace, environment, or scope. Check revoked and expired on every request; if key data is ever cached, clear it on revoke or suspension (Plunk kept revoked keys working for 60 seconds). Plunk also leaked the project secret to every member through a list endpoint.
- **Keys never appear** in URLs, redirects, logs, error messages, audit metadata, or the dashboard bundle.
- **Test keys** (`lk_test_`) only reach the Sandbox Inbox and never spend money; live sending requires an `ACTIVE` workspace.
- **Tokens and emails:** emails are trimmed and lowercased; invitation, verification, and reset tokens are single-use, expire, and are stored hashed; auth errors do not reveal whether an account exists, and are rate-limited.

### B. Tenancy, roles, and data lifecycle

- **Every workspace-owned query** goes through `.for_workspace()`, including admin views and background jobs ([`tenancy.md`](../architecture/tenancy.md)). Every ID in a request body (domain, template, webhook) is checked against the workspace in the URL and returns `404` if it belongs elsewhere. Plunk's send service looked records up without a workspace check.
- **Roles per action:** follow the [role table](../architecture/tenancy.md#who-may-do-what) exactly, not just "is a member".
- **Workspace in every shared key:** cache keys, S3 object paths (`workspace_id/…`), idempotency keys, and unique rules all include the workspace, so two workspaces can never collide.
- **Other copies of the data:** logs, Sentry, analytics, and exports must not carry message bodies, recipients, or secrets to readers with wider access.
- **No existence leaks:** counts, filters, unique-constraint errors, and timings must not reveal another workspace's records or accounts.
- **Removal really removes:** removing a member, lowering a role, revoking a key, or suspending a workspace also stops queued jobs, cached permissions, and open sessions from acting on it. Archived and deleted records are skipped by every path, including background jobs.
- **Signed download links** are bound to one workspace and one object, and expire quickly. Uploaded receipts are size- and type-checked and stored where they can never run.
- **Audit history** cannot be deleted with its workspace and never stores secrets.

### C. Background jobs, webhooks, SES/SNS, and SMTP

- **SES/SNS events:** verify the AWS signature, the certificate URL's host, the expected topic and account, and freshness before reading anything. SNS is an outside sender, never a trusted control channel.
- **Status only moves forward** (`queued → sending → sent → delivered/bounced/complained`, plus `scheduled`/`cancelled`); late or repeated events cannot undo a final state.
- **Repeated delivery is harmless:** idempotency keys are claimed in PostgreSQL before any side effect; the same event or job arriving twice never sends or charges twice. A job is acknowledged only after its work is saved.
- **Batches are checked item by item** for workspace and permissions.
- **Suppression is per workspace** and never reveals whether an address is suppressed elsewhere.
- **Outbound webhooks (SSRF):** only `http`/`https` on allowed ports; resolve DNS and reject loopback, private, link-local and cloud-metadata (`169.254.169.254`), and IPv6 equivalents (including mapped, 6to4, and NAT64 forms); connect to the checked address and re-check every redirect.
- **Failed-job storage and logs** never contain keys, passwords, or OTP bodies.
- **SMTP relay (v2):** TLS on `587`/`465`, key-based login, and the same workspace state, suppression, and quota rules as `/v1/emails`.

### D. Quotas, money, and availability

- **Quota is reserved, committed, and released atomically** with row locks or conditional updates, so parallel sends or retries can never overspend or go negative. Each workspace's quota is counted only for that workspace and resets correctly.
- **Limits before work:** reject oversized bodies, attachments, recipient lists, and batches over 100 before queuing or building the email. Watch for compressed or nested content that grows when processed, and queries that grow with input size.
- **No expensive work before login:** password hashing, database joins, SES calls, and uploads sit behind authentication and Redis rate limits. Decide on purpose what happens if Redis is down (fail open or closed), never by accident.
- **One bad job cannot block others:** retries back off with jitter and stop after a limit; a failing message or webhook URL cannot starve the shared workers or hold up the queue.

### E. Configuration, secrets, and deployment

- **Production settings** require `SECRET_KEY`, the API key peppers, `ALLOWED_HOSTS`, and `DEBUG = False`. Trust forwarded-protocol headers only from the known reverse proxy, and strip those headers from outside requests.
- **Admin and internal services** (Django Admin, PostgreSQL, Redis, MinIO) are not reachable from the internet except through intended, protected paths.
- **Errors** always use the [standard format](../architecture/backend/conventions.md#error-format) with no stack traces, SQL, or secrets.
- **Secrets** live outside the repo and are not shared between containers that do not need them. No `eval`, `exec`, `shell=True`, or SQL built from strings.

### F. Dashboard (browser)

- **No unsafe HTML:** rely on React's escaping; show customer email HTML (Sandbox Inbox, templates) only in a locked-down `iframe` with scripts off and a strict content security policy.
- **Redirects stay inside the app:** the login `?redirect=` value and any other return link must be a same-site path, never an outside URL.
- **No secrets in browser storage;** the remembered workspace id is only a bookmark.
- **No cross-site access:** no credentialed CORS to other origins; the dashboard cannot be framed by other sites (clickjacking); any `postMessage` checks the sender's origin.

### G. Dependencies and CI

- Install only from the lock files (`uv.lock`, `package-lock.json`); no build step downloads unpinned code.
- Regenerated files (the OpenAPI schema and TypeScript types) come only from Lakio's own backend.
- CI jobs that run code from outside pull requests never get secrets or write access.

## Full audit before v2

> [!IMPORTANT]
> **Required gate:** when v1 (`P0`) is finished and **before any v2 (`P1`) work** (marketing, contacts, campaigns, Chapa), run the skill's full audit and fix every confirmed critical, high, and medium finding.

- **Start it** by asking the agent, in the repo: "security audit this codebase", using the skill at `security-audit-skill\skills\security-audit\SKILL.md`. Use the **deep** profile for the v1 gate.
- **Output** goes outside the repo, by default `~/security-audit-skill/lakio/run-<N>`.
- **Six phases:** map the system and build a coverage list; hunt for problems area by area; have a fresh agent try to disprove each one; write `findings.json`; have fresh agents re-check every claim; write `REPORT.md`, `FINDINGS-DETAIL.md`, and `NEEDS-VALIDATION.md`.
- **Three verdicts:** `confirmed` (proven, with a severity), `needs_validation` (one exact fact outside the code still to check; no severity), `rejected` (disproved).
- **Relevant skill areas for Lakio:** web protocol and auth, client side, data isolation and lifecycle, protocols and messaging, resource exhaustion, cloud and deployment, supply chain.
- **Running Lakio's code during the audit** is allowed only in a sandbox with no network, a clean environment, and resource limits (for example a locked-down Docker container). Without one, the finding stays `needs_validation`.
- **Validators:** check `findings.json` and `coverage-ledger.json` with the skill's `validate-findings.cjs` and `validate-coverage-ledger.cjs` (Node.js, no extra packages). The audit is finished only when both pass or the run is marked incomplete with a reason.
- **Run it more than once.** Runs build on earlier ones; in the skill authors' tests one run found about half of what repeated runs found.
