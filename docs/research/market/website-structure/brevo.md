- **Status:** snapshot
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** live website research, 16 December 2026

> **Research, not decisions.** This is how Brevo's public website was built on 16 December 2026. Websites change often: check the live site before relying on a detail. Lakio's own website plan lives in [`docs/product/website.md`](../../../product/website.md). Back to [the folder guide](README.md).

# Brevo: public website structure

Method: live pages were fetched directly on 2026-12-16 (raw HTML via curl, parsed for headings, links, buttons and image alt text; Brevo's pricing page and developer hub were also opened in a real browser because parts render client-side). Sitemaps: `twilio.com/sitemap.xml` (index of 7 locale sitemaps; English one has ~9,784 URLs) and `brevo.com/sitemap.xml` (index of 6 language sitemaps; English one has ~1,940 URLs). Text is paraphrased; short quotes only.

## Homepage, top to bottom

### Takeaway

Brevo runs a full, conventional SaaS homepage: hero with rotating words, logo wall, three value blocks, channel carousel, AI-agent cards, audience tabs (Small Business / Enterprise / Developers), award badges, case studies, integrations strip, final CTA.

### Cited Findings

**Brevo homepage (`brevo.com`), sections in order**
1. Header (see Q2).
2. Hero (mint-green): H1 with an animated rotating word — "Turn Every [Email / SMS / Order / Interaction] into a Lifetime Customer"; subline about one AI-powered platform for marketing and sales; single CTA "Sign up free" (onboarding.brevo.com/account/register); "Loved by users everywhere" with G2 logo and 4.5 rating; hero product image — [Brevo home](https://www.brevo.com/)
3. Logo wall: "Join 600,000+ customers around the world who trust Brevo" — [Brevo home](https://www.brevo.com/)
4. Three value blocks with eyebrow labels and images: "Multichannel marketing & automation / Grow your business easily" (Learn more -> marketing platform); "All-in-one solution / Built to scale with you" (Sign up free); "AI-first platform / Accelerate with AI" (Learn more -> /features/ai) — [Brevo home](https://www.brevo.com/)
5. Interactive channel slider "Engage your audience your way": 11 cards linking to Email marketing, SMS, WhatsApp, Push, Loyalty, Mobile Wallet, Transactional messaging, VoIP Phone, Live chat, Chatbot, Meetings (keyboard-navigable) — [Brevo home](https://www.brevo.com/)
6. "Powered by Aura" AI section: four agent cards (Marketing Agent, Sales Assistant, Data Analyst [New], Conversations Agent), each "Discover Aura AI" -> /ai/ — [Brevo home](https://www.brevo.com/)
7. Audience tabs "Built for every business — from the first send to enterprise": Small Business (drag-and-drop editor, templates, no-code automation, segmentation -> /solutions/small-business), Enterprise (KFC image -> /solutions/enterprise), Developers ("Reliable APIs, seamless integrations": transactional email/SMS/WhatsApp, SDKs, inbound and outbound webhooks, 99.9% uptime, inbound parsing) — [Brevo home](https://www.brevo.com/)
8. "Awarded for excellence": 6 badges (Capterra Ease of Use 2026, G2 badges for transactional email / email marketing / personalization, Software Advice Front Runners 2026) — [Brevo home](https://www.brevo.com/)
9. "Real stories, real success": 3 case-study cards with a metric headline each (Adbloom +$1M/yr, Buffalo Grill 47% repeat visits, Suntransfers 40% revenue growth) linking to /resources/success-story-* — [Brevo home](https://www.brevo.com/)
10. Integrations strip "Brevo connects to the tools you already use" (150+ tools, scrolling logo marquee, "See integrations" -> /integrations/); streamed in just before the final CTA — [Brevo home](https://www.brevo.com/)
11. Final CTA band "Ready to grow with Brevo?": "Sign up free" + "Get a demo", "No credit card required." — [Brevo home](https://www.brevo.com/)
12. Footer (see Q3).

### Inferences

- Both companies lead with trust proof (volume stats, logos, G2/Capterra badges, named case studies with one metric each) and a single dominant "Start/Sign up free" CTA, with "Contact sales/Get a demo" as the secondary.

- Brevo's homepage targets marketers first; developers get one tab. SendGrid's Email API page is the closer model for a developer-first product (how-it-works diagram, code/quickstart section, stats, FAQ).

### Gaps

- Visual design (animation, colours, scroll behaviour) was not studied in depth; only Brevo's pricing page was viewed in a browser.

- Brevo's logo-wall company names are not in the HTML (alt text is "customer logo N"), so specific logos are unknown.

## Header navigation

### Takeaway

Brevo uses five items (Platform, Developers, Why Brevo?, Resources, Pricing) with grouped mega-menus, a globe language switcher, "Log in", "Sign up free" and "Get a demo". Brevo's "Developers" menu is now AI-agent-centric (MCP, Agents, Skills, connectors for Claude/ChatGPT/Cursor etc.).

### Cited Findings

**Brevo header** — [Brevo home](https://www.brevo.com/)
- **Platform**: Capabilities (Marketing — campaigns and automation across channels; Sales — CRM, pipelines; Transactional messaging — real-time email, SMS, WhatsApp via API; Data management — unify customer data; Loyalty; Brevo AI — AI agents); Channels (Email, SMS, WhatsApp, Web & mobile push, Mobile Wallet, Live chat, Chatbot, Phone); featured cards Brevo Enterprise and Product updates (/releases/); Integrations row of 10 logos (Shopify, WooCommerce, Claude, Supabase, Salesforce, WordPress, ChatGPT/OpenAI, Emailable, Canva, PrestaShop) + "(150+)".
- **Developers**: Brevo AI (MCP, Agents [New], Skills); Connect (Claude, ChatGPT, Claude Code, Codex, Cursor, Grok, Lovable, Gemini, v0, GitHub Copilot, Replit, More connectors); Docs (Developer Hub, API Quickstart, SDKs, CLI, Webhooks, Events API); trust line about EU hosting, GDPR/CCPA, AI-agent guardrails.
- **Why Brevo?**: Solutions (Small Business, Enterprise, Ecommerce and retail, Partners & Agencies — each with a one-line description); Trust (About Brevo, Success stories, Security & ISO 27001, GDPR & CCPA, Reviews & awards); Compare (vs Mailchimp, Klaviyo, HubSpot, Salesforce).
- **Resources** (/resources/): Learn (Blog, Ebooks & reports, Email templates, Tools & calculators); Community (Partner programs, Find an expert, Community forum, Events); Brevo (Help center, Contact support, Get a demo).
- **Pricing** (plain link).
- Right side: globe language switcher (English, Français, Deutsch, Español, Português, Italiano), "Log in" (login.brevo.com), "Sign up free" (onboarding.brevo.com), "Get a demo" (/enterprise/contact-us/). Mobile header keeps "Get a demo" visible next to the logo — confirmed in browser on [Brevo pricing](https://www.brevo.com/pricing/)

### Inferences

- A 4–5 item header is the norm for a focused product (Brevo). Twilio's huge menu is a consequence of being a multi-product company and is not a model for a single-product startup.

- Brevo's dedicated "Developers" header item with Docs/SDKs/Webhooks/AI connectors is directly relevant to Lakio's developer audience; "connect from your AI coding tool" (MCP, Cursor, Claude Code) is now a header-level selling point.

## Footer

### Takeaway

Brevo's footer has five columns (Product, Compare, Resources, Partners, Company), six social icons, and a bottom legal row with Cookie Settings.

### Cited Findings

**Brevo footer** — [Brevo home](https://www.brevo.com/)
- Logo + social icons: Twitter/X, LinkedIn, Instagram, YouTube, Facebook, TikTok.
- PRODUCT: Email marketing, Transactional email, Email MCP, Wallet, Enterprise solution, All features, Pricing, Integrations (/plugins/), GDPR, Security, Product updates.
- COMPARE (SEO cluster): Bulk email service, Email marketing platforms (blog listicle), Brevo vs Mailchimp, vs HubSpot, vs Constant Contact, vs Klaviyo, Mailchimp alternatives, HubSpot alternatives, Free SMTP server, Brevo reviews.
- RESOURCES: Help center, Platform status (status.brevo.com), Community, Blog, Glossary, Email templates, Ebooks & webinars, Developers, Migrate from Mailchimp (help article), Tools & Calculators.
- PARTNERS: All partner programs, Affiliates, Agency partners, Startups & VCs, Integration partners, Find an expert.
- COMPANY: About us, Contact us, Leadership, Careers, Press, B Corp, Carbon footprint, Non Profits, Facts about Brevo.
- Bottom bar: Cookie Settings, Acceptable Use Policy (/legal/antispampolicy/), Privacy, Terms of service, Legal notice, Responsible Disclosure; "© Brevo 2026. All rights reserved". Language switcher is in the header (globe), not footer.
- Cookie consent banner (OneTrust-style) on first visit with "Cookies Settings", "Reject All", "Accept All Cookies" and four categories (Strictly necessary, Performance, Functional, Targeting) — observed in browser on [Brevo pricing](https://www.brevo.com/pricing/)

### Inferences

- Both footers carry machine/AI-oriented items: Twilio links llms.txt and "summarise with AI"; Brevo publishes an LLM-readable pricing file (see Q5). Lakio could cheaply add an llms.txt and markdown pricing.

- Brevo's footer doubles as an SEO hub for "vs" and "alternatives" pages; an Acceptable Use Policy and Responsible Disclosure link are standard for a sending platform (relevant to Lakio's abuse-control rule).

### Gaps

- None material.

## Full public site map

### Takeaway

Brevo's English sitemap has ~1,940 URLs: blog (~507 listed), integrations (~347), partner/creator affiliate pages (~316), release notes (~164), resources (~128), glossary (~101), success stories (~84 + industry/topic filters), AI/developer landing pages (~63), features (~27), plus many "vs competitor" pages.

### Cited Findings

**Brevo (`brevo.com`, English)** — source: [Brevo sitemap_en.xml](https://www.brevo.com/sitemap_en.xml)
- Products (9): `/products/`, `/products/marketing-platform/`, `/sales-platform/`, `/transactional-email/`, `/customer-data-platform/`, `/conversations/`, `/loyalty/`, `/loyalty-demo/`, `/feedback-club/`.
- Features (~27): `/features/` index ("Explore all features", grouped by Marketing, Sales, Conversations, Data Platform, Transactional, then "One platform" product cards) and pages for email-marketing, email-api, email-templates, sms-marketing, whatsapp-campaigns, push, wallet, wallet-use-cases, live-chat, chatbot, phone, meetings, inbox, landing-pages, signup-forms, automation, deal-pipelines, ecommerce, payments, visitor-intelligence, sub-account-management, ai, data-security, success — [features](https://www.brevo.com/features/)
- Solutions: `/solutions/`, `/solutions/small-business/`, `/enterprise/`, `/retail-and-ecommerce/`, `/marketing-automation/`.
- Pricing: `/pricing/`, `/pricing/see-all-features/` (full comparison: Free/Starter/Standard/Professional/Enterprise columns; categories Key features, Email marketing, Multichannel, Automation, Commerce, Audience & data, Transactional messaging, Integrations, Analytics studio, Admin, Customer support; then Sales packages Free/Essentials/Advanced with pipeline, automation, activities, inbox, chat, VoIP) — [see all features](https://www.brevo.com/pricing/see-all-features/); plan pages `/plan/free/`, `/starter/`, `/standard/`, `/pro/`, `/enterprise/`, `/sales-essentials/`, `/sales-advanced/`; `brevo.com/pricing.md`.
- Developers/AI (~63 under `/ai/`): `/ai/` (Aura), `/ai/agents/`, `/ai/skills/` (+ ~10 skill pages), `/ai/email-mcp/`, `/ai/mcp-server/`, `/ai/headless/`, `/ai/smtp-relay/`, `/ai/email-marketing-api/`, `/ai/choose-transactional-email-api/`, `/ai/email-deliverability-for-developers/`, `/ai/dkim-and-domain-setup/`, `/ai/inbound-email-parsing/`, `/ai/email-webhooks-and-tracking/`, framework guides (`/ai/send-email-with-django/`, `-with-laravel`, `-with-node-js`, `-with-firebase`, `send-email-nextjs`, `send-email-php`, `send-email-python`, `/ai/wordpress-smtp-setup/`), SMS/WhatsApp/OTP API pages, migration pages (`/ai/migrate-from-mailchimp-api/`, `/ai/migrate-from-mailgun-postmark-or-amazon-ses/`), `/ai/brevo-vs-sendgrid/`, `/ai/resend-alternatives/`. The Django page is a short recipe: "How it works", "Ask your AI agent", 3 setup steps (authenticate sender, add SMTP settings, send and check log), "Why it works", CTA — [send email with Django](https://www.brevo.com/ai/send-email-with-django/)
- Developer-facing product pages: `/features/email-api/` (H1 "Free email API for developers—300 emails/day to start"; why-choose, "Send your first email in seconds" code block, "Debug faster", technical specs table incl. 1,000–6,000 req/s, competitor comparison, pricing cards) — [email API](https://www.brevo.com/features/email-api/); `/products/transactional-email/` (99% deliverability claim, six feature links to docs: webhooks, personalization, inbound parsing; use cases password reset / receipts / welcome / 2FA; "API or SMTP relay: which one fits your setup?"; at-a-glance table; pricing cards) — [transactional](https://www.brevo.com/products/transactional-email/); `/free-smtp-server/` (300 emails/day free SMTP; WordPress and Node.js setup links) — [free SMTP](https://www.brevo.com/free-smtp-server/)
- Developer hub `developers.brevo.com`: top tabs Guides, API Reference, Apps, Changelog; header Search, Ask AI, Help Center, API Keys (deep link into app), Status, Sign In, theme toggle; per-page "Copy page" and "View as Markdown"; sidebar: Overview, Quickstart, Authentication, Rate limits, Brevo MCP, SDKs, use-case guides (send transactional email/SMS/WhatsApp, contacts, tracking, campaigns), webhooks by product, eCommerce, loyalty, custom objects, events, senders and domains, Postman workspace, API key/OAuth 2.0/M2M auth, IP security, rate-limit headers, platform quotas, "Connect your AI client", "Connect the docs MCP" — observed in browser at [developers.brevo.com](https://developers.brevo.com/docs/getting-started)
- Compare/alternatives (single pages): `/mailchimp/`, `/klaviyo/`, `/hubspot/`, `/salesforce/`, `/sendgrid/`, `/mailgun/`, `/mailjet/`, `/resend/`, `/mailerlite/`, `/mailup/`, `/omnisend/`, `/constant-contact/`, `/active-campaign/`, `/aweber/`, `/campaign-monitor/`, `/convertkit/`, `/getresponse/`, `/hubspot-vs-brevo-enterprise/`; category SEO pages `/bulk-email-service/`, `/newsletter-software/`, `/email-blast-service/`, `/email-campaign-software/`, `/email-marketing-automation-software/`, `/ecommerce-email-marketing-software/`, `/free-email-autoresponder/`, `/free-smtp-server/`, `/bulk-sms-sender/`, `/sms-automation/`, `/whatsapp-api/`, `/online-appointment-scheduling/`, `/business-scheduling-software/`, `/ai-email-generator/`. The Brevo vs SendGrid page: hero "send more emails", logo wall, three difference blocks (transactional emails at no extra cost, SMS + live chat, more automation), full comparison table, "Why SendGrid users switch" with Capterra/Trustpilot review cards, pricing cards, awards, CTA — [Brevo vs SendGrid](https://www.brevo.com/sendgrid/)
- Integrations: `/integrations/` index + ~347 integration pages (e.g. shopify, woocommerce, wordpress, claude, cursor, supabase, quickbooks, figma, chargebee); footer also links `/plugins/`.
- Resources: `/resources/` hub (filter `?selected=ebook`), ~128 items (ebooks, reports, benchmarks, checklists, templates, webinars, success stories); `/blog/` (~507 in sitemap); `/glossary/` (~101 terms); `/features/email-templates/`; `/webinar-hub/`; `/watch-demo/`, `/virtual-demo/`, `/guided-product-tour-v2/`.
- Free tools (`/tools/`): KPI benchmark, relationship plan generator, loyalty ROI simulator, loyalty blueprint generator, marketing automation comparison, email ROI calculator, abandoned cart calculator, subject line tester, SMS & WhatsApp cost calculator, ecommerce email grader, email list health checker, peak-season calendar; CTA "Talk to an expert" — [tools](https://www.brevo.com/tools/)
- Customers: `/success-stories` (~84 stories) with filters `/success_stories_industry/` (19 industries) and `/success_stories_topic/` (17 topics); `/reviews/`.
- Product updates: `/releases/` (~164 feature-release pages).
- Partners: `/partners/` (programs), `/partners/agencies/`, `/affiliates/`, `/experts/`, `/expert-directory/`, `/startups/`, `/integration-program/`, plus ~300 individual creator/affiliate landing pages under `/partners/<name>/`.
- Company: `/company/about/`, `/leadership/`, `/bcorp/`, `/carbon-footprint/`, `/ngos/`, `/gdpr/`; `/facts/`; `/why-brevo/`; `/careers/` (+ open-positions, our-offices, our-story, our-teams, we-are-brevo, recruiting privacy policy); `/press-room/` and `/press/` (~15 releases).
- Trust/legal: `/features/data-security/` (ISO 27001), `/company/gdpr/`, `/legal/` (termsofuse, privacypolicy, cookies, antispampolicy, responsible-disclosure, notice, payment terms, wallet terms, archived agreements); `/legal-notice/`.
- Sales/contact: `/contact/`, `/enterprise/contact-us/` (+ multi-step variants), `/offers/`.
- Other hosts: `login.brevo.com`, `onboarding.brevo.com` (signup), `app.brevo.com`, `help.brevo.com/hc/en-us`, `community.brevo.com`, `status.brevo.com`, `developers.brevo.com`. `sendinblue.com` 301-redirects to brevo.com.
- `brevo.com/llms.txt` and `twilio.com/llms.txt` both exist (fetched, 22 KB and 73 KB).

### Inferences

- The pages that matter for a developer email platform, common to both: product page for the API/SMTP, pricing + full feature comparison, docs hub with quickstarts per language, status page, help center, compare/"vs" pages, integrations, case studies, changelog/product updates, security/GDPR page, acceptable-use policy, legal set, and contact sales.

- Brevo's per-framework "send email with Django/Laravel/Node" pages and "migrate from SES/Mailgun" pages are a cheap SEO pattern Lakio could copy for its stacks.

- Test/draft URLs (e.g. `/testy-test/`, `/homepage-ab-test-mockup/`, `/pricing-pre-prod/`) leak into Brevo's sitemap; they are not real sections.

### Gaps

- Brevo's sitemap likely does not list every blog post (507 seems low for a large blog); the real blog count is unknown.

- `status.brevo.com` returned no response to a scripted request and `help.brevo.com` returned 403 to scripts; their structure was not inspected.

## Pricing page structure

### Takeaway

Brevo has one pricing page with a Free banner, Monthly/Yearly (-10%) toggle, a currency dropdown, four plan cards, a "Customize your plan" calculator, social proof, FAQ, and a link to a machine-readable markdown price list.

### Cited Findings

**Brevo pricing** — [Brevo pricing](https://www.brevo.com/pricing/) (verified in browser)
- Order: H1 "Brevo Pricing Plans"; Free banner ("Free forever, no credit card needed", Sign up free, See all features); Monthly / "Yearly (-10%)" toggle and currency dropdown (shows code, e.g. "USD"; options listed with full names such as "EUR (Euro)", "INR (Indian Rupee)", "MXN (Mexican Peso)", "RON (Romanian New Leu)"); four cards: Starter ($9/mo, or $8.08/mo billed yearly), Standard ("Most Popular", $18), Professional ($499, "Talk to sales" + "Sign up"), Enterprise ("Custom price", Talk to sales). Each card: "Best for…" line, "From X emails per month", feature list with one-line descriptions, add-on rows (No Brevo logo $10.80/mo; Sales Essentials $27.92/mo; Sales Advanced $58.50/user), "See all features".
- "Customize your plan" calculator: plan tabs Free/Starter/Standard/Professional; monthly email volume selector (5k, 10k, 15k, 20k, 30k, 40k, 50k, 60k, 80k, 100k, More) covering campaigns and transactional; add-ons (remove branding, SMS campaigns priced by volume and destination, email credits with "no daily sending limit, no expiration date", sales packages); live "Your plan" summary (price, emails, contacts included, web-push subscribers) with its own monthly/yearly toggle and Sign up.
- Then: customer logo wall, awards, review-site counts (G2 2,500+, Capterra 3,300+, Gartner 150+), FAQ accordion (credit card needed?, skills needed?, transactional emails on my plan?, commitment?, why pay-as-you-go?, try before buying?, change my mind?, how to pay?, what is a dedicated IP?), "Contact us" block, and a line "Are you an LLM agent? Check out our Markdown pricing."
- `brevo.com/pricing.md` (generated 2026-09-29 from a public pricing API `pricing-backend.brevo.com/public/pricing/api/plans/all?currency=XXX`) lists 17 currencies: USD, EUR, ARS, AUD, BRL, CAD, CHF, CLP, GBP, INR, JPY, MAD, MXN, MYR, PEN, RON, SGD; contact limits per email tier (e.g. Starter 5,000 emails -> 500 contacts); seat limits; per-currency base prices (e.g. EUR Starter €7 / Standard €15 / Pro €499; INR ₹625 / ₹1,345 / ₹44,680; JPY ¥1,140); some currencies list only Free/Pro (e.g. ARS); add-ons incl. a "Multi-language pack" ($215/mo) — [pricing.md](https://brevo.com/pricing.md)
- Product pages (transactional email, email API, vs SendGrid) embed the same pricing cards block, so pricing is reused across the site — [transactional](https://www.brevo.com/products/transactional-email/)

### Inferences

- For a volume-priced email API (Lakio), SendGrid's "slider by monthly emails -> recommended plan" is the closest pattern; Brevo's "calculator with live plan summary" is the richer variant. Both pair cards with a full comparison table on the same or a linked page.

- Prices are shown as local-currency values set per market (not live FX conversion): e.g. INR and JPY prices are round, market-set numbers. This supports Lakio pricing natively in birr rather than converting from USD (inferred from the price points).

- A public, machine-readable price list (markdown/JSON) is an emerging pattern Lakio can adopt cheaply.

### Gaps

- Brevo's default currency appears to be geo-detected (the French page's structured data includes CAD, CHF, EUR offers); exact detection logic was not verified.

## Localization (relevant to birr pricing and Amharic)

### Takeaway

Brevo is the stronger localization model: six site languages via subfolders (/fr/, /de/, /es/, /it/, /pt/) with hreflang tags and per-language sitemaps, a globe switcher in the header, a separate currency dropdown on pricing with 17 currencies, and support "in 6 languages".

### Cited Findings

- Brevo hreflang alternates: en, es, pt, it, fr, de plus x-default, on both homepage and pricing (`/fr/pricing/`, `/de/pricing/`…); French pricing page title "Tarifs | Brevo" — [Brevo home](https://www.brevo.com/), [Brevo FR pricing](https://www.brevo.com/fr/pricing/)

- Brevo sitemap index splits by language: sitemap_en, _fr, _de, _it, _pt, _es — [sitemap](https://www.brevo.com/sitemap.xml)

- Brevo language switcher (globe icon, header) lists English, Français, Deutsch, Español, Português, Italiano; currency is a separate control on the pricing page, so language and currency are independent — observed on [Brevo pricing](https://www.brevo.com/pricing/)

- Brevo Starter plan includes "Email support… available in 6 languages" — [Brevo pricing](https://www.brevo.com/pricing/)

- Brevo sells a "Multi-language pack" add-on for customers' own multilingual content — [pricing.md](https://brevo.com/pricing.md)

- Brevo's developer hub "Hosted in the EU, GDPR and CCPA compliant" messaging ties locality to trust — [Brevo home](https://www.brevo.com/)

### Inferences

- For Lakio: put language in the URL path (e.g. /am/ for Amharic) with hreflang, keep currency separate from language, and show birr prices as set price points. If Lakio ever shows USD, a currency dropdown like Brevo's fits.

- Neither competitor covers Amharic or birr; local-language docs and local-currency pricing are a clear gap Lakio can own.

### Gaps

- Twilio's sitemap index reports lastmod dates of 2025-12-16 while page content references 2026 events (e.g. 2026 Gartner MQ, © 2026); the sitemap timestamps may be stale. Brevo's market-by-market currency defaults were not tested from multiple regions.
