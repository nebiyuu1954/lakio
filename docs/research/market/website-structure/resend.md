- **Status:** snapshot
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** live website research, 16 December 2026

> **Research, not decisions.** This is how Resend's public website was built on 16 December 2026. Websites change often: check the live site before relying on a detail. Lakio's own website plan lives in [`docs/product/website.md`](../../../product/website.md). Back to [the folder guide](README.md).

# Resend: public website structure

Method: raw HTML fetched with curl for every page listed below, plus the live site opened in a real browser to open the header dropdowns and read client-rendered pricing cards. Resend's sitemap index (`resend.com/sitemap.xml`) was read in full (12 child sitemaps).

## Homepage, top to bottom

### Takeaway

Resend's homepage is a long, dark, product-tour page: a 3D hero, a logo wall, a tabbed code sample, about ten feature showcases (developer tools, then marketing tools, then deliverability), one big quote, a testimonial carousel, and a final CTA.

### Cited Findings

**Resend (resend.com; `/home` serves the same page)**
1. **Hero.** H1 "Email for developers". Subline says it is the way to reach humans instead of spam folders, for transactional and marketing email at scale. Buttons: "Get started" (`/signup`) and "Setup prompt" (a button, not a link; inferred to copy an AI-agent setup prompt). Visual: a large dark 3D Rubik-style cube (a Spline 3D file, `/static/cube.splinecode`) on a "floor" and "light ray" background images. — [resend.com](https://resend.com); browser screenshot of the same page
2. **Logo wall.** Line saying companies of all sizes trust Resend, then 12 logos: Warner Bros, Max, Raycast, Mistral AI, Replit, Anghami, Gumroad, Decathlon, Supabase, Leap, Payload, Paper. The strip links to `/enterprise`. — [resend.com](https://resend.com)
3. **"Integrate".** Text: simple interface, SDKs for your favorite languages. Two rows of tabs: languages (Node.js, Serverless, Ruby, Python, PHP, CLI, Go, Rust, Java, Elixir, .NET, REST, SMTP) and, under Node.js, frameworks (Node.js, Next.js, Remix, Nuxt, Express, Hono, Redwood, Bun, Astro). A line-numbered code editor shows a send call, with "View on GitHub" and "Download ZIP" links to an example repo. — [resend.com](https://resend.com)
4. **"First-class developer experience".** Team-of-engineers message. An interactive "Send" button prints a stream of fake `HTTP 200` JSON responses. — [resend.com](https://resend.com)
5. **"Test mode".** Simulate events without emailing real people. "Learn more" goes to the docs on test emails. Has an animated event feed. — [resend.com](https://resend.com)
6. **"Modular webhooks".** Real-time events (delivered, opened, bounced, clicked). "Learn more" goes to the docs on webhooks. — [resend.com](https://resend.com)
7. **"Full email control through MCP".** Connect any MCP client to Resend. CTA "Connect your agent" (`/mcp`). Shows the MCP URL, a fake Claude Code terminal, and a fake emails table (To / Status / Subject / Sent). A "Works with any agent you use" row links to `/claude-code`, `/cursor`, `/codex`, `/grokbot`, `/gemini`. — [resend.com](https://resend.com)
8. **"Write using a delightful editor".** A mock of the visual newsletter editor (From / To / Subject, Styles, Test, Send). — [resend.com](https://resend.com)
9. **"Go beyond editing".** Intro to contacts and analytics, with an Audiences screenshot. Two sub-blocks: "Contact management" (`/features/audiences`) and "Broadcast analytics" (`/features/broadcasts`). — [resend.com](https://resend.com)
10. **"Develop emails using React".** Promotes their open-source react-email. CTAs: "Get started" (`/signup`) and "Check the docs" (react.email/docs). File tabs (user-welcome.tsx, reset-password.tsx, user-invite.tsx, weekly-digest.tsx) show code next to a live preview of the email. — [resend.com](https://resend.com)
11. **"Reach humans, not spam folders" (deliverability grid).** Nine H3 tiles: Proactive blocklist tracking, Faster time to inbox (regions), Build confidence with BIMI, Managed dedicated IPs, Dynamic suppression list, IP and domain monitoring, Verify DNS records (DKIM/SPF), Battle-tested infrastructure, Prevent spoofing with DMARC. Jargon words (DNSBL, Spamhaus, BIMI, VMC, CAN-SPAM, DKIM, SPF, DMARC) are buttons, inferred to show tooltip definitions. — [resend.com](https://resend.com)
12. **Single big quote.** Guillermo Rauch, CEO at Vercel, with the Vercel logo. Link "Send with Next.js" goes to the docs. — [resend.com](https://resend.com)
13. **"Everything in your control".** Dashboard showcase with three tabs (Intuitive analytics, Full visibility, Domain authentication) over a dashboard screenshot. — [resend.com](https://resend.com)
14. **"Beyond expectations" (testimonials).** Ten quote cards: Infisical, Mintlify, a third company, Gumroad (Sahil Lavingia), Raycast, Replit, Tailwind, Braintrust, Turso, Inngest. The list repeats three times in the HTML, so it is an infinite scrolling marquee (inferred). — [resend.com](https://resend.com)
15. **Final CTA.** H2 "Email reimagined. Available today." plus "Get started" (`/signup`). — [resend.com](https://resend.com)
16. **Footer** (see section 3).

Look and feel: all dark, with a serif display font for headings (font files named Domaine) plus ABC Favorit, Inter, and Commit Mono for code. — font preloads in [resend.com](https://resend.com) HTML

### Inferences

- Resend orders its homepage: developer tools first, then the AI/agent story, then marketing tools, then deliverability trust, then social proof. AI/MCP now sits in the middle of the homepage.

- Resend teaches with interactive mini demos (a send button that prints API responses, live event feeds, code paired with a preview, jargon tooltips). These are good reference points for "cool but professional".

### Gaps

- I could not confirm what the Resend "Setup prompt" button does (it is a button with no link). Inferred: it copies a prompt for AI agents.

- I did not record which scroll animations each Resend section uses. Only static HTML and a single screenshot were captured.

## Header navigation

### Takeaway

Resend uses six click-to-open dropdowns (Features, Company, Enterprise, Help, Docs, AI), a plain Pricing link, and Log in plus Get started.

### Cited Findings

**Resend header** (read from the live DOM after opening each dropdown) — [resend.com](https://resend.com)
- Logo goes to `/home`. Mobile: an "Open main menu" button.
- **Features** (mega-menu with two columns of links plus three preview cards):
  - Links: Email API `/features/email-api`, SMTP `/features/smtp-service`, Inbound `/features/inbound`, Audiences `/features/audiences`, Broadcasts `/features/broadcasts`, Automations `/features/automations`, Templates `/features/templates`, CLI `/features/cli`, Webhooks `/features/webhooks`, Dedicated IPs `/features/dedicated-ips`.
  - Visual cards on the right: Inbox `/products/inboxes`, Transactional emails `/products/transactional-emails`, Marketing emails `/products/marketing-emails`.
- **Company**: About `/about`, Blog `/blog`, Careers `/careers`, Customers `/customers`, Humans `/humans`, Handbook `/handbook` (subtitle "How we work"), Philosophy `/philosophy` (subtitle "What we value").
- **Enterprise**: Talk to sales `/enterprise`, Customers `/customers`, Security `/security`, SOC 2 `/security/soc-2`, GDPR `/security/gdpr`, and a featured card "Your next billion emails" linking to `/enterprise`.
- **Help**: Support `/support`, Status `/status` (redirects to resend-status.com), Migrate `/migrate`, Knowledge base `/docs/knowledge-base/introduction`.
- **Docs**: Getting started `/docs/introduction`, API reference `/docs/api-reference`, Integrations `/docs/integrations`, Changelog `/changelog`, SDKs `/docs/sdks`, plus a grid of 16 framework icon links (`/nodejs`, `/nextjs`, `/nuxt`, `/remix`, `/python`, `/ruby`, `/php`, `/laravel`, `/supabase`, `/convex`, `/go`, `/java`, `/elixir`, `/rust`, `/aws-lambda`, `/fastapi`).
- **AI**: Cursor, Claude, Claude Code, Codex, GitHub Copilot, Gemini, v0, Bolt, Lovable, Replit (each its own landing page, e.g. `/cursor`), then Agents `/agents`, MCP `/mcp`, Skills `/agent-skills`.
- Right side: Pricing `/pricing`, Log in `/login`, Get started `/signup`. There is no GitHub-stars button and no theme toggle.
- The docs site has its own header: Documentation, Guides (knowledge base), API Reference, Search, an AI assistant panel toggle, Sign In, Get Started. — [resend.com/docs/introduction](https://resend.com/docs/introduction)

### Inferences

- Resend groups its navigation by who is reading: builders (Features, Docs, AI), buyers (Enterprise), and the curious (Company, Help). The "AI" menu is a whole section for vibe-coders and agent tools.

### Gaps

- I did not record whether Resend's dropdowns open on hover as well as click. Clicking worked.

## Footer

### Takeaway

Resend has a big five-column footer with an address, socials, and a live status badge.

### Cited Findings

**Resend footer** — [resend.com](https://resend.com)
- Left block: logo; postal address (2261 Market Street #5039, San Francisco, CA 94114); social icons for X, GitHub, LinkedIn, YouTube; a live status indicator linking to `/status` ("Status unknown" in the static HTML, filled in by script).
- **Features**: Automations, Audiences, Broadcasts, Inbound, Inboxes (`/products/inboxes`), Templates, Webhooks, Dedicated IPs.
- **Resources**: Changelog, Pricing, Enterprise, Security, SOC 2, GDPR, Brand.
- **Company**: About, Blog, Careers, Clubs, Customers, Humans, Philosophy.
- **Help**: Support, Status, Migrate, Knowledge base, Legal policies (`/legal`).
- **Community**: Events, Insiders, Open source, Wallpapers.
- No copyright line, language switcher, or theme toggle was found in the HTML. No cookie banner appeared in the browser session. Privacy and terms links are not in the footer; they are reached through "Legal policies".
- The HTML head also links `/llms.txt`, `/llms-full.txt`, `/sitemap.xml`, and a blog RSS feed (`/blog/rss.xml`). — [resend.com](https://resend.com) HTML head

### Inferences

- Resend's footer columns are richer than its header. Lakio could copy the pattern of a "Community" column and a live status dot.

### Gaps

- None material.

## Full public site map

### Takeaway

Resend runs a large content site: about 1,100 URLs across blog, changelog, docs, customers, handbook, humans, guides, migrate, legal, security, clubs, and about 136 "other" landing pages (features, products, framework and AI-tool pages, investor and partner pages, events, launch weeks).

### Cited Findings

**Resend: sitemap index and page counts** — [resend.com/sitemap.xml](https://resend.com/sitemap.xml)
- blog 192, changelog 119, clubs 6, customers 48, docs 431, guides 13, handbook 65, humans 63, legal 7, migrate 5, other 136, security 3.

**Resend, by group**
- **Feature pages (`/features/*`)**: email-api, smtp-service, inbound, audiences, broadcasts, automations, templates, cli, webhooks, dedicated-ips, forge. — [other sitemap](https://resend.com/other/sitemap.xml)
  - Template, using email-api as the example: hero with Get started and API docs; "Send emails with your favorite stack" framework grid (23 icons); "Complete visibility of your API calls" (Log details, Email events, Webhook endpoints); use-case code tabs (Schedule, Batch, Attachment, Idempotency keys); trust block (Status, Security, Enterprise); FAQ of 8 questions; "Start sending in minutes" CTA. — [resend.com/features/email-api](https://resend.com/features/email-api)
- **Product pages (`/products/*`)**: transactional-emails, marketing-emails, inboxes. The transactional page has a hero, a framework grid, "Connect easily with any service" (12 SMTP integration docs: Laravel, WordPress, Customer.io, Supabase, Metabase, Auth0, NextAuth, Liferay, Nodemailer, Rails, Retool, Django), visibility, use cases, API examples, "Respected by taste-makers", and a "Start now $0/mo" block linking to `/pricing?product=transactional`. — [resend.com/products/transactional-emails](https://resend.com/products/transactional-emails)
- **Framework and language landing pages (top-level SEO pages)**: /nodejs, /nextjs, /nuxt, /remix, /python, /ruby, /rails, /php, /laravel, /laravel-cloud, /symfony, /go, /java, /elixir, /rust, /dotnet, /django, /fastapi, /express, /hono, /astro, /sveltekit, /tanstack-start, /deno, /aws-lambda, /cloudflare, /vercel, /fly-io, /railway, /supabase, /convex, /neon, /appwrite, /auth0, /better-auth, /workos, /n8n, /stripe-projects. Example `/nextjs`: hero, "Built for React applications", "Send in under 10 minutes", App Router, Server Actions, Pages Router sections, starter repo, CTA. — [other sitemap](https://resend.com/other/sitemap.xml); [resend.com/nextjs](https://resend.com/nextjs)
- **AI and agent pages**: /agents, /mcp, /agent-skills, /cursor, /claude, /claude-code, /codex, /github-copilot, /gemini, /antigravity, /devin, /opencode, /zed, /warp, /v0, /bolt, /lovable, /replit, /base44, /anything, /grokbot, /hermes, /openclaw. `/agents` groups them into Coding agents, App builders, and Personal agents, then MCP, "Built for how agents work", and an FAQ. — [resend.com/agents](https://resend.com/agents)
- **Pricing**: `/pricing` (also `?product=transactional` and `?product=marketing`), `/pricing.md` (a machine-readable copy "for AI agents"). — [resend.com/pricing](https://resend.com/pricing)
- **Enterprise**: `/enterprise`. H1 "Your next billion emails"; case-study links (Gumroad migrating 100M emails, Raycast, Forge); "Built for email that can't wait"; security and compliance; "Your clean break from legacy"; "Teams that made the switch" (MrBeast, Replit, Anghami); "Integrate in record time" (Migrate, Docs); "Your one email platform" grid of nine (Email API, Automations, Marketing, Inboxes, MCP, Inbound, Expert support, Centralized billing, Data encryption); a 10-question FAQ (pricing, contracts, SLA, response time, migration, dedicated IPs, data location, DPA/SOC 2, certifications, subprocessors); CTA. Also `/request-dedicated-ip`. — [resend.com/enterprise](https://resend.com/enterprise)
- **Docs (`/docs/*`, 431 pages)**: api-reference (150), dashboard (70), knowledge-base (48), webhooks (44), guides (33), plus 54 `send-with-*` integration pages (frameworks and SMTP tools). Docs header tabs: Documentation, Guides, API Reference. Sidebar groups: Get Started, Domains, Sending, Receiving, Inboxes, Broadcasts, Contacts, Automations, Templates, Logs, Webhooks, Resend Forge, SDKs, CLI, MCP Server, Integrations, Examples. Machine-readable copies: `/docs/llms.txt`, `/llms.txt`, `/llms-full.txt`. — [docs sitemap](https://resend.com/docs/sitemap.xml); [resend.com/docs/introduction](https://resend.com/docs/introduction); [resend.com/llms.txt](https://resend.com/llms.txt)
- **Guides (`/guides/*`, 13 pages)**: question-titled SEO articles, for example why emails go to spam; avoiding the Gmail, Outlook, Yahoo, and iCloud spam folders; new domain warm-up; Black Friday prep; sending a newsletter from your own domain; planning onboarding emails. — [resend.com/guides](https://resend.com/guides)
- **Blog (`/blog/*`, 192 posts)**: category filters All, Company, Guides, Engineering, Product, Community, Team; a "Featured posts" block; author avatars link to `/humans/*`; RSS feed. — [resend.com/blog](https://resend.com/blog)
- **Changelog (`/changelog/*`, 119 entries)**: one page per feature, with the shipping engineers credited (links to `/humans/*`). — [resend.com/changelog](https://resend.com/changelog)
- **Customers (`/customers/*`, 48)**: an index ("Meet our customers") with featured story cards (Gumroad, Raycast, Replit, Anghami, Tailwind, PokeDoku, Better Auth, Paper, Liveblocks), then a long wall of customer links. Stories are titled "How X migrated to Resend". — [resend.com/customers](https://resend.com/customers); [resend.com/customers/raycast](https://resend.com/customers/raycast)
- **Migration / "compare" pages**: `/migrate` index plus `/migrate/sendgrid`, `/mailgun`, `/postmark`, `/customer-io`, `/mailchimp`. Each is a long guide: a code converter, introduction, history of the competitor, adoption (npm stats), concept mapping, a side-by-side SDK table, send via API, send via SMTP, webhooks. Resend has no "vs" or "alternatives" pages; migration guides do that job. — [resend.com/migrate](https://resend.com/migrate); [resend.com/migrate/sendgrid](https://resend.com/migrate/sendgrid)
- **Company**: /about (story, founders, values, team, investors, hiring, blog posts); /philosophy; /careers (about, values, how we work, benefits, open positions by department, `/careers/<uuid>` job pages); /humans (index plus 63 profile pages); /handbook (65 pages in Company, Design, Engineering, Marketing, People, Sales, Success sections, e.g. "how we think about our website"). — [about](https://resend.com/about); [careers](https://resend.com/careers); [humans](https://resend.com/humans); [handbook sitemap](https://resend.com/handbook/sitemap.xml)
- **Culture and community**: /clubs (Coffee, Running, Cooking, Keebs, Books, Gaming, each with a member count); /events (upcoming and past, Luma calendar); /forward (their own conference: agenda, gallery, FAQ, avatar generator); /launch-weeks/2 to /6 (with teaser and confirm pages); /insiders (ambassador program: early access, swag, credits, private group, apply form); /offsites; /wallpapers (8 downloadable wallpaper sets, a Raycast extension link); /open-source (React Email, 9 SDKs, open-source tools and agent skills, projects they sponsor). — [clubs](https://resend.com/clubs); [events](https://resend.com/events); [forward](https://resend.com/forward); [insiders](https://resend.com/insiders); [wallpapers](https://resend.com/wallpapers); [open-source](https://resend.com/open-source)
- **Brand / press**: /brand (naming rules, logo downloads in SVG and PNG, screenshots, a zip of brand assets). — [resend.com/brand](https://resend.com/brand)
- **Security and trust**: /security (GDPR, data protection, SOC 2, controls, secret scanning, responsible disclosure, a 12-question FAQ), /security/soc-2, /security/gdpr, /security/responsible-disclosure. — [resend.com/security](https://resend.com/security)
- **Legal**: /legal index plus acceptable-use, cookie-policy, dpa, enterprise-terms, privacy-policy, subprocessors, terms-of-service. — [resend.com/legal](https://resend.com/legal)
- **Support**: /support (H1 "Email experts ready to help": meet the support team with photos, how we think about support, channels, FAQ). `/help` redirects there. — [resend.com/support](https://resend.com/support)
- **Status**: `/status` redirects to resend-status.com (an external host). — curl redirect check on resend.com/status
- **Programs and partner pages**: /nonprofits (50% off, apply form at /nonprofits/apply, featured organizations, FAQ); startup or investor perk pages (/yc, /a16z, /accel, /sequoia, /alleycorp, /alliance, /basecase, /founders-inc, /south-park-commons, /startx, /svangel, /tinyseed, /lennys-product-pass, /vercel-oss-starter-pack); seasonal /bfcm and /bfcm/score. — [nonprofits](https://resend.com/nonprofits); [other sitemap](https://resend.com/other/sitemap.xml)
- **Not found**: `/shop` returns 404. `/stats` redirects to login. — curl checks

### Inferences

- For Lakio, Resend shows the "full" version (about 20 page types) and useSend shows the "minimum viable" version (one page, two legal pages, docs, status). A sensible v1 sits between them.

- Resend's big growth levers are SEO pages: framework pages, AI-tool pages, migration guides, and question-style guides. Lakio has local equivalents, for example "Send email with Chapa / Telebirr" or "Migrate from SendGrid", and local framework guides.

### Gaps

- `/launch-weeks/6` and `/products/marketing-emails`, `/products/inboxes`, and `/features/forge` were not opened one by one; their layouts are not recorded. Launch-week content is rendered by script and returned no headings to curl.

## Pricing page structure

### Takeaway

Resend: a full pricing page with a Transactional / Marketing toggle, a volume selector, four plan cards, pay-as-you-go blocks, add-ons, a six-group comparison table, a logo strip, a 13-question FAQ, testimonials, and a CTA.

### Cited Findings

**Resend `/pricing`** — [resend.com/pricing](https://resend.com/pricing) (live browser text); [resend.com/pricing.md](https://resend.com/pricing.md)
- Header: H1 "Pricing", line "Start for free and scale as you grow.", and a small link "Are you an AI agent? See pricing" to `/pricing.md`.
- **Toggle** between "Transactional emails" and "Marketing emails".
- **Volume selector** for transactional: 3,000 / 50k / 100k / 200k / 500k / 1M / 1.5M / 2.5M / 3M+ emails a month. Card prices update with it.
- **Four cards (transactional)**: Free $0 (3,000 emails/mo, 100 a day, 3 domains, 3 inboxes, ticket support, 10k automation runs, 30-day retention); Pro $20 (50k emails, $0.90 per extra 1k, 10 domains, no daily limit, 5 webhooks, 100 AI credits); Scale $90 (100k emails, 1,000 domains, Slack channel, 10 webhooks, 500 AI credits, SSO and dedicated IP as add-ons); Enterprise Custom ("Performance at any scale", 99.99% SLA, migration support, CSM, SSO, custom limits) with "Contact us". Each card has a "Recommended" badge slot and lists missing features crossed out (for example "Single Sign-On").
- **Marketing plans (by contacts)**: Free (1,000 contacts), Pro marketing from $40 (5k) up to $650 (150k), Enterprise. Sending to contacts is unlimited.
- **Pay-as-you-go blocks**: Emails (overage per 1,000), Automations ($0.0015 a run), Inboxes ($1 each). Each has an "Enable pay-as-you-go" button.
- **Add-ons**: Domains $20/mo (+100), Dedicated IPs $30/mo, Single Sign-On $150/mo.
- **Comparison table, six groups and their rows**:
  - Sending & receiving: Daily limit, Inbound, REST API, SMTP relay, SDKs, Schedule, Batch, Open tracking, Link tracking, React Email.
  - Inboxes: Inboxes, Additional inboxes, Inbox emails, Threads, Agent access.
  - Deliverability & reliability: Custom domains, Additional domains, Dedicated IPs, IP warming, Shared IPs, Suppression list, Bounce details, Multi-region, Data retention, Deliverability insights, DKIM/SPF/DMARC, Webhook endpoints, Webhook events.
  - Security & privacy: Social login, SSO, GDPR, SOC 2 Type II, Pen testing, DDoS protection, Backups, MFA, API key permissions, Signed webhooks.
  - Customer support: Ticket, Slack, Urgent SLA, Deliverability expertise, In-app docs, AI assistant.
  - AI credits per month.
  Each row label is a button, inferred to show a tooltip with the description that `pricing.md` lists.
- **"Trusted by" logos**: Warner Bros, Gumroad, Tailwind, Beast Industries, Replit, Max, eBay, OSN+, Valentino, TOTVS.
- **FAQ, 13 questions**: annual discounts (none, monthly only); nonprofit or education pricing (50% off for nonprofits); payment methods (cards); free trial (no, but a free-forever plan); custom plan contact; going over the quota; transactional vs marketing; what "unlimited broadcast" means; whether broadcasts count against transactional; how inbound is counted; inbox pricing; whether upgrading raises the API rate limit (it does not); sending a newsletter through the /emails API; open and click tracking on Free; whether there is a plan between Free and Pro.
- Then the testimonial marquee and a CTA "Start sending in minutes" with "Sign up for free".

### Inferences

- A useSend-style slider calculator could be adapted to birr ("estimate your monthly bill in ETB"). Resend's "plan between Free and Pro?" and "does upgrading raise rate limits?" FAQs show which questions customers actually ask.

- Resend's `/pricing.md` "for AI agents" is a cheap, distinctive idea Lakio could copy.

### Gaps

- I could not see from text which Resend card is visually highlighted as "Recommended" (the label exists in every card's DOM; inferred to be shown only on Pro).

## Distinctive or unusual elements

### Takeaway

Resend's personality comes from culture pages (Humans, Clubs, Handbook, Wallpapers, Philosophy, an annual conference) and from AI-agent readiness (llms.txt, pricing.md, an MCP page, AI-tool landing pages).

### Cited Findings

- **Resend**:
  - The 3D Spline cube in the hero. — [resend.com](https://resend.com) (`/static/cube.splinecode`)
  - Interactive mini demos: the send button that prints responses, a fake agent terminal, code next to a live email preview.
  - Testimonial marquee.
  - Jargon terms that show tooltips (inferred).
  - A staff directory with 63 personal pages, linked from blog and changelog bylines. — [humans](https://resend.com/humans)
  - A public company handbook of 65 pages. — [handbook sitemap](https://resend.com/handbook/sitemap.xml)
  - Employee clubs with member counts. — [clubs](https://resend.com/clubs)
  - Downloadable wallpapers. — [wallpapers](https://resend.com/wallpapers)
  - An insiders / ambassador program. — [insiders](https://resend.com/insiders)
  - Launch weeks and their own conference, "Forward". — [forward](https://resend.com/forward)
  - Files for AI agents: `/llms.txt`, `/llms-full.txt`, `/pricing.md`, a `.well-known` MCP and skills discovery file, an "Are you an AI agent?" link on the pricing page. — [llms.txt](https://resend.com/llms.txt)
  - A support page with photos of the support team. — [support](https://resend.com/support)
  - Nonprofit discount program. — [nonprofits](https://resend.com/nonprofits)
  - No mascot was found on either site.

### Inferences

- A mascot (Lakio's pigeon idea) would be unique among these two competitors. Neither uses one.

### Gaps

- I did not test cookie or consent behaviour in an EU locale. No banner appeared from this location on either site.
