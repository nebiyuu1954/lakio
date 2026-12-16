- **Status:** proposed
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Implementation:** partial

# Public Website

Every page of Lakio's public website: what it is for, what it says section by section, where it links, and which version switches it on. This file owns the website's **structure and content only**. Colours, fonts, buttons, and the rest of the look are in [`website-ui.md`](../architecture/frontend/website-ui.md); the mascot's behaviour is out of scope here.

The plan comes from studying ten competitor websites ([website research](../research/market/website-structure/README.md)); the research's own suggestions are in its [comparison](../research/market/website-structure/comparison.md). The product the site describes is set by [`versions.md`](versions.md).

## How the website grows without redesigns

Decided 2026-12-16 (`SC-6`): **build the full frame once, publish only what exists.**

- **Every page is made from a template.** The site has a fixed set of page templates (below). A new feature means filling in a template, never designing a new page.
- **Menus and footer come from one page list.** Each page in that list has a "live" switch. Switching a page on adds it to the menus, footer, sitemap, and search at once.
- **Future pages are written early as hidden drafts.** A draft is never linked, listed, or indexed. It goes live in the same batch that ships its feature.
- **No "coming soon" pages; labels only on the homepage.** A page for an unbuilt feature is never published. Since 2026-12-16 (owner's decision) the homepage may show a future capability with a "Coming soon" label and no link, so visitors see the whole product; the label goes when the feature ships.
- **Prices are never typed into pages.** Every price shown comes from the pricing data that [M4](../roadmap/m4-money.md) owns, so a price change updates every page together.
- **Ready for a second language.** Pages are written in English first, and the frame leaves room for an Amharic version at `/am/...` without a redesign; when it starts is `SC-14`. Language is chosen separately from currency.

## Page templates

| Template | Used by | Fixed parts |
| :--- | :--- | :--- |
| **Marketing page** | Home, Why Lakio, Security, About | Hero (headline, one sentence, two buttons), content sections, final call to action |
| **Pricing page** | Pricing | Calculator, plan or pack cards, how to pay, comparison table, FAQ |
| **Feature page** | Every product feature | Hero, what it does, how it works in three steps, code sample, limits, related docs, final call to action |
| **Guide** | Guides, framework recipes, migrate guides | Title, who it is for, time needed, numbered steps, troubleshooting, next guide |
| **Comparison page** | Compare hub and each "Lakio vs X" page | Short honest summary, side-by-side table, when the other product fits better, how to switch |
| **Use-case page** | Fintech, e-commerce, schools, NGOs (v2) | The problem, how Lakio solves it, example emails, a short customer quote when available |
| **Article** | Changelog entries, blog posts, customer stories | Title, date, body, related links |
| **Legal page** | Terms, Privacy, Acceptable Use, Report abuse | Title, last updated date, numbered sections, contact line |
| **Plain-text file** | `llms.txt`, `pricing.md` | Plain text written for AI assistants |

## Site map

"Launch" means the public site that opens for the paid beta ([M6](../roadmap/m6-paid-beta.md)). Every other page is a hidden draft until its version ships.

| Page | Address | Template | Goes live |
| :--- | :--- | :--- | :--- |
| Home | `/` | Marketing | Launch |
| Pricing | `/pricing` | Pricing | Launch |
| Why Lakio | `/why-lakio` | Marketing | Launch |
| Security and sender vetting | `/security` | Marketing | Launch |
| About | `/about` | Marketing | Launch |
| Contact and support | `/contact` | Marketing | Launch |
| Changelog | `/changelog` | Article list | Launch |
| Docs | `/docs` | Docs (see below) | Launch |
| Status | status subdomain | Hosted status page | Launch |
| Terms, Privacy, Acceptable Use, Report abuse | `/legal/...` | Legal | Launch |
| Page not found | any unknown address | Marketing (short) | Launch |
| Files for AI assistants | `/llms.txt`, `/pricing.md` | Plain text | Launch |
| Feature pages: Email API, Domains and deliverability, Webhooks and logs, Sandbox Inbox | `/features/...` | Feature | Launch |
| Guides | `/guides/...` | Guide | Months 1–3 after launch |
| Send email with a framework | `/guides/send-email-with-...` | Guide | Months 1–3 after launch |
| Compare hub and migrate guides | `/compare`, `/compare/...` | Comparison, Guide | Months 1–3 after launch |
| DNS checker (free tool) | `/tools/dns-checker` | Feature (with a form) | Months 3–6 after launch |
| Blog | `/blog` | Article list | Months 3–6 after launch |
| Customers | `/customers` | Article list | When beta users agree to be named |
| Feature pages: SMTP, Templates, Contacts and segments, Campaigns, Unsubscribe and preferences, Tracking, Email verification, SDKs | `/features/...` | Feature | v2, each with its feature |
| Integrations: WordPress, Odoo, Chapa | `/integrations/...` | Feature | v2 |
| Use cases: fintech codes, e-commerce receipts, schools, NGOs | `/use-cases/...` | Use case | v2 |
| Template gallery | `/templates` | Article list | v2, with templates |
| Startup and NGO programme | `/programmes` | Marketing | v2 |
| Amharic site | `/am/...` | Every template | When `SC-14` is decided (lean: v2) |
| Feature pages: Workflows, Inbound email, Dedicated IPs, Agency billing, CLI and MCP | `/features/...` | Feature | v3, each with its feature |
| Enterprise | `/enterprise` | Marketing | v3 |
| Glossary, brand kit, careers, partners | `/glossary`, `/brand`, `/careers`, `/partners` | Article list, Marketing | Later, if needed |

## Header

| Position | Launch | Added later |
| :--- | :--- | :--- |
| Left | Lakio logo (links to Home) | |
| Product menu | Three groups, each item with a one-line description. **Send:** Email API. **Deliver:** Domains and deliverability, Security and sender vetting. **Observe:** Webhooks and logs, Sandbox Inbox. A bottom strip: "What shipped recently", linking to the Changelog | v2: an **Engage** group (SMTP, Templates, Contacts and segments, Campaigns). v3: an **Automate** group (Workflows, Inbound email) |
| Pricing | Link | |
| Docs | Link | |
| Resources menu | Guides, Changelog, Status | Blog, Compare, DNS checker, Customers, Template gallery |
| Why Lakio | Link | v2: a **Solutions** menu takes this spot (use cases), and Why Lakio moves into it |
| Right side | Log in (quiet), **Start free in sandbox** (main button) | v2: English / አማርኛ language switch. v3: Contact sales, once Enterprise exists |

## Footer

| Column | Launch | Added later |
| :--- | :--- | :--- |
| **Product** | Email API, Domains and deliverability, Webhooks and logs, Sandbox Inbox, Pricing, Changelog | Every v2 and v3 feature page, Integrations, Template gallery |
| **Developers** | Docs, Quickstart, API reference, Status, `llms.txt` | Guides, framework guides, DNS checker, SDKs, Compare |
| **Company** | About, Why Lakio, Security and sender vetting, Contact | Blog, Customers, Programmes, Careers |
| **Legal** | Terms, Privacy, Acceptable Use, Report abuse | Data processing agreement, cookie policy (only if tracking cookies are ever added) |

Bottom bar: a live "all systems working" status line linking to the status page, "© Lakio, Addis Ababa, Ethiopia", and social links. v2 adds the language switch.

## Page by page

### Home (`/`)

Decided 2026-12-16: the homepage describes **the whole product** (v1 to v3) for **both developers and business teams**, in about 13 blocks counting header and footer. Every capability comes from one list ([`platform.ts`](../../frontend/src/modules/public/content/platform.ts)); one that has not shipped shows a "Coming soon" label and no link.

| # | Section | What it says | Buttons and links |
| :--- | :--- | :--- | :--- |
| 1 | Hero | Every email your business sends, delivered and paid in birr: codes, receipts, newsletters, and journeys from one platform. | Start free in sandbox; For developers (jumps to section 3) |
| 2 | Fact strip | Built on Amazon SES · Priced in birr · Every sender reviewed · Local support. Replaced by real customer logos once customers agree. | None |
| 3 | Built for developers and business teams | Two tabs. **Developers:** the API call in four languages, Sandbox Inbox, webhooks, SDKs, AI tools. **Business teams:** SMTP for WordPress and Odoo, templates, contacts, campaigns, opens and clicks, workflows. | Feature pages; Start free |
| 4 | One platform for every email | Five tabs (Send, Engage, Automate, Deliver, Observe), each listing its capabilities; Automate shows a drawn welcome journey, Observe the life of one email. | Feature pages |
| 5 | Built to reach the inbox | Sender review, automatic pausing, the block list, separate data. | Security |
| 6 | Made for Ethiopian businesses | Birr prices, transfer and Telebirr, Chapa, VAT invoices, local support. | Why Lakio |
| 7 | Who uses Lakio | Fintech, online shops, schools, SaaS, NGOs, businesses on WordPress and Odoo. | Solutions pages, later |
| 8 | Pricing teaser | The birr calculator. | See pricing |
| 9 | What's new | The three latest Changelog entries. | Changelog |
| 10 | FAQ | Non-developers, paying without a foreign card, SES, the go-live review, free testing, data location, newsletters. | Contact |
| 11 | Final call to action | Your first email is one API call away. | Start free in sandbox |

A customer-story block joins after section 7 once a real customer agrees to be quoted; the site never shows invented logos, numbers, or quotes. The FAQ leaves out the wallet-at-zero question until `BL-5` is decided.

### Pricing (`/pricing`)

1. **Headline and model in one line:** a prepaid birr wallet, charged per email sent.
2. **Calculator:** emails per month (and later, attachment size), showing the monthly cost in birr and the price per 1,000 emails.
3. **Packs or tiers:** cards with the birr price and the price per 1,000 on each card. The shape (packs or a pure wallet) is decided in M4 (`BZ-1`).
4. **How to pay:** bank transfer or Telebirr with a receipt upload, credited after review. v2 adds Chapa for instant top-ups.
5. **What every account gets:** a short list of included features (Sandbox Inbox, logs, webhooks, team members, VAT invoices).
6. **FAQ:** does unused balance roll over, refunds, VAT invoices and withholding, what happens at zero balance, rate limits, test sends are free.
7. **Final call to action:** Start free in sandbox; a link to `pricing.md` for AI assistants.

Until `BZ-1` is decided, the page shows the research's sample tiers under a clear "sample prices" note, and the FAQ answers only what is decided: rollover, refunds, withholding, zero balance, and rate limits join when their questions are.

### Why Lakio (`/why-lakio`)

Says openly that Lakio sends through Amazon SES and explains what Lakio adds. Sections: the problem (foreign cards, dollar prices, mail from shared hosting landing in spam); what Lakio adds (birr billing, domain set-up in plain language, sender review, per-customer limits, logs and webhooks, local support); a side-by-side of "raw SES" and "SES through Lakio"; who Lakio is for now (developers) and next (v2: businesses using WordPress and Odoo); final call to action.

### Security and sender vetting (`/security`)

How Lakio protects every customer's inbox placement and data. Sections: the go-live review and why every sender goes through it; automatic pausing when bounces or complaints climb; separate data for every workspace; API keys (hashed, scoped, revocable) and team roles; where data is stored and how long it is kept; how to report a security problem. Links to Acceptable Use, Report abuse, and Privacy.

### About (`/about`)

The founder's story and why Lakio was built in Addis Ababa; the mission in one sentence; three values (simple, correct, local); a contact line. The built page carries a draft story, marked in the code, for the owner to rewrite in their own words before launch.

### Contact and support (`/contact`)

Support email, the Telegram chat (`SC-12`), support hours in East Africa Time, links to Docs and Status, and a separate "Report abuse" address and link. No sales form until Enterprise exists. Until Lakio's domain is chosen, every address and link uses a `lakio.example` placeholder set in one content file (`site.ts`).

### Changelog (`/changelog`)

A dated list of shipped improvements, newest first. Each entry: date, title, what changed in plain words, and links to its docs. It starts with one entry per feature built before launch, dated by its decision record; a batch that ships a customer-visible change adds its entry. The Product menu's "What shipped recently" strip shows the latest entry.

### Docs (`/docs`)

The docs content belongs to each feature's own file in [`../features/`](../features/); the website only gives it a home. Sections at launch: Introduction; Quickstart (first email in five minutes); Sending (single, batch, attachments, idempotency); Domains and DNS records; Sandbox Inbox and test keys; Webhooks (events, signatures, retries); Logs and message statuses; Suppression; API keys and roles; Errors (every error code and what to do); Limits and rate limits; Billing for developers; API reference (generated from the OpenAPI schema, [M3](../roadmap/m3-developer-experience.md)).

### Legal (`/legal/...`)

- **Terms of service:** the contract, including prepaid balance rules.
- **Privacy policy:** what personal data Lakio holds and why.
- **Acceptable use policy:** what may never be sent (no purchased lists, no spam, no phishing), and what happens on breach.
- **Report abuse:** a short page with an address and form fields for reporting unwanted email sent through Lakio, linked from every footer.

These need a local lawyer's review before launch ([market research](../research/market/ethiopia-economics-and-compliance.md)). The built pages are drafts that say so at the top; they leave refunds, balance expiry, and the zero-balance rule to the Pricing page until `BZ-1` and `BL-5` are decided. Report abuse gives the abuse address and what to include; its form waits for a backend endpoint.

### Page not found

One sentence saying the page went missing, with links to Home, Docs, Status, and Contact, inside the website frame. Unknown addresses inside the dashboard keep the dashboard's own page.

### Files for AI assistants

- **`/llms.txt`:** what Lakio is, who it is for, and links to the main pages and docs.
- **`/pricing.md`:** the current birr prices in plain text, generated from the same pricing data as the Pricing page.

Both are generated at build time from the website's page list and pricing data, so they always match the pages.

### Feature pages (`/features/...`)

Each uses the Feature template. At launch:

- **Email API:** single and batch sends, attachments, safe retries; code sample; limits.
- **Domains and deliverability:** adding a domain, the DNS records shown, verification, suppression, what "deliverability" means.
- **Webhooks and logs:** the events sent, signatures, retries, searching message history.
- **Sandbox Inbox:** test keys send nothing real and cost nothing; every test email can be opened in the dashboard.

Like the rest of the site, each page describes Lakio as it will be at launch: webhooks and the Sandbox Inbox arrive in [M3](../roadmap/m3-developer-experience.md), before the site goes public. "Read next" shows only live pages.

v2 and v3 feature pages follow the same template and go live with their feature ([v2](../roadmap/v2.md), [v3](../roadmap/v3.md)).

### Guides, framework guides, and compare (months 1–3)

- **Guides:** SPF, DKIM, and DMARC in plain words; keeping email out of spam; sending one-time codes reliably; reading bounces and complaints.
- **Send email with a framework:** one page per framework, starting with the stacks most used locally (`SC-13`).
- **Compare and migrate:** one honest hub page, "paying in dollars or in birr", then guides for moving from SendGrid and from raw Amazon SES. Each comparison page includes when the other product fits better.

### Later pages

The DNS checker checks a domain's SPF, DKIM, and DMARC records and suggests fixes. The Blog carries launch notes and Ethiopian developer stories. Customers holds short case studies. The v2 use-case pages each describe one local business problem with example emails. The template gallery shows ready-made receipt, password reset, and welcome emails.

## Open questions

Tracked in [`open-questions-and-risks.md`](open-questions-and-risks.md): `SC-11` (the mascot's name), `SC-12` (support chat channel), `SC-13` (first framework guides), `SC-14` (when the Amharic site and Amharic support begin).
