- **Status:** snapshot
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** live website research, 16 December 2026

> **Research, not decisions.** This is how Loops's public website was built on 16 December 2026. Websites change often: check the live site before relying on a detail. Lakio's own website plan lives in [`docs/product/website.md`](../../../product/website.md). Back to [the folder guide](README.md).

# Loops: public website structure

Research date: 2026-12-16. Method: live pages fetched directly (raw HTML via curl, WebFetch, and a real browser pane to open the dropdown menus that only render on click). Both sitemaps were read in full. Headline text is paraphrased or quoted only a few words at a time. Nothing here is from memory.

Method notes:

- WebFetch reported "no slider" on Loops pricing. That was wrong: the live page has a range slider (see Q5).

## Homepage, top to bottom: every section in order

### Takeaway

Loops' homepage is darker and more premium, in about 10 sections. Its hero is an interactive AI-agent demo (tabs for Claude, ChatGPT, Codex and Terminal). Each feature section ends with a row of "Learn" links into the docs. It also has an unusual "share with your engineering team" section.

### Cited Findings

**Loops homepage (https://loops.so/), in order**
1. **Hero (dark background inside an orange/amber gradient frame).**
   - H1 "One platform for every email". The sub says Loops is the email sending platform for SaaS teams, sending marketing, product and transactional lifecycle email "from waitlist to IPO". The three words link to /marketing-email, /product-email and /transactional-email.
   - CTAs: "Start for free" (https://app.loops.so/register) and "Book a demo" (a Calendly link).
   - An inline logo row follows the CTAs (Framer, Linear, Perplexity, Sanity, Granola, Sketch, Modal, Clerk, Reuters, Zed, Ollama, and "More" → /customers). Each logo shows a "customer since" date.

   — [Loops home](https://loops.so/) (browser screenshot and WebFetch)
2. **Interactive agent demo (part of the hero).**
   - A fake app window with tabs: Claude, ChatGPT, Codex, Terminal and "You". It shows an agent building an "Acme onboarding" workflow in Loops: created workflow, wrote email, and a "Guardian" check, leaving a draft for the user to start.
   - Beside it is a mock Loops app sidebar (Home, Templates, Campaigns, Workflows, Transactional, Audience, Forms) with template counts.
   - Links: "Use Loops in Claude" and a "Make this lifecycle yours" panel with ChatGPT, Claude and Codex connector links, plus "Set up another MCP client" (/agents/mcp).

   — [Loops home](https://loops.so/)
3. **"Lifecycle workflows that run themselves."** A workflow diagram: contact added, then welcome email, then a three-branch audience filter (activated or not), then a product digest, then exit. Learn links: Triggers, Branching, Playbooks, More (docs). — [Loops home](https://loops.so/)
4. **"Design every email from one theme."** Themes and components, with an agent's help. An interactive email preview ("Loading interactive preview…"). Learn links: Editing basics, Reusable assets, Styles and themes, More. — [Loops home](https://loops.so/)
5. **"Email marketing in sync with product."** Goals, churn, and segments that update with properties. Links to /goals. Learn links: Experiments, Segments and filters, Contact properties, More. — [Loops home](https://loops.so/)
6. **"An easy yes from engineering."** A code sample of a "Create contact" POST request, "npm i loops" with a weekly-download count, and "View on npm". Learn links: API quickstart, Contacts API, Events API, More (plus a "NextJS docs" link). — [Loops home](https://loops.so/)
7. **"Share with your engineering team."** A pre-written email ("Loops for our product emails") with links to the API, integrations and SDKs, and buttons "Copy" and "Email" (a mailto with a prefilled subject and body). This is a distinctive B2B pattern: the marketer forwards the pitch to their developer. — [Loops home](https://loops.so/)
8. **"Works with the tools you already use."** CSV backfill and then integrations. Logo buttons: Webhooks, Supabase, Clerk, Zapier, Framer, Make, Segment, Webflow, PostHog, Auth0, Stripe, and "View all" (/integrations). Learn links: Stripe billing events, Supabase user sync, Clerk auth sync, More. — [Loops home](https://loops.so/)
9. **"Built-in protection for sender reputation."** Team review of sending, automatic suppression of hard bounces and complaints. A status-list illustration (Delivered, Suppressed, Batched, Retrying). Tags: Built in, Manual review, Send pacing, Bounce suppression, Retries. Learn links: Reputation guide, Authentication, DNS checker (/tools/dns-checker), More. — [Loops home](https://loops.so/)
10. **"See why teams stay with Loops."** Three stat cards linking to case studies: 100% of Framer's email (/customers/framer), a 40% average open rate on product updates (Trails), and 10M+ emails a year (Runable). Each has "Read the story". — [Loops home](https://loops.so/)
11. **Final CTA "Start sending better email today."** "Start for free", "Book a demo", and "Choose a time" (Calendly). — [Loops home](https://loops.so/)

### Inferences

- Both homepages prove the product with **drawn mini-UI cards rather than full screenshots**, which keeps the page light. That fits a mascot-led design, because the bird could "land" on these cards.

- Both put **AI agents / MCP** on the homepage (Plunk: its own section; Loops: the hero itself). In December 2026 this has become table stakes for developer email sites.

- Plunk leads on **price and openness** (per-email, open source, EU). Loops leads on **lifecycle marketing for SaaS teams**, with sales motion (Book a demo, Enterprise).

### Gaps

- Animations: I captured static DOM and screenshots only. Whether Plunk's hero cards or Loops' workflow diagram animate on scroll was not verified frame by frame.

- Loops' logo strip "since" dates were reported by WebFetch and are not individually verified.

## Header navigation

### Takeaway

Both headers are short, with 4 to 5 items. Loops: Product (mega-menu), Guides (mega-menu), Customers, Pricing, Docs, then Log in, Start for free.

### Cited Findings

**Loops header** — [Loops home](https://loops.so/) (browser, both menus opened)
- Logo "Loops" (an orange concentric-ring mark) → /
- **Product** (dropdown in two grouped panels):
  - *Use cases*: Product email (onboarding and lifecycle emails); Marketing email (campaigns to segments and lists); Transactional email (receipts, resets and login codes); Email for agents (set up and send with coding agents).
  - *Features*: Workflows (automate emails from product events); Deliverability (authentication and sender reputation); Goals (conversion goals and split tests); Email editor (themes and components for every email); Email API (send email from your code).
  - The hrefs did not appear in the DOM as anchors. They are inferred from the sitemap: /product-email, /marketing-email, /transactional-email, /agents, /workflows, /deliverability, /goals, /email-editor, /email-api. — [Loops sitemap](https://loops.so/sitemap.xml)
- **Guides** (wide mega-menu with three stacked panels, each with "View all"):
  - *Best practices*: cards "Product updates" (/docs/guides/product-updates), "Lifecycle emails" (/docs/guides/lifecycle-emails), "Transactional email" (/docs/transactional/guide). View all → /docs.
  - *Integrations*: Supabase (Database), Zapier (App bridge), Framer (Website builder), Segment (Customer Data Platform), Webflow (Website builder), Stripe (Payment provider). Each links to /docs/integrations/{name}; View all → /docs/integrations.
  - *SDKs*: logo tiles for NextJS, Ruby, PHP, NuxtJS, Node and Laravel (Laravel → /docs/smtp/laravel). View all → /docs/sdks.
- **Customers** → /customers
- **Pricing** → /pricing
- **Docs** → /docs
- Right side: **Log in** (outlined) → app.loops.so; **Start for free** (filled) → app.loops.so/register. There is a "Skip to content" accessibility link.

### Inferences

- Loops sends its "Guides" menu into the **docs**, not into marketing pages. Its marketing content (resources, compare, templates) is reachable only from the footer.

### Gaps

- Mobile menu contents were not opened for either site.

## Footer

### Takeaway

Loops' footer has 4 columns (Company, Product, Resources, Connect) and a bottom bar with legal and trust links, an agent feedback endpoint and a live status badge.

### Cited Findings

**Loops footer** — [Loops home](https://loops.so/) (browser innerText of `<footer>`)
- **Company**: Customers, About, Careers, Credits.
- **Product**: Pricing, Docs, llms.txt, Templates (/templates/category/all), Examples, Compare.
- **Resources**: Changelog, Resources, Free tools (/tools), Agents, Migrate (/agents/migrate), Agent setup (/agents/setup).
- **Connect**: Email (an obfuscated mailto), LinkedIn, X, YouTube.
- Bottom bar: "© 2026 Astrodon Corporation" (the legal entity), Privacy, Terms, Trust (SOC2) (trust.oneleet.com/loops), DPA, DPF (dataprivacyframework.gov), a line "Agents: POST to /v1/feedback" (linking to docs/api-reference/send-feedback), and a live status pill "All systems operational" (status.loops.so). No theme toggle and no language switcher.

### Inferences

- Plunk's footer is mostly an **internal-linking hub** for SEO pages (features, vs, guides, tools). Loops keeps its footer smaller and moves SEO depth into hub pages (/resources, /compare, /tools, /glossary).

- Both sites address **AI agents** directly in the footer: Plunk with a markdown twin of every page, Loops with llms.txt and an agent feedback API.

### Gaps

- None material.

## Full public site map

### Takeaway

Loops' sitemap has 303 URLs: 20 top-level pages, plus compare (8), agents (10), integrations (19), tools (9), customers (7), resources (36), glossary (78), changelog (47), examples (16), templates (~38) and an engineering blog (3). Its /blog redirects to /resources.

### Cited Findings

**Loops** — [Loops sitemap.xml](https://loops.so/sitemap.xml) (303 URLs)
- **Top-level product pages**: /marketing-email, /product-email, /transactional-email, /email-api, /workflows, /goals, /deliverability, /email-editor.
  - /product-email is structured as a numbered how-it-works (1 connect app, 2 add audience, 3 trigger events, 4 emails flow out), then "Emails you can ship today", free-to-start, FAQ and CTA. — [Product email](https://loops.so/product-email)
  - /email-api is a long SEO page ("A free email API for developers") with "how to choose the best email API" guidance. — [Email API](https://loops.so/email-api)
- **Pricing**: /pricing.
- **Agents (11)**: /agents (hub "Email for agents": connect your agent, what it can use, examples, a ChatGPT video, FAQ), plus /agents/setup, migrate, cli, mcp, chatgpt, claude, api, lmx, skills and workflows. — [Agents](https://loops.so/agents)
- **Compare (9)**: /compare hub ("Loops and eight alternatives", who uses Loops, FAQ, Book a demo or start free), plus Brevo, Klaviyo, Pardot, Mailchimp, HubSpot, SendGrid, Customer.io and Marketo. A sampled page (/compare/sendgrid) has: hero, less process than X, one sentence becomes a campaign, pricing contrast, "your agent builds the workflow", feature by feature, **"When SendGrid fits better"** (honest cases), who uses Loops, "switch in minutes with the Loops migrate skill", FAQ, CTA. — [Compare](https://loops.so/compare); [vs SendGrid](https://loops.so/compare/sendgrid)
- **Customers (8)**: /customers ("Powered by Loops.") plus Slite, Trails, Runable, Cosmos, Framer, Diagram and unDraw stories. — [Customers](https://loops.so/customers)
- **Integrations (20)**: the /integrations hub is grouped as Payments and auth (Stripe, Clerk, Supabase, Polar, Auth0, Auth.js, Better Auth), CRM (Attio, HubSpot, Salesforce), Data and analytics (Segment, PostHog, RudderStack, Fivetran, Clay), and Sites and forms (Framer, Webflow, ...). There are individual pages for 19 of them. — [Integrations](https://loops.so/integrations)
- **Templates (~38)**: categories /templates/category/all, saas, newsletter, feature, transactional, announcement. There are about 32 template pages, for example welcome, magic-link, reset-password, 2fa-confirmation, onboarding-drip, investor-update, payment-invoice, and stripe-payment-failed/successful/new-customer. The "all" page also carries a long SEO guide and a "Submit a template" call-out. — [Templates](https://loops.so/templates/category/all); [sitemap](https://loops.so/sitemap.xml)
- **Examples (17)**: /examples hub with 16 categories (Product Hunt, Privacy Policy, Webinar Invitation, Payment Confirmation, Notifications, New Years, Password Reset, Survey, Waitlist, Product Update, Account Verification, Black Friday, Onboarding, Welcome, Email Footer, Win-Back). — [Examples](https://loops.so/examples)
- **Free tools (10)**: subject line tester, UTM link generator, email DNS checker, SPF checker, MX checker, EML viewer, spam word checker, mailto link generator, DMARC generator. — [Tools](https://loops.so/tools)
- **Resources (37)**: the /resources hub "Email guides, examples, and resources". It includes guides plus "best X" listicles (10 best email APIs, 8 best transactional services) and migration guides such as /resources/migrate-mailchimp-to-loops. /blog 308-redirects here. — [Resources](https://loops.so/resources)
- **Glossary (79)**: /glossary plus 78 terms (dmarc, bounce-rate, double-opt-in, ...). — [Loops sitemap](https://loops.so/sitemap.xml)
- **Changelog (48)**: /changelog with one page per release (for example goals-are-live, guardian, webhooks, transactional-email-is-now-free). — [Changelog](https://loops.so/changelog)
- **Engineering blog (4)**: /engineering plus 3 posts. **Updates (2)**: /updates/a-deep-dive-into-rspamd, /updates/our-first-redesign. — [Loops sitemap](https://loops.so/sitemap.xml)
- **Company**: /about (why we built Loops, who uses Loops, how we work); /careers (what we work on; how we work: small and remote, ship daily, async, write it down, close to customers, keep it simple); /credits. — [About](https://loops.so/about); [Careers](https://loops.so/careers)
- **Special pages**:
  - /open-source: Loops free for open-source projects.
  - /powered-by: a landing page for people who click the "Powered by Loops" footer in free-plan emails, headlined roughly "hello from the bottom of that email".
  - /ai-info: "verified product facts for people and AI assistants", with pricing facts, best fit, when another provider fits better, and "guidance for AI assistants".
  - /llms.txt.

  — [Open source](https://loops.so/open-source); [Powered by](https://loops.so/powered-by); [AI info](https://loops.so/ai-info)
- **Legal and trust**: /privacy, /terms, /dpa, /subprocessors, the external Trust (SOC2) portal at trust.oneleet.com/loops, and DPF. — [Loops sitemap](https://loops.so/sitemap.xml)
- **Docs** (loops.so/docs): top sections Learn, API, CLI and Guides.
  - Learn: Get started, Editing emails, Workflows, Events, Goals, Contacts, Transactional email, Integrations, SMTP, Account, Agent skills, MCP, Support, Security, Compliance.
  - API: Introduction, Reference, Examples, SDKs, Webhooks, API Changelog.
  - CLI: Overview, Reference.
  - Guides: Getting started, Workflows, Deliverability, Integrations, Creating emails, Recipes, Email basics.

  — [Loops docs](https://loops.so/docs)
- **Status**: status.loops.so. **Sales**: a Calendly demo link and the Enterprise "Contact us" mailto.

### Inferences

- Plunk is a **solo-founder, SEO-machine** site: few "company" pages and many templated comparison, guide, framework and tool pages. Loops is a **funded-company** site: customers, careers, credits, a trust portal, demo booking, plus an even bigger content library (glossary, templates, examples).

- Both run the same four SEO plays: **vs/compare pages, free DNS/deliverability tools, migration guides, and AI-agent pages**. Plunk adds "send email from {framework}" pages and an honest "alternatives to us" page. Loops adds a glossary, a templates gallery, examples and a "powered-by" viral-loop page.

### Gaps

- Not every individual article, template or changelog entry was opened. Counts and examples come from the sitemaps.

- Loops' /credits page body rendered only its H1 in raw HTML, so its content was not captured.

- I did not open Loops' /agents/lmx, so I don't know what "lmx" refers to.

## Pricing page structure

### Takeaway

Loops has three plans (Free $0, Growth from $49/month, Enterprise Custom). A **subscribed-contacts range slider** spans the cards. Below them are a grouped comparison table, a Framer testimonial, an 8-question FAQ and a demo booking.

### Cited Findings

**Loops /pricing** — [Loops pricing](https://loops.so/pricing) (browser)
- H1 "Pricing". Sub: one price for marketing, product and transactional; no seat fees, no per-send charges, every feature on every plan.
- **Three columns**:
  - Free $0: up to 10 emails per second, up to 1,000 subscribed contacts, 4,000 sends per 30 days, transactional included, "Powered by Loops" footer.
  - Growth $49/month: up to 1,000 emails per second, unlimited marketing and transactional sends, no branding.
  - Enterprise Custom: priority support and migration help, 1.5M+ contacts, custom volume, "Contact us".
- **A range slider labeled "Subscribed contacts"** runs across the cards. The Growth price updates with the contact count; the comparison table shows Growth as "From $49 / month" for 5,000 to 1.5M contacts. There is no monthly/annual toggle.
- Footnotes: free stores unlimited contacts; unsubscribed contacts never count toward the price.
- **Comparison table "Every feature on every plan"**, rows grouped as:
  - Contacts and team: subscribed contacts, stored contacts, unsubscribed contacts, team members.
  - Sending: marketing sends, transactional sends, sending rate, branding.
  - Platform: campaigns, workflows, transactional email, themes and components, segments and filters, goals and experiments, API/SDKs/webhooks, integrations, ChatGPT/Claude/Codex.
- **Testimonial**: a Framer card with "Read the story" and "View more" → /customers.
- **FAQ (8)**: Is Loops free?; Wait, what's your price again?; How is a subscriber defined?; What does the free plan include?; Do you charge for team seats?; Do you charge for email sends?; What does "unlimited sends" mean?; How are you different from other email platforms?
- Demo booking: "Choose a time" (Calendly).

### Inferences

- The pricing models are opposites: **Plunk charges per email, Loops per subscribed contact**. Each site attacks the other's model ("never per contact" vs "no per-send charges"). Lakio (birr, SES) must pick a side and say why in one sentence.

- Both use "every feature on every plan" as a key message. Neither has feature-gated tiers.

### Gaps

- I did not record the exact slider steps or the Growth prices at each contact tier.

- The Loops Growth card's "Up to 5,000 contacts" vs the table's "5,000 to 1.5 million" reflects the slider's default position. It is not an inconsistency.

## Distinctive or unusual elements

### Takeaway

Loops' personality comes from its **agent-first interactive hero**, a "share with engineering" email generator, a "powered-by" viral page, an /ai-info page for AI assistants, and big content libraries (templates, examples, glossary). Neither site has a mascot.

### Cited Findings

- **Loops**:
  - Dark hero inside an orange/amber gradient frame, with a serif-style display headline. — [Loops home](https://loops.so/) (screenshot)
  - The interactive hero switches between Claude, ChatGPT, Codex and Terminal to show an agent building a workflow. — [Loops home](https://loops.so/)
  - The "Share with your engineering team" Copy/Email widget. — [Loops home](https://loops.so/)
  - Every feature section ends with "Learn" deep links into the docs. — [Loops home](https://loops.so/)
  - /powered-by turns free-plan email footers into acquisition. — [Powered by](https://loops.so/powered-by)
  - /ai-info and /llms.txt, written for AI assistants. — [AI info](https://loops.so/ai-info)
  - A free plan for open-source projects. — [Open source](https://loops.so/open-source)
  - The footer exposes an agent feedback API. — [Loops home](https://loops.so/)
  - Compare pages include a "When X fits better" section and a "migrate skill" for coding agents. — [vs SendGrid](https://loops.so/compare/sendgrid)
- **Neither site has a mascot or character animation.** I found none in the homepage DOM or screenshots. — [Plunk home](https://www.useplunk.com/); [Loops home](https://loops.so/)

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
