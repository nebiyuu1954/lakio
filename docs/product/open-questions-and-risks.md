- **Status:** accepted
- **Last reviewed:** 2026-12-11
- **Owner:** Nebiyu

# Open Questions and Risks

The single list of **design questions not decided yet** and **risks that could stop Lakio**, including risks that have nothing to do with code. Other docs link here instead of keeping their own lists. Review both at the start of every milestone.

## How this file works

- **One row per question or risk.** Questions say which milestone they block, how hard they are, and where they came from. Risks say how likely and harmful they are, the early warning sign, and the plan.
- **Question tier decides how much research it gets** (see [`../../CLAUDE.md`](../../CLAUDE.md#2-working-with-the-owner)):
  - **Hard:** money, security, tenancy, or delivery correctness. Gets the full treatment: how Plunk does it (with file evidence), the industry standard, Lakio's options, a recommendation, and an ADR once decided.
  - **Easy:** reversible or low-risk. Options and a recommendation in one short entry; no ADR.
- **"Current lean" is not a decision.** It is Claude's starting recommendation. A question is decided only when you choose an option.
- **Answer questions inside their milestone**, before building the feature they block. Do not front-load every question now.
- **Never delete rows;** decided questions and closed risks are the history.

| Question status | Meaning |
| :--- | :--- |
| `open` | Not started |
| `researching` | Options are being written up |
| `decided` | You chose an option; the decision is written in one line with a link to its ADR or doc |

| Risk field | Values |
| :--- | :--- |
| Likelihood / Impact | `low`, `medium`, `high` |
| Track | Where the work to reduce it happens: the **External track** (business and admin work beside coding) or a milestone |
| Status | `open` (not addressed), `mitigating` (work in progress), `closed` (no longer a risk), `accepted` (we knowingly live with it) |

# Open questions

## Scope: not placed in any milestone yet

Features found by comparing Lakio's plan with Plunk's code. None is built until it is placed in a milestone or version file.

| ID | Question | Tier | Status | Current lean (not decided) | Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SC-1 | Scheduled sends (`send_at`) and cancelling them: which version? | Easy | `open` | v2, with campaigns. The status rules already reserve `scheduled`/`cancelled`. | Plunk `apps/api/src/controllers/Actions.ts:184`, `Emails.ts:55` |
| SC-2 | Google/GitHub login for the dashboard? | Easy | `open` | Not in v1; reconsider in v2. | Plunk `apps/api/src/controllers/Oauth/` |
| SC-3 | Bot protection on signup (for example Cloudflare Turnstile)? | Easy | `open` | M5, as part of abuse control. | Plunk `apps/api/src/services/TurnstileService.ts` |
| SC-4 | Two-factor login for the dashboard? | Hard | `open` | Before or during M6: the dashboard holds live keys and money. | New |
| SC-5 | How are platform staff told about new top-ups and go-live requests? | Easy | `open` | A simple email to staff, built with M4 (top-ups) and M5 (KYC). | Plunk `apps/api/src/services/NtfyService.ts` |
| SC-6 | Public landing page and docs site for beta users? | Easy | `open` | Minimal version in M6. | Plunk `apps/landing`, `apps/wiki` |
| SC-8 | Should sends to reserved test domains (`@example.com`, `@test.com`) be caught before SES, like simulator addresses? | Easy | `open` | Yes, in M2: record them as simulated and never call SES. | Former `email-delivery.md` placeholder |
| SC-7 | Image uploads for email content? | Easy | `open` | v2, with templates. | Plunk `apps/api/src/controllers/Uploads.ts:46` |
| SC-9 | Should a caller be able to say "don't send this if it is more than N minutes late" (useful for login codes that expire)? | Easy | `open` | Leave out of v1; revisit if beta users ask. A late login code is usually just ignored and the user asks for a new one. | WK-7 discussion (2026-12-06) |

## M1: First Email

| ID | Question | Tier | Status | Current lean (not decided) | Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| IN-8 | The AWS account is delayed by a card problem. Until it works, what does Lakio send to and test against instead of real SES? | Easy | `decided` | **Decided 2026-12-06:** fake AWS (`moto`) in automated tests plus a local catch-all inbox (Mailpit) for manual checks; one setting switches to real SES. Until Domains exists, local stand-in mode lets any domain send; that rule never applies outside local development. | Card problem delaying the External track (2026-12-06) |
| EM-3 | Where are the HTML body and MIME message built: at request time or in the background worker? | Easy | `decided` | **Decided 2026-12-06:** the API stores the HTML and text exactly as sent; the worker builds the MIME message just before sending. | Former `email-delivery.md` placeholder |
| EM-4 | Send through the SES v2 `SendEmail` API with simple fields, or build the raw MIME message ourselves? | Easy | `decided` | **Decided 2026-12-06:** the worker builds the raw MIME message with Python's standard `email` package and sends it through the SES v2 API as raw content, tagged with Lakio's `Message` id. | Former `email-delivery.md` placeholder |
| WK-1 | How many Celery queues, so bulk traffic never delays OTPs? | Easy | `decided` | **Decided 2026-12-06:** three queues, `send`, `feedback`, `maintenance`; a separate marketing queue arrives with campaigns in v2 ([ADR-0006](../architecture/decisions/0006-background-jobs.md)). | Former `workers/README.md` placeholder |
| WK-0 | Accept [ADR-0006](../architecture/decisions/0006-background-jobs.md) (Celery + Redis, enqueue after commit, PostgreSQL as the source of truth)? | Hard | `decided` | **Decided 2026-12-06:** accepted [ADR-0006](../architecture/decisions/0006-background-jobs.md). | [ADR-0006](../architecture/decisions/0006-background-jobs.md) |
| IN-2 | Which AWS SES region? | Easy | `open` | Pick the region during the External track based on SES feature availability and latency from Addis Ababa; candidates are `eu-west-1` (Ireland) and `af-south-1` (Cape Town). | Former `infrastructure/README.md` placeholder |
| IN-3 | Should Django cache/sessions and the Celery broker share one Redis, or be separated? | Easy | `decided` | **Decided 2026-12-06:** one Redis in never-evict mode with saving to disk; broker and cache in separate databases, cache entries always expire ([ADR-0006](../architecture/decisions/0006-background-jobs.md)). Split into two Redis instances only if memory gets tight. | Former `infrastructure/README.md` placeholder |
| DM-1 | Which domain states exist, and which ones allow sending? (`PENDING`, `VERIFIED`, `DEGRADED`, `FAILED`) | Hard | `decided` | **Decided 2026-12-06:** four states mirroring SES; `VERIFIED` and `DEGRADED` send ([ADR-0016](../architecture/decisions/0016-sending-domain-states.md)). | Former `email-delivery.md` placeholder (Q5) |
| DM-2 | Can the same domain name be in two workspaces? | Hard | `decided` | **Decided 2026-12-08:** no. An exact name is held by one workspace; subdomains are separate names and may live in different workspaces. A `FAILED` claim frees the name, staff can release one, and self-service claim-back waits for M5 ([ADR-0018](../architecture/decisions/0018-sending-domain-ownership-and-removal.md)). | Plunk `apps/api/src/controllers/Domains.ts:62`; Resend docs |
| DM-3 | Root domain or a sending subdomain? | Easy | `decided` | **Decided 2026-12-08:** accept both; the add form suggests a subdomain such as `mail.addispay.et`. A domain covers only its exact name, never its subdomains ([domains](../features/mail/domains.md)). | Resend docs |
| DM-4 | Which DNS records does the Domains page show? | Easy | `decided` | **Decided 2026-12-08:** the three Easy DKIM CNAME records (required) and a recommended starter DMARC record. SPF comes in M5 with the custom `MAIL FROM` domain ([domains](../features/mail/domains.md)). | Plunk `apps/web/src/components/DomainsSettings.tsx:486` |
| DM-5 | Which roles may add, verify, and delete a domain? | Hard | `decided` | **Decided 2026-12-08:** `DEVELOPER`, `ADMIN`, `OWNER` add and verify; only `ADMIN` and `OWNER` delete ([ADR-0018](../architecture/decisions/0018-sending-domain-ownership-and-removal.md)). | Plunk `apps/api/src/controllers/Domains.ts:42`; Postmark and SendGrid docs |
| DM-6 | What happens to queued and sent messages when a domain is deleted? | Hard | `decided` | **Decided 2026-12-08:** delete works at once; sent history is untouched; queued messages fail with `DOMAIN_NOT_VERIFIED` at the worker's re-check; the SES identity is removed afterwards ([ADR-0018](../architecture/decisions/0018-sending-domain-ownership-and-removal.md)). | Plunk `apps/api/src/services/DomainService.ts:243` |
| DM-7 | "Verify" button only, or automatic re-checks too? | Easy | `decided` | **Decided 2026-12-08:** a rate-limited button plus a background check of `PENDING` domains about every 10 minutes; drift checks of verified domains stay in M5 ([ADR-0018](../architecture/decisions/0018-sending-domain-ownership-and-removal.md)). | Plunk `apps/api/src/app.ts:484` |
| DM-8 | When can `full_access` API keys manage domains through `/v1` (promised by [ADR-0017](../architecture/decisions/0017-one-access-level-per-api-key.md))? | Easy | `open` | M3, with the rest of the developer experience; M1 manages domains in the dashboard only. | Domains design (2026-12-08) |
| UI-1 | Do Domains live in the sidebar, or inside Settings as a tab like Plunk ([ADR-0015](../architecture/decisions/0015-dashboard-mirrors-plunk-with-own-code.md))? | Easy | `decided` | **Decided 2026-12-09:** a Settings tab, like Plunk, for `DEVELOPER`/`ADMIN`/`OWNER`; the Overview quick-start step links straight to it. (Built first as a sidebar page, then moved the same day to match Plunk.) | New (Plunk `components/DomainsSettings.tsx`, `pages/settings/index.tsx:94`) |
| SEC-1 | M1 security review: how to stop one person exhausting the shared SES identities, and squatters renewing a hold on someone else's domain? | Hard | `decided` | **Decided 2026-12-09:** at most 10 domains per workspace and 10 pending per person across workspaces; renewable holds accepted until the M5 claim-back flow, with staff release meanwhile ([ADR-0019](../architecture/decisions/0019-sending-domain-limits.md)). Also from the review: `/v1/emails` refuses requests over 3 MB before reading them. | M1 security review |
| SEC-2 | Lakio replaces an SES identity that exists with no Lakio domain behind it (normal for leftovers). If Lakio's own team verifies another domain in the same AWS account, a customer could add that name and wipe it. How is that guarded? | Easy | `decided` | **Decided 2026-12-09:** a written rule, no code change: every domain Lakio's own team uses in SES goes on `MAIL_RESERVED_DOMAINS` before it is verified there ([external track](../roadmap/external-track.md)). | M1 security review |
| WK-7 | Is queuing the send job after the commit enough, or does `mail` need an "outbox" table so a job lost from Redis can never lose an email? | Hard | `decided` | **Decided 2026-12-06:** crash-safe Celery settings plus a two-speed sweep: API emails stuck in `queued` are re-queued after about a minute; campaigns, workflows, and scheduled emails (v2+) after about five. A conditional status update stops double sends ([ADR-0006](../architecture/decisions/0006-background-jobs.md)). | Former `services-and-domain-logic.md` |

## M2: Reliable Delivery

| ID | Question | Tier | Status | Current lean (not decided) | Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| EM-1 | Do SES feedback events (delivered, bounced, complained) arrive directly at a Lakio HTTPS endpoint, or through an Amazon SQS queue? | Hard | `decided` | **Decided 2026-12-11:** directly from SNS to `/webhooks/ses/`; Lakio checks topic, age (1 hour), signature, and repeats, saves the raw report, and applies it on the `feedback` queue. SQS later only if bounce storms need it ([ADR-0022](../architecture/decisions/0022-ses-feedback-through-signed-sns.md), [SES feedback](../features/mail/ses-feedback.md)). | Former `email-delivery.md` placeholder |
| EM-5 | How does suppression differ between `transactional` and `marketing` messages? | Hard | `decided` | **Decided 2026-12-11:** transactional mail is blocked by hard bounces, complaints, and addresses members add by hand, never by marketing unsubscribes (v2); marketing (v2) respects everything. Always per workspace ([ADR-0023](../architecture/decisions/0023-per-workspace-suppression-list.md), [suppressions](../features/mail/suppressions.md)). | Former `email-delivery.md` placeholder |
| EM-6 | Where do attachments live, and how big can they be? | Easy | `open` | Never store attachment bytes in PostgreSQL. Store them in object storage (S3/MinIO) with a total size cap below the SES limit. | Former `email-delivery.md` placeholder |
| EM-7 | Which SES errors are retried, and what happens if SES times out *after* it may already have accepted the email? | Hard | `open` | Retry only throttling, SES 5xx, and connection failures that happened before the request reached SES. A timeout after sending marks the message "unknown" instead of retrying; the SES event (matched by the `Message` id tag) settles it. Plunk never retries temporary SES errors at all. | Former `email-delivery.md` placeholder |
| EM-9 | When a client repeats a request with the same `Idempotency-Key`, does it get the original response back (Stripe) or a `409 Conflict` (Plunk)? | Hard | `decided` | **Decided 2026-12-10:** replay the original response for 24 hours; the same key with a different request is refused with `422`; scoped to the workspace and saved with the message ([ADR-0020](../architecture/decisions/0020-idempotency-replays-the-original-response.md), [idempotency](../features/mail/idempotency.md)). | New (Plunk comparison, `apps/api/src/middleware/idempotency.ts`) |
| EM-10 | If one email in a batch of 100 is invalid, does the whole batch fail or only that one? | Easy | `open` | Validate every item first; if any item is invalid, reject the whole batch and list each item's errors. Simple and predictable for v1. | New |
| EM-11 | How do Amazon's reports change a message's status when they arrive late, twice, out of order, or per address? | Hard | `decided` | **Decided 2026-12-11:** one table of allowed moves; the stronger outcome wins (delivered < bounced < complained); a message to several addresses shows the most serious outcome; Amazon's report overrides `failed` ([ADR-0021](../architecture/decisions/0021-message-status-machine.md)). | New (Plunk comparison, `apps/api/src/controllers/Webhooks.ts:47`) |
| EM-12 | Does a soft bounce (mailbox full, out of office) or a bounce of unclear type mark the email bounced? | Easy | `decided` | **Decided 2026-12-11:** a soft bounce goes on the timeline only; an unclear bounce counts as a real bounce, to be safe ([ADR-0022](../architecture/decisions/0022-ses-feedback-through-signed-sns.md)). | New (Plunk comparison, `apps/api/src/controllers/Webhooks.ts:598`) |
| EM-13 | What happens to a send to a blocked address, and how long does a block last? | Hard | `decided` | **Decided 2026-12-11:** the whole request is refused with `422 RECIPIENT_SUPPRESSED` naming each blocked address (the worker re-checks before sending); blocks last until a member clears them, and a complaint can never be cleared ([ADR-0023](../architecture/decisions/0023-per-workspace-suppression-list.md)). | New (Postmark comparison) |
| WK-2 | How do many worker processes share the SES sending-rate limit? | Hard | `open` | One shared limiter stored in Redis (a token bucket) sized from the SES account's maximum send rate. | Former `workers/README.md` placeholder |
| WK-3 | What happens to a task that keeps failing after its last retry? | Easy | `decided` | **Decided 2026-12-06:** the message becomes `failed` with its error recorded (M1, [delivery worker](../features/mail/delivery-worker.md)); from M4 its quota is released, and from M5 the error goes to Sentry. No separate dead-letter queue in v1. | Former `workers/README.md` placeholder |
| WK-4 | Which background sweeps does v1 need? | Easy | `open` | Four: re-send jobs for messages stuck in `queued`, release stale quota reservations, delete expired idempotency keys, and prune old logs/bodies. | Former `workers/README.md` placeholder |
| WK-6 | How do tests prove jobs are only queued after the database commit? | Easy | `decided` | **Decided 2026-12-10:** use Django's built-in test helper that captures after-commit callbacks; never switch Celery to "run immediately" mode in those tests ([standards](../development/standards-and-testing.md)). | Former `workers/README.md` placeholder |

## M3: Developer Experience

| ID | Question | Tier | Status | Current lean (not decided) | Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| DX-1 | How does the Sandbox Inbox show customer HTML safely inside the dashboard? | Hard | `open` | Render test emails in a locked-down `iframe` (scripts disabled, separate origin, strict content security policy) so a malicious email cannot touch the dashboard session. | New (Sandbox decision) |
| DX-2 | How are outbound webhooks signed, and how often are failed deliveries retried? | Hard | `open` | Follow the public "Standard Webhooks" format (message id, timestamp, HMAC signature headers) and retry with growing gaps for about a day. | New |
| DX-3 | How long are sandbox emails and API request logs kept? | Easy | `open` | Sandbox emails 7 days; API request logs 30 days; message bodies 90 days with delivery metadata kept. | Former `workers/README.md` placeholder |
| DX-4 | Which `/v1` calls are written to the API request log, and is the log written in the background? | Easy | `open` | Log every `/v1` call except health checks; write it after the response so logging never slows a send. | Former `api/README.md` |
| DX-6 | Should very large, fast-growing lists (message logs, delivery events) switch from page numbers to cursor pagination? | Easy | `open` | Yes for message logs and events: cursor pagination (like Plunk's `cursor` = time + id) stays fast at millions of rows; keep page numbers with totals for small dashboard lists. | New (Plunk comparison, `apps/api/src/controllers/Activity.ts:16`) |

## M4: Money

| ID | Question | Tier | Status | Current lean (not decided) | Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| EM-2 | At which exact moments are quota reserved, committed, and released? | Hard | `open` | Reserve in the same database transaction that creates the `Message`; commit when SES accepts it; release when it fails or is cancelled; a sweep releases reservations left behind by crashed workers. | Former `email-delivery.md` placeholder |
| BL-1 | What receipt files are accepted, and how do staff view them safely? | Hard | `open` | JPEG, PNG, or PDF up to a few MB, stored in a private bucket; staff open them through short-lived signed links in Django Admin. | Former `billing.md` placeholder |
| BL-2 | How do we make sure one bank transfer can never credit a wallet twice? | Hard | `open` | The bank transaction reference is unique per top-up, and approval is a guarded state change (only `PENDING` can become `APPROVED`). | Former `billing.md` placeholder |
| BL-3 | Are quota reservations per message or per batch, and how are stuck ones cleaned up? | Hard | `open` | One reservation per message in v1 (there are no campaigns yet); the WK-4 sweep releases reservations whose message never reached a final state. | Former `billing.md` placeholder |
| BL-4 | Where do prices and the VAT rate live, and how do old invoices stay correct when they change? | Easy | `open` | Prices and VAT rate live in the database; every invoice copies the values used at purchase time so it never changes later. | Former `billing.md` placeholder |
| BL-5 | What happens when a wallet reaches zero? | Easy | `open` | New sends are rejected at the API with a clear "insufficient balance" error; emails already accepted by SES keep receiving delivery events. | Former `billing.md` placeholder |
| BZ-1 | What is the ETB price per 1,000 emails, and are there plans or only pay-as-you-go? | Hard | `open` | Pay-as-you-go prepaid credits priced from SES cost plus an exchange-rate buffer and margin; plans can come later. Depends on risk [R2](#risks). | New |

## M5: Ops & Abuse

| ID | Question | Tier | Status | Current lean (not decided) | Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| EM-8 | How is each workspace isolated inside SES, and at what bounce/complaint rates is it paused automatically? | Hard | `open` | One SES configuration set per workspace for separate tracking; warn at 2% bounce, pause at 4%; warn near 0.08% complaints, pause at 0.1%. Evaluate the newer SES tenant features during M5. | Former `email-delivery.md` placeholder |
| BZ-2 | What must a workspace prove before staff move it from `SANDBOX` to `ACTIVE` (KYC)? | Hard | `open` | Business identity (TIN or registration), a verified domain, a description of what they send, and confirmation that recipients opted in. | New |
| WK-5 | When a workspace is paused, do workers just skip its queued jobs, or also remove them from the queue? | Easy | `open` | Skip at the start of each job by checking PostgreSQL (already required by ADR-0006); no active purging in v1. | Former `workers/README.md` placeholder |
| IN-1 | Where does v1 run: a VPS with Docker Compose, or a managed platform? | Easy | `open` | A single VPS with Docker Compose, running web, workers, beat, PostgreSQL, and Redis as separate containers. | Former `infrastructure/README.md` placeholder |
| IN-4 | How are secrets (Django secret, API key pepper, AWS credentials) stored and rotated? | Hard | `open` | Environment variables injected from a secrets file outside the repo on the server; the versioned pepper already supports rotation. | Former `infrastructure/README.md` placeholder |
| IN-5 | How are backups taken, and what is the recovery plan when PostgreSQL, Redis, or SES fails? | Easy | `open` | Nightly off-server PostgreSQL backups with a tested restore; a written runbook for each failure. | Former `infrastructure/README.md` placeholder |
| IN-6 | Should production settings check every required setting at startup (a schema), beyond `django-environ` failing on a missing key? | Easy | `open` | Yes: a small startup check that also rejects unsafe values (for example `DEBUG` on, or an empty pepper). | Former `local-setup.md` open items |
| IN-7 | Which reverse proxy serves the built dashboard and forwards `/api/*` and `/admin/*` to Django in production: Nginx or Caddy? | Easy | `open` | Caddy: automatic HTTPS certificates with a very short config. | Former `local-setup.md` open items |
| DX-5 | Which rate-limit headers does `/v1` return? | Easy | `open` | The IETF `RateLimit-*` headers plus `Retry-After` on `429`. | Former `api/README.md` |

## v2: SMTP Relay (moved out of v1)

| ID | Question | Tier | Status | Current lean (not decided) | Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SM-1 | Which SMTP server technology runs beside Django? | Hard | `open` | Decide in v2. | Former `smtp/README.md` placeholder |
| SM-2 | Does the SMTP server check credentials through a Django internal API or its own database access? | Hard | `open` | Through Django, so database credentials stay in one place (unlike Plunk). | Former `smtp/README.md` placeholder |
| SM-3 | How does the SMTP server hand a received email to the normal send path? | Hard | `open` | Through the same validation and quota path as `/v1/emails`, so nothing can bypass suppression or billing. | Former `smtp/README.md` placeholder |
| SM-4 | Which headers are forwarded or stripped, and what size limits apply? | Easy | `open` | Decide in v2. | Former `smtp/README.md` placeholder |
| SM-5 | How are TLS certificates issued and renewed for ports `465`/`587`? | Easy | `open` | Decide in v2. | Former `smtp/README.md` placeholder |

# Risks

| ID | Risk | Likelihood | Impact | Early warning sign | Plan | Track | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| R1 | **AWS refuses or delays SES production access.** AWS is strict with platforms that send email on behalf of other businesses, especially new accounts. Without production access, Lakio cannot send to real recipients. | Medium | High | AWS asks follow-up questions or rejects the request. | Apply early with a detailed use case: how bounces and complaints are handled, the opt-in policy, KYC for customers, and per-workspace pausing. Keep the M1 work on the SES sandbox meanwhile. If rejected, revise and reapply, and research alternative providers as a fallback. | External | `open` |
| R2 | **Costs are in US dollars, revenue is in Ethiopian birr.** AWS bills in USD; customers pay in ETB. Getting USD to pay AWS, and exchange-rate swings, can make every email lose money. | High | High | No working way to pay an AWS invoice; the birr weakens after prices are set. | Secure a payment method for AWS before the paid beta. Price in ETB with an exchange-rate buffer (see [BZ-1](#m4-money)) and review prices regularly. Prepaid wallets mean revenue arrives before costs. **2026-12-06:** the warning sign has appeared: a card problem is delaying the AWS account. Coding continues against stand-ins ([IN-8](#m1-first-email)), and the real-AWS steps wait. | External, M4 | `open` |
| R3 | **Legal setup for selling.** Taking payments and issuing VAT invoices requires a registered business and TIN. Selling without them blocks the paid beta. | Medium | High | Unclear what registration or licence category applies. | Confirm the registration, TIN, and VAT invoicing requirements before M6 (paid beta). | External | `open` |
| R4 | **One bad customer damages everyone.** All workspaces share the Lakio SES account; one spammer can push bounce or complaint rates high enough for AWS to pause the whole account. | Medium | High | Rising bounce or complaint rate on a single workspace. | KYC before `ACTIVE`, per-workspace bounce/complaint tracking, automatic pause, and rate limits (M5). The paid beta does not start until M5 is done. | M5 | `open` |
| R5 | **Ethiopia's personal data protection law.** Lakio stores recipients' email addresses and message content for customers. The 2024 personal data protection law may impose duties on storage, consent, and cross-border transfer (AWS is outside Ethiopia). | Medium | Medium | Customers or regulators ask where data is stored and for how long. | Confirm obligations before the paid beta; keep retention periods short (see DX-3) and document where data lives. | External | `open` |
| R6 | **Fake or edited payment receipts.** Manual CBE/Telebirr top-ups rely on screenshots, which can be faked. | Medium | Medium | A receipt that doesn't match the bank statement. | Staff approve only after checking the transfer in the actual bank account; each bank reference can be used once (BL-2). | M4 | `open` |
| R7 | **Emails land in spam.** New domains and a new platform have no sending reputation; Gmail and Outlook may filter mail. | Medium | High | Low inbox placement in tests; customer complaints. | Require DKIM, SPF, and DMARC alignment; support a custom `MAIL FROM` domain (M5); test inbox placement as part of the M1 exit demo. | M1, M5 | `open` |
| R8 | **v1 keeps growing.** New ideas get added to v1 and the paid beta never arrives. | High | Medium | A milestone's scope list grows while it is in progress. | Every addition goes through the milestone file's "Out of scope" list or the v2 file. Only exit demos define "done". | All | `open` |
| R9 | **Solo developer.** One person holds all the knowledge; breaks or burnout stop progress. | Medium | Medium | Long gaps between sessions; hard to restart after a break. | Docs-first plan: the current milestone file tells you exactly where you are and what is next; every session ends by updating its checklist. | All | `mitigating` |
| R10 | **Unexpected AWS costs.** SNS, S3, data transfer, or a runaway bug sending emails in a loop. | Low | Medium | AWS bill higher than the email count explains. | Set AWS budget alerts in the External track; per-workspace rate limits (M5). | External, M5 | `open` |
