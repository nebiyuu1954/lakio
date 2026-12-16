- **Status:** snapshot
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** live website research, 16 December 2026

> **Research, not decisions.** This is how Plunk's public website was built on 16 December 2026. Websites change often: check the live site before relying on a detail. Lakio's own website plan lives in [`docs/product/website.md`](../../../product/website.md). Back to [the folder guide](README.md).

# Plunk: public website structure

Research date: 2026-12-16. Method: live pages fetched directly (raw HTML via curl, WebFetch, and a real browser pane to open the dropdown menus that only render on click). Both sitemaps were read in full. Headline text is paraphrased or quoted only a few words at a time. Nothing here is from memory.

Method notes:

- WebFetch returned HTTP 404 for `https://www.useplunk.com/`, while a normal browser request (curl, browser pane) to the same URL returned 200. Everything on Plunk below comes from the browser or curl copies.

## Homepage, top to bottom: every section in order

### Takeaway

Plunk's homepage is a calm, light, minimal page in 11 sections: hero, logos, three value props, a features bento, one-contact timeline, AI agent, "replace your stack" comparisons, pricing teaser, testimonials, FAQ, final CTA. Every section shows small "live UI" cards instead of screenshots.

### Cited Findings

**Plunk homepage (https://www.useplunk.com/), in order**
1. **Hero.** H1 "The open-source email platform". Sub: transactional email, marketing campaigns and automated workflows, "all against one contact list". CTAs: "Start for free" (https://next-app.useplunk.com/auth/signup) and "Read the docs" (https://docs.useplunk.com). Below the CTAs sit floating mini UI cards: "Transactional: Password reset, Delivered", "Campaign: Sent to 12,480 contacts", a contact chip (Ana Ruiz, Subscribed), "Workflow: Onboarding, step 2 of 4", and "Segment: Pro customers". — [Plunk home](https://www.useplunk.com/) (raw HTML and browser screenshot)
2. **Logo strip "Built into products at".** Six customer logos linking to the customers' sites: Krumzi, Waidwissen, Dodo Payments, SnowSEO, Viral, Superblog. — [Plunk home](https://www.useplunk.com/)
3. **"Simple to start. Serious at scale."** Three cards, each with a mini UI illustration:
   - "Sending in five minutes": a domain card with SPF and DKIM "Verified" and "Ready to send".
   - "Pay per email, never per contact": a usage receipt card (48,210 contacts Free; 10,000 emails €10.00).
   - "No lock-in": Plunk Cloud (EU) vs your own servers, with a link "Read the source on GitHub".

   — [Plunk home](https://www.useplunk.com/)
4. **"Everything you need. Nothing you don't."** Sub: every plan includes all of it.
   - Two large feature panels. **Workflows**: an animated-style flow (trigger, then send email, then wait 3 days, then a condition with Yes/No branches), with the link "How workflows work" → /features/workflows. **Segments**: a "Pro, gone quiet" segment card with a live count and contacts joining or leaving, with the link "How segments work" → /features/segments.
   - Then an "Also in every plan" grid of six small cards, each with a mini UI and a link: Inbound email (/features/inbound-email), Campaigns and analytics (/features/campaigns), Email editor (/features/email-editor), SMTP (/features/smtp), Email validation (/tools/verify-email), Reputation monitoring (no link).

   — [Plunk home](https://www.useplunk.com/)
5. **"One contact, complete history."** Explains that a receipt, a newsletter and a reply usually live in three products, but here they are one feed. Visual: one contact's timeline mixing Transactional, Campaign, Inbound and Workflow events. — [Plunk home](https://www.useplunk.com/)
6. **"Your agent can run your email."** Connect Claude, Cursor or any MCP client. Visual: a chat in which the agent drafts a win-back campaign and asks "Send this campaign to 2,431 people?" with Send and Keep-as-draft buttons. Copy says anything that sends waits for approval. Link "Explore the MCP server" → /features/mcp. — [Plunk home](https://www.useplunk.com/)
7. **"Replace your email stack."** Sub: most teams pay for two of these at once. Cards: Resend, SendGrid, Mailchimp, Customer.io and Mailgun, each "vs Plunk" and linking to /vs/{name}, plus "All comparisons" → /vs. — [Plunk home](https://www.useplunk.com/)
8. **Pricing teaser "Simple. Transparent."** €0.001 per email, contacts free, free plan of 1,000 emails a month. A price-comparison bar shows Plunk €0.001 (base), SendGrid $0.002 (1.7x), Mailgun $0.003 (2.5x) and Mailchimp $0.004 (3.3x), with a footnote on the basis (10,000 emails a month, €1 = $1.20). CTAs: "Start for free" (signup) and "Pricing details" (/pricing). — [Plunk home](https://www.useplunk.com/)
9. **"What customers say."** Six text testimonials from named founders, with avatars: GraphQL Editor, UnwindHR, Brapi, Landingly, Smoothey, and an operations manager at Resend. — [Plunk home](https://www.useplunk.com/)
10. **"Frequently asked questions."** Five questions: how Plunk differs; transactional support; newsletters and broadcasts; languages and frameworks (REST plus SMTP); what it costs. — [Plunk home](https://www.useplunk.com/)
11. **Final CTA "Start sending in 5 minutes."** Free plan, no credit card. "Start for free" and "Read the docs". — [Plunk home](https://www.useplunk.com/)

A markdown twin of the page exists at /index.md. The footer says "Reading this with electronic eyes? This page has a .md Markdown cut." That twin also includes a "Key facts" table (price, 5,000+ GitHub stars, unlimited contacts, under 5-minute setup, AGPL-3.0) that does not appear as a separate visual section. — [Plunk index.md](https://www.useplunk.com/index.md)

### Inferences

- Both homepages prove the product with **drawn mini-UI cards rather than full screenshots**, which keeps the page light. That fits a mascot-led design, because the bird could "land" on these cards.

- Both put **AI agents / MCP** on the homepage (Plunk: its own section; Loops: the hero itself). In December 2026 this has become table stakes for developer email sites.

- Plunk leads on **price and openness** (per-email, open source, EU). Loops leads on **lifecycle marketing for SaaS teams**, with sales motion (Book a demo, Enterprise).

### Gaps

- Animations: I captured static DOM and screenshots only. Whether Plunk's hero cards or Loops' workflow diagram animate on scroll was not verified frame by frame.

## Header navigation

### Takeaway

Both headers are short, with 4 to 5 items. Plunk: Features (dropdown), By humans, Pricing, Docs, then GitHub stars, Sign in, Start for free.

### Cited Findings

**Plunk header** — [Plunk home](https://www.useplunk.com/) (browser, with the Features menu opened)
- Logo "Plunk" → /
- **Features** (button, dropdown with a 2-column grid, each item with an icon, title and one-line description):
  - Transactional email: send from your app with one API call → /features/transactional-email
  - Scheduling and throttling: send later, or at most once a day → /features/scheduling-and-throttling
  - Campaigns: newsletters and product updates → /features/campaigns
  - Workflows: automate email from product events → /features/workflows
  - Segments: audiences that stay up to date → /features/segments
  - Email editor: visual and HTML in one editor → /features/email-editor
  - Inbound email: receive email at your domain → /features/inbound-email
  - SMTP: send from any existing client → /features/smtp
  - MCP server: let your agent run your email → /features/mcp
  - Bottom bar of the dropdown: "See what shipped recently" with "Changelog →"
- **By humans** → /made-by-humans
- **Pricing** → /pricing
- **Docs** → https://docs.useplunk.com (opens a new tab, external-link icon)
- Right side: GitHub icon with "5k" (aria-label "Plunk on GitHub, 5,000+ stars") → github.com/useplunk/plunk; **Sign in** → next-app.useplunk.com/auth/login; **Start for free** (black pill button) → next-app.useplunk.com/auth/signup. There is a mobile "Open main menu" hamburger.

### Inferences

- Plunk's "By humans" item turns its brand story (solo indie founder) into a top-level nav item. It is an unusual personality move, comparable to a mascot.

### Gaps

- Mobile menu contents were not opened for either site.

## Footer

### Takeaway

Plunk's footer is large and SEO-driven: a brand blurb and socials, then 7 columns (Product, Checkers, Features, Compare, Community, Legal, Guides), copyright, and a markdown-version link.

### Cited Findings

**Plunk footer** — [Plunk home](https://www.useplunk.com/) (raw HTML)
- Brand block: the tagline (open-source email platform for transactional, marketing and automation; EU-hosted, GDPR compliant). Socials: Twitter (twitter.com/useplunk), GitHub (github.com/useplunk), Discord (/discord).
- **Product**: Pricing, Amazon SES dashboard (/aws-ses), EU hosting & GDPR (/eu), Open source (/open-source-email-platform), Changelog, Documentation, Guides, Tools, Made by humans.
- **Checkers**: SPF checker, DMARC checker, DKIM checker (under /tools/).
- **Features**: Transactional email, Scheduling and throttling, Campaigns, Workflows, Segments, Email editor, Inbound email, SMTP, MCP server.
- **Compare**: All comparisons (/vs), vs Mailchimp, vs SendGrid, vs Resend, vs Brevo, vs Mailgun, vs Kit (/vs/convertkit).
- **Community**: Discord, GitHub, Status (status.useplunk.com).
- **Legal**: Privacy, Terms, DPA.
- **Guides**: Email deliverability, Transactional vs marketing, What is DKIM?, What is SPF?, What is DMARC?, Email open rates, Email bounce rates.
- Bottom: "© 2026 Plunk. All rights reserved." plus the ".md Markdown cut" link (/index.md). No theme toggle and no language switcher were found.

### Inferences

- Plunk's footer is mostly an **internal-linking hub** for SEO pages (features, vs, guides, tools). Loops keeps its footer smaller and moves SEO depth into hub pages (/resources, /compare, /tools, /glossary).

- Both sites address **AI agents** directly in the footer: Plunk with a markdown twin of every page, Loops with llms.txt and an agent feedback API.

### Gaps

- None material.

## Full public site map

### Takeaway

Plunk's sitemap has 79 URLs. They are almost all programmatic SEO pages: 16 "vs" pages, 8 "alternatives", 17 guides, 9 "send-email/{framework}", 8 tools and 9 features. There is no blog, no customers section, no about or careers page, and no templates.

### Cited Findings

**Plunk** — [Plunk sitemap-0.xml](https://www.useplunk.com/sitemap-0.xml) (79 locs; the index is at /sitemap.xml)
- **Home**: / (markdown twin /index.md)
- **Features (9)**: /features/transactional-email, /scheduling-and-throttling, /campaigns, /workflows, /segments, /email-editor, /inbound-email, /smtp, /mcp. Each feature page follows the same pattern (sampled /features/transactional-email and /features/mcp): hero with "Start for free" and a docs link, "What you get" cards, a mid section (code sample or guardrails), an "X or Amazon SES directly" style comparison, a FAQ, a final CTA, and a related-features grid. — [Transactional email](https://www.useplunk.com/features/transactional-email); [MCP](https://www.useplunk.com/features/mcp)
- **Positioning landing pages**:
  - /aws-ses: "The dashboard Amazon SES is missing". It covers what Plunk adds to SES, a SES console vs Plunk table, a "bring your own SES account" setup in three steps (IAM user, SES events, domain), FAQ and CTA. — [AWS SES page](https://www.useplunk.com/aws-ses)
  - /eu: "Email infrastructure that stays in Europe". GDPR, three listed sub-processors, Plunk vs a US provider, FAQ. — [EU page](https://www.useplunk.com/eu)
  - /open-source-email-platform: what is in the repository, open-source email tools compared, FAQ, CTA "Self-hosting guide". — [Open source page](https://www.useplunk.com/open-source-email-platform)
- **Pricing**: /pricing
- **Compare (16)**: the /vs hub lists 15 rivals with one-line category tags: SendGrid, Mailgun, Mailchimp, Postmark, Customer.io, Loops, Kit, ActiveCampaign, MailerLite, Klaviyo, Bento, Mailjet, Buttondown, Amazon SES, useSend. It links to /alternatives/plunk ("see when another tool is the better fit"). Each /vs page (sampled /vs/resend) has: hero, "How Plunk differs" (3 cards), "Which one is right for you?" (Choose Plunk if / Choose X if), a feature-by-feature table, FAQ, CTA, and related comparisons. — [vs hub](https://www.useplunk.com/vs); [vs Resend](https://www.useplunk.com/vs/resend)
- **Alternatives (8)**: /alternatives/customerio, loops, mailchimp, mailgun, **plunk** (an honest "alternatives to us" page), postmark, resend, sendgrid. Format (sampled /alternatives/loops): why teams look beyond X, a numbered list of 5 alternatives with Plunk first and marked "(us)", FAQ, CTA. — [Loops alternatives](https://www.useplunk.com/alternatives/loops)
- **Guides (17)**: the /guides hub is grouped as Authentication (SPF, DKIM, DMARC), Deliverability (deliverability, bounce rate, sender reputation), Engagement (open rate, CTR, marketing best practices), Fundamentals (transactional vs marketing, email API guide), and Migration (from Resend, SendGrid, Mailchimp, Loops). — [Guides hub](https://www.useplunk.com/guides)
- **Send-email framework pages (9)**: hub /send-email, plus nextjs, nodejs, python, django, laravel, rails, go, supabase. Each has: before you send (create project, verify domain, send), send with the API, send over SMTP, FAQ, CTA, and sibling framework links. — [Send email hub](https://www.useplunk.com/send-email); [Python](https://www.useplunk.com/send-email/python)
- **Free tools (9)**: the /tools hub groups "Check your domain" (SPF, DKIM, DMARC, MX checker) and "Check a message" (email headers analyzer, spam checker, email verification, markdown to email). — [Tools hub](https://www.useplunk.com/tools)
- **Changelog**: /changelog, monthly H2 groups (December, November, October 2026...), and "View commits on GitHub". — [Changelog](https://www.useplunk.com/changelog)
- **About / brand**: /made-by-humans, a solo-founder page ("Software built by a person"; Transparent and Grateful values; founder photo; credits LogSnag's "run by a human" page as its inspiration). — [Made by humans](https://www.useplunk.com/made-by-humans)
- **Legal**: /privacy, /terms, /dpa.
- **Off-site**:
  - Docs at docs.useplunk.com, with top tabs Documentation, Recipes, API reference and Self-hosting. The sidebar includes Quickstart, API keys, Transactional emails, Campaigns, Templates, Template language, Scheduling, Throttling, Idempotency, Localization, Tracking, Contacts, Custom fields, Importing, Segments, Segment filters, Unsubscribe pages, List hygiene, Workflows, Webhooks, Webhook events, Verifying domains, Receiving emails, 2FA, Billing, Data retention and MCP server. Recipes include waitlist, double opt-in, sync unsubscribes and usage-limit warnings. Self-hosting covers Docker, AWS SES setup and environment variables. — [Plunk docs](https://docs.useplunk.com/)
  - Also off-site: status.useplunk.com, github.com/useplunk/plunk, and /discord (a redirect).
- **Not present**: /blog returns 404. There are no customers or case-study pages, no careers, no templates gallery, no integrations directory, no security/trust page, and no contact-sales page. — [Plunk blog 404](https://www.useplunk.com/blog)

### Inferences

- Plunk is a **solo-founder, SEO-machine** site: few "company" pages and many templated comparison, guide, framework and tool pages. Loops is a **funded-company** site: customers, careers, credits, a trust portal, demo booking, plus an even bigger content library (glossary, templates, examples).

- Both run the same four SEO plays: **vs/compare pages, free DNS/deliverability tools, migration guides, and AI-agent pages**. Plunk adds "send email from {framework}" pages and an honest "alternatives to us" page. Loops adds a glossary, a templates gallery, examples and a "powered-by" viral-loop page.

### Gaps

- Not every individual article, template or changelog entry was opened. Counts and examples come from the sitemaps.

## Pricing page structure

### Takeaway

Plunk has two plan cards (Free, and pay-as-you-go at €0.001 per email), an "every feature, every plan" grid, a self-host block and a CTA, with no FAQ.

### Cited Findings

**Plunk /pricing** — [Plunk pricing](https://www.useplunk.com/pricing)
- H1 "Simple, transparent pricing". Sub: free 1,000 emails a month; paid €0.001 per email; unlimited contacts.
- **Card 1, "Free forever"**: 1,000 emails a month, no credit card. Includes transactional, workflows, campaigns, inbound, validation, custom domains, click and open tracking, and unlimited contacts. Carries Plunk branding. CTA "Start for free".
- **Card 2, "Pay as you grow"**: €0.001 per email. Everything in Free, no branding, a **monthly spend cap**, unlimited emails. CTA "Get started".
- No toggle, slider or contact-sales option.
- **"Every feature, every plan."** A four-column feature list instead of a comparison table: Sending (transactional, campaigns, SMTP relay, custom domains with DKIM, tracking), Audience (unlimited contacts, dynamic segments, validation, unsubscribe handling, inbound), Automation (event-triggered workflows, delays and conditions, webhook steps, segment entry triggers), Building (visual and HTML editor, REST API, MCP server, open source).
- **"Run it on your own infrastructure"**: a self-host pitch (Docker Compose) with "View on GitHub".
- Final CTA: "Start for free" and "Self-host for free". There is no FAQ on the pricing page; the pricing FAQ lives on the homepage.

### Inferences

- The pricing models are opposites: **Plunk charges per email, Loops per subscribed contact**. Each site attacks the other's model ("never per contact" vs "no per-send charges"). Lakio (birr, SES) must pick a side and say why in one sentence.

- Both use "every feature on every plan" as a key message. Neither has feature-gated tiers.

### Gaps

- I did not record the exact slider steps or the Growth prices at each contact tier.

## Distinctive or unusual elements

### Takeaway

Plunk's personality comes from its **indie "made by humans"** identity, open source with a GitHub star count in the header, a markdown twin of every page, and very honest comparison pages.

### Cited Findings

- **Plunk**:
  - A top-level "By humans" nav item and a solo-founder page. — [Made by humans](https://www.useplunk.com/made-by-humans)
  - A GitHub "5k" stars badge in the header. — [Plunk home](https://www.useplunk.com/)
  - Every page has an `.md` "Markdown cut" for "electronic eyes". — [Plunk index.md](https://www.useplunk.com/index.md)
  - /alternatives/plunk recommends competitors when they fit better. — [vs hub](https://www.useplunk.com/vs)
  - "The dashboard Amazon SES is missing" page with bring-your-own-SES. Highly relevant to Lakio, which is also on SES. — [AWS SES](https://www.useplunk.com/aws-ses)
  - Visual style: white or very light background, black pill CTA, thin borders, mono-font labels, floating mini-UI cards. — [Plunk home](https://www.useplunk.com/) (screenshot)

### Inferences

- A pigeon mascot would be a clear differentiator: neither direct competitor has a character. A pigeon "carrying the message" also matches email delivery (carrier pigeon) in a way that "loops" or "plunk" cannot.

- Pages Lakio could adapt with a local angle:
  - "/aws-ses"-style: "SES, made easy for Ethiopian developers".
  - "/eu"-style data-residency page: where data lives, and birr billing.
  - "send-email/{framework}" pages, starting with Django and Node.
  - Free DNS checkers.
  - Honest vs/alternatives pages.
  - A "powered-by" page for free-plan footers.
  - An llms.txt or markdown twin for AI agents.

### Gaps

- I did not verify whether either site animates on scroll (no video capture was made).
