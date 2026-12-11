- **Status:** accepted
- **Last reviewed:** 2026-12-11
- **Owner:** Nebiyu

# Concepts

Plain-language explanations of the ideas Lakio is built on. No code. Each idea is explained **once**, here; feature files link to it and only say how that feature uses it. Sections follow the milestone where the idea first matters.

## Foundations (M0)

**Tenancy (workspace scoping).** Many customers share one database. Every row a customer owns carries its workspace, and every read and write filters by it, so one customer can never see another's data. *In Lakio:* [ADR-0005](../architecture/decisions/0005-tenancy-model.md).

**Two ways to log in.** People use the dashboard with a **session**: after login the server remembers them through a cookie the browser cannot read with scripts. Programs use an **API key** sent with every request. Keeping them separate means a stolen key cannot open the dashboard, and a browser session cannot call the sending API.

**CSRF protection.** A malicious website could make a logged-in browser send a request to Lakio. A secret token that only Lakio's own pages know must accompany every change, so forged requests fail.

**Hashing with a pepper.** Lakio never stores API keys, only a one-way fingerprint (hash) mixed with a server-only secret (the pepper). A stolen database alone cannot be turned back into working keys. Pepper versions allow changing the secret without breaking existing keys.

**Roles and permissions.** Each member has one role (`OWNER`, `ADMIN`, `DEVELOPER`, `ACCOUNTANT`, `VIEWER`). Every action checks the role first, so finance staff can pay without seeing keys, and developers can create keys without touching billing.

**State machine.** Some things move through fixed states (a workspace: `SANDBOX` → `ACTIVE` → …; a message: `queued` → `sent` → `delivered`). Only listed moves are allowed; anything else is rejected. This stops impossible situations such as a delivered email becoming "queued" again.

**Audit log.** A permanent record of who did what and when, for security investigations and customer trust.

## Sending (M1)

**Database transaction.** A group of changes that happens completely or not at all. If the server crashes halfway, the database undoes the partial work, so data is never half-saved.

**Side effects after commit.** Sending an email or queuing a job cannot be undone, so it happens only after the transaction is saved. Otherwise a cancelled change could still send an email.

**Background jobs and queues.** Slow work (talking to SES) is not done while the customer waits. The web server writes a small note ("send message 42") into a queue (Redis); separate worker processes (Celery) pick notes up and do the work. The API answers in milliseconds, and a slow SES never slows the API.

**Workers trust the database, not the job.** A queued note can be old: the workspace may have been paused since. So a worker re-reads the real state from PostgreSQL before acting, and a note carries only ids, never copies of data.

**Email DNS records (SPF, DKIM, DMARC).** Records a customer adds to their domain to prove Lakio may send for it. SPF lists allowed senders, DKIM is a signature on each email, DMARC tells inboxes what to do when checks fail. Without them, mail lands in spam.

**Facades between apps.** `accounts`, `mail`, and `billing` talk only through a small, fixed set of functions in each app's `facade.py`, like a service counter. Each app can change its insides without breaking the others.

## Reliable delivery (M2)

**Idempotency.** Doing the same request twice has the same effect as doing it once. The client sends an `Idempotency-Key`; Lakio remembers it, and a retry with the same key returns the first answer instead of sending again.

**Status machine.** A fixed table of which status may follow which. A message's status only moves forward, and an update that arrives late, twice, or out of order changes nothing, so a late "delivered" can never hide a bounce.

**Retries, backoff, and timeouts.** Temporary errors are retried after growing waits (backoff) so a struggling service can recover. A timeout is different: the email may already have gone, so blindly retrying could send it twice.

**Rate limiting (token bucket).** A bucket refills with tokens at a fixed speed; each send takes one; when it is empty, senders wait. One shared bucket keeps all workers together under SES's send-rate limit, and per-workspace buckets stop one customer hogging the system.

**Signed provider messages.** AWS signs every event it sends Lakio. Lakio checks the signature and the timestamp before believing it, so nobody can fake "this email bounced".

**Bounces, complaints, suppression.** A hard bounce means the address does not exist; a complaint means the recipient marked mail as spam. Both put the address on the workspace's suppression list so it is never mailed again, protecting the shared sending reputation.

**Object storage.** Files (attachments, receipts) live in a file store (S3 or MinIO), not in the database, which stays small and fast. Private files are opened only through short-lived signed links.

**Periodic jobs and sweeps.** A scheduler (Celery Beat) runs jobs on a timer: re-queue stuck messages, delete expired data. Sweeps make the system heal itself after crashes.

## Developer experience (M3)

**Showing untrusted HTML safely.** Customer emails may contain harmful code. The Sandbox Inbox shows them inside a locked box (a sandboxed frame with a strict content security policy) that cannot reach the dashboard or its session.

**Signing webhooks (HMAC).** Lakio signs each webhook with a secret shared only with that customer. The customer recomputes the signature to know the message really came from Lakio and was not changed.

**SSRF.** If Lakio calls any URL a customer gives, an attacker could point it at Lakio's own internal network. Outbound calls block private and internal addresses.

**Data retention.** Logs and email bodies are deleted after a set time. Less stored data means lower cost and less harm if anything leaks.

## Money (M4)

**Ledger.** The balance is never edited directly. Every credit and charge is a permanent entry, and the balance is their sum, so every birr can be traced and mistakes are fixed by new entries, not by erasing old ones.

**Row locking.** When two sends spend from one wallet at the same moment, the database makes the second wait until the first finishes, so the same birr cannot be spent twice.

**Reserve, commit, release.** Like a hotel holding a card amount: credit is held when a message is queued, charged when SES accepts it, and returned if it fails.

**Price snapshots.** An invoice copies the price and VAT rate used at the time, so changing prices later never changes old invoices.

## Operations (M5)

**Sender reputation.** Mailbox providers and AWS judge senders by bounce and complaint rates. One bad customer on a shared account can harm all, so Lakio tracks each workspace separately and pauses offenders automatically.

**KYC (know your customer).** Checking who a business is and what it sends before letting it send live; the main defense against spammers.

**Containers.** Each part (web, workers, database) runs in its own isolated package (Docker container) with the same setup on every machine.

**Secrets and rotation.** Passwords and keys live outside the code and can be replaced (rotated) without downtime.

**Backups and restore tests.** A backup only counts once restoring it has been tested.

**Error tracking.** Crashes are reported automatically to a service (Sentry) with enough detail to fix them.

## Paid beta (M6)

**Security audit.** A structured search for weaknesses: list what could be attacked, check each defense, rank findings by severity, fix them, and add tests so they stay fixed.
