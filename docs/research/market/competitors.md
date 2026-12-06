- **Status:** snapshot
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu
- **Source:** "Local Email Gateway Blueprint" research report, November 2026 (Revision 2)

> **Research, not decisions.** Prices, exchange rates, tax rules, and AWS terms here were true when researched (November 2026) and change often. Check them again before building on them. What Lakio decided lives in [`docs/architecture/decisions/`](../../architecture/decisions/README.md) and [`docs/roadmap/`](../../roadmap/README.md). Numbers in square brackets point to [`sources.md`](sources.md).

# Competitors: Five SES-Backed Email Platforms

What Resend, Plunk, Loops, EmailOctopus, and MailBluster offer, which features all of them share, and which unusual features set some apart.

## Five Successful Amazon SES-Backed Businesses and Their Feature Lists

Platforms built on Amazon SES operate under either a **managed model** (sending through the vendor's AWS account) or a **Bring-Your-Own-SES (BYO) model** (connecting to the customer's AWS IAM credentials) [22]. Below are the five individual feature lists gathered from each company's official website and documentation. (A sixth open-source SES wrapper, **useSend**, validates the same model at $10/month for 25,000 transactional or 10,000 marketing emails, or free when self-hosted on your own SES account [26].)

### List 1: Resend (resend.com) Features

Founded in 2023, Resend is a developer-first managed email platform that relays outbound email through Amazon SES [3]. Originally focused purely on transactional APIs, it has expanded into marketing broadcasts, event-driven automations, and hosted AI-ready inboxes [30].

* **Transactional REST API & Batching:** Single email sends, batch sending (up to 100 unique messages per HTTP request), natural-language future scheduling (e.g., scheduledAt: 'in 1 min'), remote or Base64 file attachments, inline CID images, custom headers, and Gmail anti-threading headers [33].
* **React Email & Versioned Hosted Templates:** Native support for rendering open-source React Email components directly in SDKs, alongside a no-code hosted Template Editor with custom variables and full version history [27].
* **Drop-In SMTP Relay:** Standard SMTP submission (smtp.resend.com on ports 465 and 587 with SSL/STARTTLS) authenticating with a Resend API key for frameworks and tools including Django, Laravel, WordPress, Supabase, and Metabase [37].
* **Multi-Language SDKs, CLI & MCP Server:** Nine official SDKs (Node.js, Python, PHP, Ruby, Go, Rust, Java, .NET, and Elixir), a full-surface CLI (including local webhook streaming via resend webhooks listen), an official MCP server for AI agents, and an official n8n workflow node [27].
* **Broadcasts & Audience Tools:** No-code collaborative marketing editor, contacts, dynamic segments, recipient subscription Topics, double opt-in workflows, and CSV data exports for emails, broadcasts, contacts, segments, domains, logs, and API keys [31].
* **Event-Driven Automations:** Visual and JSON-defined lifecycle workflows triggered by custom application events, with delays, branching, wait-for-event steps, and per-run execution tracking [44].
* **Hosted Inboxes & AI Inbox Agents:** Persistent custom-domain inboxes with threaded conversations, replies, forwarding, folders (inbox, archive, spam, trash), teammate assignment, custom labels, drafts, and configurable AI agents (custom tone, instructions, and actions), plus raw inbound webhooks with parsed Base64 attachments [32].
* **Domains, Multi-Region & Deliverability:** Automated DKIM, SPF (including CNAME delegation for domains added after August 2026), DMARC, and BIMI setup; custom Return-Path; Enforced TLS; per-record DNS verification status; US and EU sending regions; pristine shared IPs; optional managed Dedicated IPs with auto-warmup and autoscaling; and an automatic team-wide Suppression List (bounce, complaint, manual) with bulk CSV/API import and export [30].
* **Signed Webhooks, Idempotency & Troubleshooting Logs:** Svix-signed real-time event webhooks (svix-id deduplication) with a multi-hour retry schedule, manual event replay, and an open-source self-hostable Webhook Ingester; 24-hour Idempotency Keys; IETF-standard rate-limit headers (10 req/sec default); and 30-day searchable request/response logs with a "Help me fix" diagnostic drawer [33].
* **Enterprise Security & Secret Scanning:** Scoped API keys (full_access vs. sending_access and domain-restricted keys), automated GitHub Secret Scanner and TruffleHog secret revocation, MFA, SSO add-on, SOC 2 Type II, GDPR compliance, TLS 1.3, and monthly AI assistant credits [30].

### List 2: Plunk (useplunk.com) Features

Plunk is an open-source (AGPL-3.0), TypeScript email platform built on Amazon SES that offers both an EU-hosted GDPR-compliant cloud and a Docker Compose self-hosted deployment (PostgreSQL, Redis, MinIO, plus your own AWS SES account) [57].

* **Transactional REST API & Automatic Contact Upsert:** Single-endpoint sending (POST /v1/send) with template variables, up to 10 attachments (10 MB attachments / 40 MB total message size), custom headers, automatic plain-text alternative generation from HTML, React Email compatibility, and automatic recipient-to-contact creation [1].
* **Built-In Scheduling & Concurrency-Safe Throttling:** Future scheduling up to 30 days ahead (reschedulable or cancelable via API or dashboard) plus native delivery.throttle controls across rolling windows (1m to 365d), custom keys (e.g., per organization or billing period), or project-wide alert scopes—guaranteed safe under concurrent load and never billed when throttled [62].
* **Dual-Mode Email Editor & Forgiving Liquid Engine:** Seamless toggling between visual drag-and-drop and raw HTML without corrupting custom code, real-contact previews across desktop/tablet/mobile widths, and a Liquid templating engine supporting conditionals, loops, filters, fallback operators ({{firstName ?? 'there'}}), and multi-language locale rendering [64].
* **Campaigns & Unlimited Contacts:** Newsletters and product updates against the same unified contact list as transactional sends, with unlimited stored contacts at zero storage fee, campaign duplication, and hosted unsubscribe/preferences pages [67].
* **Visual Workflows & Workflow-Driven Webhooks:** Event-triggered and segment-entry automations with delays, conditional yes/no branching, wait-for-event steps, exit rules, re-entry throttling, and customizable Webhook steps (custom HTTP method, headers, and {{variable}}-interpolated JSON payloads with SSRF protection; note that webhooks carry a 10-second timeout and no automatic retries) [63].
* **Dynamic Query Segments:** Real-time segments defined by contact fields and activity that re-evaluate every time a campaign runs, plus CSV imports with custom fields [58].
* **Catch-All Inbound Email:** A single domain MX record captures mail for any address at a verified domain, sanitizes HTML, auto-creates contacts, attaches replies to contact timelines, triggers workflows, and enforces per-project inbound caps [72].
* **Drop-In SMTP Relay:** Standard SMTP submission using verified domains and full event tracking at the exact same per-email price as the REST API [74].
* **Pre-Send Validation & Reputation Monitoring:** Detects recipient typos (e.g., gmial.com), disposable email domains, and missing MX records prior to dispatch; tracks bounce and complaint rates with early warnings, filters out automated SES opens, and automatically unsubscribes contacts on permanent bounces (note that Plunk's transactional send endpoint still sends to unsubscribed contacts unless blocked by SES or your application code, and no standalone suppression CSV export is documented) [1].
* **Security, Retention & AI MCP Server:** Paired public (pk_ restricted to client-side /v1/track) and secret (sk_ for server-side API) keys with instant paired rotation, 24-hour Idempotency-Key support, automated data retention cleanup (90-day HTML bodies, 30-day API request logs, permanent event metadata), and an official MCP server (@plunk/mcp) requiring explicit human confirmation before sending [1].

### List 3: Loops (loops.so) Features

Loops is a US-based, hosted-only SaaS email platform (founded in 2022 according to SMTPedia) that unifies marketing, lifecycle sequences, and transactional email on a single contact record [5]. While Loops' official subprocessor page lists Amazon Web Services broadly as "Hosting" without naming SES explicitly [78], independent testing by SMTPedia (September 2026) confirmed that Loops' domain verification requires a return-path MX record on feedback-smtp.us-east-1.amazonses.com, placing Amazon SES in its delivery path [5].

* **Unified Transactional API & Template-Bound SMTP:** Triggers published templates via REST API (transactionalId + dataVariables) with Idempotency-Key support, CC/BCC options, and opt-in Base64 attachments (<4 MB JSON request body, enabled on request); also offers an SMTP relay (smtp.loops.so:587) that uniquely requires a stringified JSON template payload rather than arbitrary raw HTML [5].
* **Notion-Style Visual Editor & MJML Import:** Minimal visual builder supporting custom brand themes, MJML code import, and Figma export plugins (Emailify, Email Love); internally stores templates in proprietary LMX markup rather than exporting raw HTML [83].
* **Lifecycle Workflows & Native A/B Experiments:** Event-triggered activation, onboarding, trial-conversion, and winback workflows with delays, branching, exit conditions, and built-in **Experiment nodes** supporting multi-variant split tests, optional control branches, sample-size controls, and holdout testing [87].
* **Goal Conversion & Engagement Analytics:** Attributes product conversions (such as Free-to-Pro upgrades or onboarding completion) directly to email sends, tracks opens/clicks/bounces/complaints, and filters audiences by prior workflow or campaign engagement [80].
* **Unified Audience, Forms & Preference Center:** Unlimited contact storage (unsubscribed contacts never count toward billing), CSV import with column mapping, dynamic segments, double opt-in, embeddable simple and custom form endpoints, and a branded public Preference Center for mailing lists [87].
* **Wildcard Email Blocklist & Automatic Suppression:** Blocks individual addresses, disposable domains (*@mailinator.com), or entire TLDs (*@*.edu) across forms, CSVs, APIs, and integrations, alongside automatic hard-bounce and complaint suppression plus soft-bounce retries [92].
* **Deep SaaS Integrations, Incoming Webhooks & CRM Auto BCC:** Native incoming webhooks and integrations for Stripe, Clerk, Supabase (including Auth Send Email Hooks), Polar, Attio, Auth [0], PostHog, Segment, RudderStack, Clay, Fivetran, Novu, Zapier, and Make, plus **Auto BCC** to sync outgoing campaign and workflow emails into Salesforce or HubSpot [94].
* **Signed Outgoing Webhooks:** Real-time contact and email event webhooks secured with HMAC headers (Webhook-Signature, Webhook-Id, Webhook-Timestamp) and 30 days of searchable delivery history [97].
* **Developer DX & Safe Sink Testing:** Typed SDKs (JavaScript/TypeScript with Next.js helpers, Go, Nuxt, PHP, Ruby), Loops CLI, rate-limit headers (10 req/sec baseline API; 60 req/60 sec Content API), and reputation-safe test sink domains (@example.com and @test.com) that return 200 OK without delivering real mail [79].
* **Multi-Team Switcher & Group Billing:** Unlimited free team seats, Owner/Member roles, single-login Team Switcher across separate domains/products (enforcing one sending domain per team via envelope. SPF/MX and BIMI), and **Group Billing** to pool contacts across multiple teams onto a single cheaper pricing bracket [98].

### List 4: EmailOctopus (emailoctopus.com) Features

EmailOctopus is an independent, profitable UK-based email marketing platform (Three Hearts Digital Ltd, founded 2015, reporting 100,000+ users and over 15 billion emails sent) that operates exclusively on Amazon SES across both its standard managed service and its BYO-SES product, EmailOctopus Connect [4].

* **Dual Managed & BYO-SES Architecture:** Standard managed EmailOctopus handles all AWS SES infrastructure behind the scenes, while **EmailOctopus Connect** connects directly to a customer's own AWS SES account for unlimited monthly sends [23]. (Important scope limitation: standard hosted EmailOctopus is strictly for marketing and automated subscriber campaigns—it does not provide a transactional email API or SMTP relay [106].)
* **Drag-and-Drop Builder & Brand-Adapted Templates:** Intuitive drag-and-drop editor plus custom HTML import/editing, 100+ mobile-friendly templates automatically adapted to brand colors, and merge tags supporting conditional {% if %} logic, timezone-aware dates, {{TimeToRead}}, {{WebVersionURL}}, and {{ProfileURL}}23.
* **Campaign Scheduling, Gradual Sending & Smart Timing:** Standard scheduling, **Gradual Sending** (spreading large blasts smoothly across up to 24 hours), and **Smart Timing** (delivering automatically when subscribers are most likely to open) [108].
* **Visual Tree-View Automations:** Multi-branch automated sequences triggered by list signups, tags, field updates, or stored dates (birthdays, anniversaries, renewals) with repeatable entry, brand-styled automation templates, and real-time step metrics [23].
* **Forms & Standalone Landing Pages:** Responsive inline, pop-up, and slide-in forms (single-line website embed, hidden Google reCAPTCHA, and official WordPress plugin), standalone shareable landing pages, custom fields, and double opt-in [104].
* **Lists, Tags & AI-Assisted Segmentation:** Tagging, custom fields, behavioral segments, an **AI-assisted segment builder**, and automatic unsubscribing of hard bounces and complaints so bounced/unsubscribed contacts never count toward your bill (note that EmailOctopus does not maintain a global cross-list suppression list—excluded addresses must be imported as unsubscribed per list) [23].
* **1-Click Domain Verification & DMARC Rewriting:** Automated DKIM, SPF, and DMARC setup featuring **Domain Connect 1-click DNS installation** for Cloudflare and Vercel, plus automatic From-address rewriting (user.gmail.com@eomail1.com) so users without a verified domain do not violate Google/Yahoo DMARC policies [115].
* **Permanent Campaign Analytics:** Real-time open, click, bounce, complaint, and unsubscribe reports retained for 30 days on Starter and forever on Pro [23].
* **REST API v2, Batched Webhooks & 1,000+ Integrations:** Full REST API (v2) available on all plans including Free for managing lists, contacts, tags, fields, reports, and automations; **batched webhooks** pushing up to 1,000 contact/engagement events per HTTPS JSON request; 1,000+ integrations (WordPress, BookFunnel, Zapier); Zapier MCP compatibility; and a multi-language AI support chatbot [23].
* **Granular RBAC & Unlimited Seats:** Pro plans include unlimited team seats with four distinct roles—**Admin, Manager, Viewer, and Accountant** (restricted solely to billing invoices and payment cards)—plus a 20% lifetime discount for charities/nonprofits and dedicated IPs historically offered with SES at $29/month [23].

### List 5: MailBluster (mailbluster.com) Features

MailBluster is a high-volume bulk email marketing SaaS originally engineered directly around Amazon SES [2], now offering both multi-provider BYO SMTP (Amazon SES, Postmark, Mailgun, SMTP2GO) and its own bundled **MailBluster Managed SMTP** infrastructure [25].

* **Dual BYO-SES & Managed SMTP Delivery:** Connect your own AWS SES credentials (choosing the optimal AWS region, with automatic pacing at 90% of your SES send rate) or subscribe to **MailBluster Managed SMTP** for zero-config sending, IP blacklist monitoring, and managed reputation protection [25]. (Important scope limitation: MailBluster's help center notes it is a cloud-only marketing/newsletter platform—it cannot be self-hosted and does not currently support transactional email sending [122].)
* **Three Editors & Cross-Brand Portability:** Drag-and-Drop Editor, raw HTML Editor, and WYSIWYG Editor; Pro templates; raw HTML export for templates and campaigns; and one-click **duplication of templates and campaigns across separate Brands** under the same account [122].
* **Campaigns & Built-In A/B Testing:** Regular and A/B split-test campaigns (automatically selecting and dispatching the winner by open or click rate), future scheduling, test emails with live merge tags, resend-to-non-openers segmentation, campaign archiving, and broken-link review (campaign body capped at 120 KB) [122].
* **Multi-Trigger Marketing Automation:** Visual sequence builder allowing up to three triggers per block—subscribe (manual/imported), form signup, tag attach/detach, unsubscribe, campaign open, or specific link click [129].
* **Unlimited Leads & List Hygiene:** Store unlimited leads free of charge; CSV imports up to 10 MB with tags; bulk tagging and bulk unsubscribing; date-based and unopened-lead purging; standard and A/B slicing segments; custom tracking subdomains; and automatic bounce/complaint handling [122].
* **Customizable Double Opt-In & Website Forms:** Dedicated visual editor for Double Opt-In confirmation emails with custom post-confirmation redirect URLs, custom unsubscribe redirection URLs, Action URLs, and configurable inline/pop-up forms paired with Form Performance Reports [122].
* **Multi-Brand Agency Architecture & Team Roles:** Create unlimited **Brands** under one login with independent payment methods per brand, unlimited free team seats with **Admin, Manager, and Viewer** roles, 2FA, a 10-day unpaid-invoice grace buffer, and 3-year data retention plus a 5% annual sending reward on Executive [25].
* **E-Commerce & Developer Integrations:** REST API managing Leads, Fields, Products, and Orders (10 req/sec, 100 req/min; single-lead updates only), a Webhooks add-on, an official WordPress plugin (mailbluster4wp), plus WooCommerce, Salesforce, Zoho, Make, Pabbly Connect, and Integrately connectors [122].
* **Detailed Campaign Analytics:** Real-time Delivery Rate, Open Rate, Click Rate, CTR, CTOR, soft/hard bounce diagnostics, complaint metrics, and CSV lead and report exports [122].

## Shared Core Features vs. Unfamiliar Differentiating Features

Comparing all five websites side by side separates mandatory baseline features (List 6) from the niche, high-leverage capabilities (List 7) that let modern SES wrappers command large markups over raw AWS fees.

### List 6: Similar Features Shared Across All Five Platforms

> 1. **Custom Domain Authentication (DKIM, SPF, DMARC):** Every platform simplifies AWS SES domain identity setup into copy-paste DNS records with automated background verification status checks [45].
> 2. **Real-Time Bounce & Complaint Handling:** All five process AWS SES feedback (via SNS or EventBridge) to distinguish hard vs. soft bounces and spam complaints, automatically suppressing or unsubscribing bad addresses to protect deliverability [49].
> 3. **Reusable Templates with Dynamic Variables:** Every platform hosts reusable templates with merge tags or dataVariables and fallback values so teams update email copy without redeploying backend code [36].
> 4. **No-Code Visual Email Builder + Code Path:** All five pair a visual editor for non-technical users with a code-friendly workflow (raw HTML, React Email, or MJML) [27].
> 5. **Contact Storage & Audience Segmentation:** Every platform stores contacts with custom fields or tags, CSV import/export, and rule-based filtering to target audience subsets [23].
> 6. **Scheduled Sending & Bulk Broadcasts:** All five support scheduling one-to-many newsletters or announcements with automated unsubscribe links [31].
> 7. **Event-Triggered Automation Workflows:** Every platform provides multi-step email sequences with time delays and triggers (welcome, onboarding, re-engagement) [46].
> 8. **Delivery & Engagement Analytics:** All five expose searchable logs or campaign reports tracking deliveries, opens, clicks, bounces, complaints, and unsubscribes [53].
> 9. **REST APIs, API Key Auth & Outbound Webhooks:** All five expose API-key-authenticated HTTP endpoints and push real-time event payloads to customer webhooks [50].
> 10. **Multi-User Workspaces & Team Collaboration:** Every platform supports team collaboration with role controls across workspace members [31].

### List 7: Unfamiliar, Niche, and High-Leverage Differentiating Features

These twelve less-obvious capabilities distinguish top SES-backed platforms from generic relays—and several translate directly into competitive wins in Addis Ababa:

> 1. **Concurrency-Safe Delivery Throttling (delivery.throttle) — Plunk:** Beyond standard idempotency keys, developers pass throttle: { window: '24h', key: org.id } in an API call so noisy microservices never spam users with duplicate alerts, without writing client-side Redis locks or cron jobs [62].
> 2. **Hosted AI-Ready Inboxes & Inbound Threading — Resend:** Instead of pushing raw MIME payloads to a webhook, Resend hosts persistent custom-domain inboxes with threads, folders, team assignment, and configurable AI triage agents [32].
> 3. **MCP Servers with Human-in-the-Loop Send Approval — Resend & Plunk:** Native Model Context Protocol servers allow AI coding assistants (Claude, Cursor) to manage templates, segments, and drafts while requiring human confirmation before any email actually sends [1].
> 4. **CLI Local Webhook Tunneling (webhooks listen) — Resend:** Developers working on localhost can stream live delivery and bounce webhooks straight to their terminal without manually configuring tunnels or staging servers [44].
> 5. **Template-Bound SMTP Relay — Loops:** Rather than accepting arbitrary raw MIME over SMTP, Loops' SMTP endpoint accepts stringified JSON referencing a published transactionalId, guaranteeing that even legacy frameworks send approved branded templates [5].
> 6. **Wildcard Domain & TLD Blocklists — Loops:** Tenants block disposable providers (*@mailinator.com) or entire TLDs (*@*.edu) across forms, CSVs, and APIs before junk addresses ever enter their database or inflate bounce rates [92].
> 7. **Reputation-Safe Sink Test Domains (@example.com, @test.com) — Loops & Resend:** Automated tests hit real API endpoints and receive valid 200 OK responses without dispatching to AWS SES or risking test-bounce suspensions [81].
> 8. **Gradual Sending & Smart Timing — EmailOctopus:** Smoothly paces large blasts over up to 24 hours (preventing recipient server throttling or website traffic spikes) or times sends to each subscriber's historical open window [108].
> 9. **Domain Connect 1-Click DNS & Automatic DMARC From-Rewriting — EmailOctopus:** Eliminates DNS errors via 1-click Cloudflare/Vercel authorization, and automatically rewrites unverified @gmail.com senders to a platform domain so non-technical offices never fail DMARC checks [115].
> 10. **Dedicated "Accountant" RBAC Role & Multi-Brand Billing — EmailOctopus & MailBluster:** Giving finance staff login access *solely* to download VAT invoices and pay bills—or letting local web agencies manage multiple client brands with separate billing under one account—directly mirrors how Ethiopian companies operate [120].
> 11. **Automated Secret-Leak Revocation (GitHub & TruffleHog) — Resend:** Automatically revokes leaked API keys when a developer accidentally pushes .env to a public repository, preventing spammers from hijacking your AWS SES quota [55].
> 12. **Native AWS SES Multi-Tenant Isolation & Auto-Pause Policies — AWS SES (Platform Layer):** Introduced in August 2025 (with Service Quota increases added in November 2026), AWS SES natively isolates each customer inside a dedicated SES Tenant with its own verified identities, configuration set, and automated **Standard or Strict** pause policies so one spammy client cannot bring down your master AWS account [140].

The feature-coverage matrix below maps these 14 capabilities across all five platforms alongside build difficulty and your recommended phased rollout in Addis Ababa.
![Feature coverage across the five platforms](images/feature-coverage-matrix.png)

*What the chart shows* (coverage: ● full, ◐ partial, – none; difficulty and phase are the report's estimates):

| Capability | Resend | Plunk | Loops | EmailOctopus | MailBluster | Difficulty | Report's phase |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| Transactional REST API | ● | ● | ● | – | – | Low | 1 (MVP) |
| Domain auth (DKIM/SPF/DMARC) | ● | ● | ● | ● | ● | Medium | 1 |
| Auto bounce/complaint suppression | ● | ◐ | ● | ◐ | ● | Medium | 1 |
| SMTP relay | ● | ● | ◐ | – | – | Medium | 1 |
| Signed outbound webhooks + retries | ● | ◐ | ● | ● | ◐ | Medium | 1 |
| Searchable logs and analytics | ● | ● | ● | ● | ● | Low | 1 |
| Templates + variables | ● | ● | ● | ● | ● | Low | 1 |
| Multi-tenant SES isolation and guardrails | ● | ● | ● | ● | ● | High | 1 |
| Broadcasts and contact segmentation | ● | ● | ● | ● | ● | Medium | 2 (Growth) |
| Delivery throttling and idempotency | ◐ | ● | ● | ◐ | – | Medium | 2 |
| Drag-and-drop email editor | ● | ● | ● | ● | ● | Very high | 2 |
| Visual automation workflows and A/B tests | ● | ● | ● | ● | ● | Very high | 3 (Scale) |
| Inbound email / hosted inboxes | ● | ● | – | – | – | High | 3 |
| MCP server / AI agents | ● | ● | – | ◐ | – | Medium | 3 |
| **Total (full + partial)** | 13 | 12+2 | 10+2 | 8+3 | 9+1 | | |

Where each feature lands in Lakio is in [`feature-difficulty.md`](feature-difficulty.md#where-each-feature-lands-in-lakio).
Two structural patterns emerge from this matrix. First, **EmailOctopus and MailBluster omit transactional APIs entirely**—they win purely on low-cost newsletters and marketing workflows—whereas **Resend and Plunk bridge both developers and offices** by pairing REST APIs with drop-in SMTP relays [37]. Second, the most complex UI features (drag-and-drop editors, visual automation engines, and hosted inboxes) sit in **High / Very High** engineering difficulty and are unnecessary to close your first 20–50 paying customers in Addis Ababa.
