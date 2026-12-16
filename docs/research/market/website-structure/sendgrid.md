- **Status:** snapshot
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** live website research, 16 December 2026

> **Research, not decisions.** This is how SendGrid's public website was built on 16 December 2026. Websites change often: check the live site before relying on a detail. Lakio's own website plan lives in [`docs/product/website.md`](../../../product/website.md). Back to [the folder guide](README.md).

# SendGrid: public website structure

Sitemaps: `twilio.com/sitemap.xml` (index of 7 locale sitemaps; English one has ~9,784 URLs) and `brevo.com/sitemap.xml` (index of 6 language sitemaps; English one has ~1,940 URLs). Text is paraphrased; short quotes only.

## Homepage, top to bottom

### Takeaway

SendGrid no longer has its own website: sendgrid.com (and sendgrid.com/pricing) 301-redirect to a thin "SendGrid moved to Twilio.com" hub page, and the real email marketing lives as two Twilio product pages (Email API and Marketing Campaigns).

### Cited Findings

**SendGrid: where the site lives**
- `https://sendgrid.com/en-us` and `https://sendgrid.com/en-us/pricing` both 301-redirect to `https://www.twilio.com/en-us/sendgrid`; `sendgrid.com/pricing` chains through `/en-us/pricing` to the same hub — [twilio.com/en-us/sendgrid](https://www.twilio.com/en-us/sendgrid)
- Other SendGrid hosts: `sendgrid.com/en-us/blog` -> Twilio blog; `docs.sendgrid.com` -> `twilio.com/docs/sendgrid`; `status.sendgrid.com` -> `status.twilio.com`; `support.sendgrid.com` -> `support.sendgrid.com/hc/en-us` (still a separate help center); signup stays at `signup.sendgrid.com`; login at `login.sendgrid.com` — [Twilio SendGrid hub](https://www.twilio.com/en-us/sendgrid), [Twilio docs](https://www.twilio.com/docs/sendgrid)
- Old SendGrid solution URLs redirect into Twilio product URLs (e.g. `sendgrid.com/en-us/solutions/email-api/email-address-validation-api` -> `twilio.com/en-us/products/email-api/email-address-validation-api`) — [Email validation page](https://www.twilio.com/en-us/products/email-api/email-address-validation-api)

**SendGrid hub page (`twilio.com/en-us/sendgrid`), sections in order**
1. Secondary bar (inside the page): Support dropdown (Help Center -> support.sendgrid.com, Support Plans, Partner Solutions), Login, "Contact sales", "Start for free" (-> signup.sendgrid.com) — [hub](https://www.twilio.com/en-us/sendgrid)
2. Hero: H1 is a playful announcement ("SendGrid ❤️ Twilio" — they "moved in together" on Twilio.com) explaining the website merger. CTAs: "Start for free" (signup.sendgrid.com) and "View pricing" (/en-us/products/email-api/pricing). Illustration: person at a computer with message/person/speech icons — [hub](https://www.twilio.com/en-us/sendgrid)
3. Product split section: H2 about email at scale and proven deliverability; body cites "more than 200 billion emails every month" and points to the wider Twilio platform. Two cards with photos: (a) "Twilio SendGrid Email API and SMTP service" -> "Explore SendGrid Email API" + "View pricing"; (b) "Email campaigns for marketers" -> "Explore Marketing Campaigns" + "View pricing". Then links "View all Twilio products" and "Explore Twilio Platform" — [hub](https://www.twilio.com/en-us/sendgrid)
4. Resources grid ("Resources to learn, build, or troubleshoot"), six cards: Documentation (twilio.com/docs/sendgrid), Help Center (support.sendgrid.com, mentions an AI assistant chat), Partners (/partners), Blog (Twilio blog filtered to email + marketing-campaigns), Resource Center (guides filtered to email products), Status (status.twilio.com) — [hub](https://www.twilio.com/en-us/sendgrid)
5. Global Twilio footer (see Q3). No testimonials, logos or stats on this hub page itself.

**SendGrid Email API page (`/en-us/products/email-api`) — the de facto developer homepage**
- Sub-navigation bar: "SendGrid Email API" with Overview, Features (SMTP Service, Email Validation, Dynamic Templates), Builder Resources, Pricing — [Email API](https://www.twilio.com/en-us/products/email-api)
- Sections in order: (1) dark hero, H1 about moving "blazing fast" with the Email API, "205+ billion emails monthly", CTAs Start for free / View pricing, photo; (2) "How the SendGrid Email API works" with a delivery-process diagram, CTAs Start for free / Explore docs (API reference); (3) tabbed use cases: Alerts and notifications (Shopify story: 99.5% average delivery rate, 91.3% inbox placement, 1.7M merchants), Marketing and promotions (Nextdoor story), Verifications and identity (Email Address Validation); each tab has stats, a phone/UI mock image and "Read X's story" link to customers.twilio.com; (4) "SendGrid Email API features": highlight card on "99% deliverability" plus 9 feature tiles (email management, dynamic templates, validation API, deliverability insights, free SMTP trial of 100 emails/day for 60 days, SPF/DKIM/DMARC/TLS, professional services, email testing, infrastructure/failover, BIMI branded communications); (5) "How the SendGrid Email API stacks up" -> compare page; (6) "Integrate in minutes": quickstart docs, Code Exchange, API reference, interactive docs, blog; (7) "Need help building?" -> partners; (8) Email Deliverability Guide promo; (9) stats band "12M+ developers can't be wrong": 205B+ emails/month, 99% deliverability, 99.99% uptime SLA, 1.9 s median delivery; (10) free-trial CTA band; (11) FAQ accordion (11 questions incl. "When should I not use" the API, and a new "Twilio Email" vs SendGrid question); (12) site-wide AI "Product Recommender" modal (chat-like toolkit builder powered by Twilio + OpenAI) — [Email API](https://www.twilio.com/en-us/products/email-api)

**SendGrid Marketing Campaigns page (`/en-us/products/marketing-campaigns`)**
- Sub-nav: Overview, Features (Email Automation, Email Design, Signup Forms, Email Templates, Email Testing), Pricing. Sections: hero ("All function, no fuss"), logo strip ("trusted by top companies"), how it works, tabbed use cases with Glassdoor / Nextdoor / Klaviyo stories, six feature tiles (signup forms, testing, templates, list management, design, statistics), getting-started guides, stats band ("From 0 to inbox in 1.9 seconds"), "Start for free. Then pay as you go." CTA, FAQ (incl. how it differs from the Email API) — [Marketing Campaigns](https://www.twilio.com/en-us/products/marketing-campaigns)

### Inferences

- SendGrid's own-brand marketing presence has been folded into Twilio's design system; a visitor coming for "SendGrid" lands on a transition page, then on product pages. That is a weakness Lakio can contrast with a focused single-product homepage.

- Both companies lead with trust proof (volume stats, logos, G2/Capterra badges, named case studies with one metric each) and a single dominant "Start/Sign up free" CTA, with "Contact sales/Get a demo" as the secondary.

- Brevo's homepage targets marketers first; developers get one tab. SendGrid's Email API page is the closer model for a developer-first product (how-it-works diagram, code/quickstart section, stats, FAQ).

## Header navigation

### Takeaway

SendGrid uses the full Twilio mega-menu (Products, Solutions, Why Twilio, Resources, Pricing) where email is one item among ~30, plus a top utility bar (language, Support, Login) and right-side "Contact sales" / "Start for free".

### Cited Findings

**SendGrid / Twilio header (on twilio.com/en-us/sendgrid)** — [hub](https://www.twilio.com/en-us/sendgrid)
- Top utility bar: language selector (English, French, German, Japanese, Portuguese, Spanish -> /fr-fr/sendgrid, /de-de/sendgrid, /ja-jp/sendgrid, /pt-br/sendgrid, /es-mx/sendgrid); Support dropdown (Help Center, Support Plans, Partner Solutions); Login dropdown offering three consoles: Twilio Console, Twilio Segment, Twilio SendGrid ("Email and Marketing Campaigns"). An empty currency-selector container also exists in the markup.
- **Products** mega-menu: "Twilio Platform" intro card; Conversations (Conversation Memory [New], Conversation Orchestrator [New], Conversation Intelligence, Conversation Relay, Try the demo); Communications (Messaging, SMS, WhatsApp, RCS, Voice, SIP Trunking, **Email** -> /products/email-api, **SMTP Service**, Phone Numbers, Toll-free, 10DLC, Short Codes, Video API, Flex); Authentication (Verify, Lookup); Customer Data (Connections, Warehouses, Protocols, Unify, Engage, Audiences, Journeys); "See all products", links to latest innovations and integrations.
- **Solutions**: Use Cases (Verification and identity, Fraud prevention, Alerts and notifications, Appointment reminders, Lead alerts, Mass texting, Marketing and promotions, SMS marketing, Cross-sell and upsell, Optimize ad spend, Support and sales, Voice AI, AI agent productivity, IVR, Contact center, Customer data management); Teams (Developers, Data Engineering, Marketing, Product, Customer Experience); Industry (Financial services, Healthcare, Retail, Nonprofit, Hospitality, Public sector, Education, Tech); Company Size (Enterprise, Startup); "See all solutions".
- **Why Twilio**: Overview (Why Twilio, Customer stories); Differentiators (One platform, Privacy and security -> trust-center, Built for builders, Enterprise scale, Extensible by design, Real-time customer data, Artificial intelligence, Infrastructure); Company (About us, Values, Diversity, Careers, Twilio.org, Investor relations, Press and media, Events); promo card for the 2026 Gartner Magic Quadrant for CPaaS.
- **Resources**: Developers (Documentation, Code samples, Developer Hub, Champions, Changelog, Serverless); Learn (Blog, Resource Center, Guides, Reports, Webinars, Podcasts, Customer stories, Product Recommender, State of Customer Engagement, Events, Customer data recipes); Support and services (Help Center, Find a partner, Become a partner, Professional services, Support plans, Status, **SendGrid status**, Segment status); promo card for a Customer Insights Series report.
- **Pricing** mega-menu: All Pricing overview; Conversations; Communications (Messaging, SMS, WhatsApp, Conversations API, Voice, SIP Trunking, Conferencing, **Email API**, **Marketing Campaigns**, Video API, Flex); Authentication; Customer Data.
- Right side: "Contact sales" (/help/sales) and "Start for free" (try-twilio globally; signup.sendgrid.com in the SendGrid sub-bar). Search exists (privacy note "Data is collected based on search terms").
- Product pages add a sticky **sub-navigation** per product (e.g. Email API: Overview / Features / Builder Resources / Pricing) — [Email API](https://www.twilio.com/en-us/products/email-api)

### Inferences

- A 4–5 item header is the norm for a focused product (Brevo). Twilio's huge menu is a consequence of being a multi-product company and is not a model for a single-product startup.

### Gaps

- Twilio search and chat widgets were not exercised.

## Footer

### Takeaway

SendGrid's footer is Twilio's: four collapsible columns (Considering Twilio?, Products and Features, Use Cases, Developers), a legal row (careers, Twilio.org, press, investors, legal, privacy, security, Impressum, sitemap, LLMS), social icons, and an unusual "Get an AI summary" row (ChatGPT / Gemini / Claude links).

### Cited Findings

**SendGrid / Twilio footer** — [hub](https://www.twilio.com/en-us/sendgrid)
- Top: logo; "Get an AI summary" with three links that open ChatGPT, Gemini (Google AI mode) and Claude prefilled with a prompt to summarise the current page.
- Company/legal row: Twilio careers (jobs.twilio.com), Twilio.org, Press and media, Investor relations, Legal (/legal/tos), Privacy, Security (/security), Impressum (Germany), Sitemap (sitemap.xml), LLMS (twilio.com/llms.txt). Copyright "© 2026 Twilio Inc."
- Social: Facebook, X, LinkedIn, YouTube.
- Column "Considering Twilio?": About Twilio, Customer Engagement Platform, Communications, Conversational AI, User authentication and identity, Customer Data Platform, AI, Customer stories, Product Recommender, Events, Contact sales, Why Twilio.
- Column "Products and Features": SMTP, Branded Calling, Twilio Segment, Twilio Engage, Connections, SendGrid Email API, RCS messaging, Latest innovations, Pre-built solutions, Support plans, All products.
- Column "Use Cases": AI agent productivity, Customer data management, Audience segmentation, Contact center, SMS marketing, Customer acquisition, IVR, Fraud prevention, Bulk text messaging, Mass email sender (-> bulk email guide), All use cases.
- Column "Developers": Developer resources, Twilio Essentials, SDKs, CDP integrations, Serverless, Conversation, SMTP Email API (-> SendGrid SMTP getting-started doc), SMS API, WhatsApp API, Voice API, Connections, All docs.
- Language switching is in the top bar, not the footer.

### Inferences

- Both footers carry machine/AI-oriented items: Twilio links llms.txt and "summarise with AI"; Brevo publishes an LLM-readable pricing file (see Q5). Lakio could cheaply add an llms.txt and markdown pricing.

### Gaps

- None material.

## Full public site map

### Takeaway

SendGrid's public surface is now a ~30-page email slice of Twilio's ~9,800-URL English site (product, pricing, compare, resource center, docs, changelog, blog).

### Cited Findings

**SendGrid (on twilio.com, English)** — source: [Twilio en-us sitemap](https://www.twilio.com/en-us.sitemap.xml) (top-level counts: blog ~5,249, changelog ~1,630, resource-center ~443, press ~416, lp ~334, legal ~121, recipes ~114, products ~47 across all Twilio)
- Hub: `/en-us/sendgrid` (+ localized /fr-fr, /de-de, /ja-jp, /pt-br, /es-mx).
- Email API product group: `/en-us/products/email-api`, `/products/email-api/smtp-service`, `/products/email-api/email-address-validation-api`, `/products/email-api/dynamic-email-templates`, `/products/email-api/pricing`, `/products/email-api/twilio-pricing`, `/products/email-api-resources` ("Builder Resources": All-in-one builder toolbox — get started, docs, tutorials, guides, partner spotlight, what's new/coming, FAQs) — [Builder resources](https://www.twilio.com/en-us/products/email-api-resources)
- Marketing Campaigns group: `/products/marketing-campaigns`, `/email-automation`, `/email-design-editor`, `/email-templates`, `/email-testing`, `/signup-forms`, `/pricing`.
- Compare/alternatives: `/en-us/sendgrid/email-api/compare` (matrix vs Amazon SES, Mailgun, Bird, Mailchimp; rows like publicly reported send volume, deliverability metrics, validation, pricing and packaging, professional services; then four differentiator cards, analyst badges, CTA) — [compare](https://www.twilio.com/en-us/sendgrid/email-api/compare); landing pages `/lp/sendgrid-vs-amazon-ses` (four argument tiles incl. "volume-based pricing… full stop", Developers/Marketers toggle, both plan tables, differentiators, logo pagination, CTA) — [vs SES](https://www.twilio.com/en-us/lp/sendgrid-vs-amazon-ses), `/lp/sendgrid-vs-mailgun`, `/lp/sendgrid-vs-bird`, `/lp/email-brand-signup-sendgrid-vs-mailchimp`.
- Developers: `/en-us/developers/sendgrid-email` (Developer Hub theme page: docs link, blog tutorials, YouTube "Liftoff and Learn" playlist, community/support, events, "build now" Code Exchange) — [dev hub](https://www.twilio.com/en-us/developers/sendgrid-email)
- Docs: `twilio.com/docs/sendgrid` with sections Email concepts, Onboarding Guides, For Developers, API Reference, UI documentation, Data Residency, Glossary; landing shows "Send your first email" quickstarts in C#, Go, Java, Node.js, PHP, Python, Ruby, "Do more with email" (API Keys, Subusers, Teammates, Domain Authentication, SSO), GitHub SDK links and OpenAPI spec — [SendGrid docs](https://www.twilio.com/docs/sendgrid)
- Resources: Resource Center email guides (~50 email-related, e.g. deliverability guide, IP warm-up guide, buyer's guide, build-vs-buy infrastructure, bulk email guide, benchmark report); product tour demos `/resource-center/demos/email-api-tour`, `/marketing-campaigns-tour`; `/lp/email-deliverability-content-hub`; customer stories on `customers.twilio.com`.
- Changelog: ~25+ SendGrid entries (e.g. EU regional sending, SSO GA, free-plan changes, new docs site) under `/en-us/changelog/`.
- Support/status/legal: `support.sendgrid.com`, `status.twilio.com`, `/legal/service-country-specific-terms/email`, `/help/email-upgrade-request`, `/help/sales`, `/support-plans`, `/professional-services`, `/partners`.
- Company pages are Twilio's (company, careers, press, investors, trust-center, security, legal).

### Inferences

- The pages that matter for a developer email platform, common to both: product page for the API/SMTP, pricing + full feature comparison, docs hub with quickstarts per language, status page, help center, compare/"vs" pages, integrations, case studies, changelog/product updates, security/GDPR page, acceptable-use policy, legal set, and contact sales.

## Pricing page structure

### Takeaway

SendGrid splits pricing into two separate pages (Email API and Marketing Campaigns), each with a volume slider (Marketing Campaigns has two sliders: contacts and emails), four plan cards, a long feature-comparison table grouped by theme with "Back to top" links, a downloadable PDF, FAQ and CTA; prices in USD only.

### Cited Findings

**SendGrid Email API pricing** — [Email API pricing](https://www.twilio.com/en-us/products/email-api/pricing)
- Order: product sub-nav; hero with three bullet promises (free trial no card, pay only for volume and features, volume discounts) + "Start for free"; "pricing summary" bullets (free trial 100 emails/day for 60 days; Essentials from $19.95/mo; Pro/Premier include dedicated IPs); plans section with an 8-step range slider "How many emails would you like to send per month?" (<3,000 / 50,000 / 100,000 / 300,000 / 700,000 / 1,500,000 / 2,500,000 / 5,000,000+), turned into a dropdown on mobile; four cards (Free Trial, Essentials, Pro, Premier) with "Show features" expanders listing teammates, event webhooks, validations, templates; "Taxes and overages may apply".
- Price points inside the slider data: Essentials 50k $19.95, 100k $34.95; Pro 100k $89.95, 300k $249, 700k $499, 1.5M $799, 2.5M $1,099; Premier custom.
- "Full Feature Breakdown" table with jump tabs (Integration, Deliverability, Privacy and security, Analytics, Support, Collaboration), each group repeating the four column headers, plus "Back to top" link; mid-table CTA band; "Download PDF" of pricing; FAQ (6 questions: how pricing works, plan differences, which plan, free trial, overage, upgrading); final CTA with Start for free + Contact sales.
- No currency switcher in use (empty container); USD only.

**SendGrid Marketing Campaigns pricing** — [MC pricing](https://www.twilio.com/en-us/products/marketing-campaigns/pricing)
- Two sliders: contacts to store (100 / 5,000 / 10,000 / 20,000 / 50,000 / 100,000 / 200,000 / 500,000+) and emails per month (<6,000 up to 2,500,000+, 12 steps). Plans: Free Trial ($0 for 60 days), Basic (from $15/mo), Advanced (from $60/mo), Custom. Feature table groups: Design and Testing, Contacts and sending, Analytics and reporting, Deliverability, etc.
- The SES comparison landing page shows both plan sets side-by-side behind a "For Developers / For Marketers" toggle — [vs SES](https://www.twilio.com/en-us/lp/sendgrid-vs-amazon-ses)

### Inferences

- For a volume-priced email API (Lakio), SendGrid's "slider by monthly emails -> recommended plan" is the closest pattern; Brevo's "calculator with live plan summary" is the richer variant. Both pair cards with a full comparison table on the same or a linked page.

- Prices are shown as local-currency values set per market (not live FX conversion): e.g. INR and JPY prices are round, market-set numbers. This supports Lakio pricing natively in birr rather than converting from USD (inferred from the price points).

- A public, machine-readable price list (markdown/JSON) is an emerging pattern Lakio can adopt cheaply.

### Gaps

- SendGrid Marketing Campaigns tier price points beyond "starting at" were not extracted.

## Localization (relevant to birr pricing and Amharic)

### Takeaway

SendGrid relies on Twilio's six locales (en-us, fr-fr, de-de, ja-jp, pt-br, es-mx) and prices only in USD.

### Cited Findings

- Twilio/SendGrid: locale-prefixed paths (/en-us/, /fr-fr/, /de-de/, /ja-jp/, /pt-br/, /es-mx/) with a top-bar language dropdown; per-locale sitemaps; SendGrid pricing in USD only — [hub](https://www.twilio.com/en-us/sendgrid), [Twilio sitemap index](https://www.twilio.com/sitemap.xml)

### Inferences

- Neither competitor covers Amharic or birr; local-language docs and local-currency pricing are a clear gap Lakio can own.

### Gaps

- Twilio's sitemap index reports lastmod dates of 2025-12-16 while page content references 2026 events (e.g. 2026 Gartner MQ, © 2026); the sitemap timestamps may be stale. Brevo's market-by-market currency defaults were not tested from multiple regions.
