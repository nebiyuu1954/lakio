- **Status:** snapshot
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** live website research, 16 December 2026

> **Research, not decisions.** This is how Mailgun's public website was built on 16 December 2026. Websites change often: check the live site before relying on a detail. Lakio's own website plan lives in [`docs/product/website.md`](../../../product/website.md). Back to [the folder guide](README.md).

# Mailgun: public website structure

Method: I downloaded the live HTML of each page directly (no third-party summaries) and extracted the order of sections, headings, links and buttons. I also pulled both sitemaps (`postmarkapp.com/sitemap.xml`, 959 URLs; `mailgun.com/sitemap_index.xml`, 31 sub-sitemaps) to list every page. Text is paraphrased; short quotes are marked. Anything I could not see in the raw HTML (content loaded later by JavaScript) is listed under Gaps.

## Homepage, top to bottom

### Takeaway

Mailgun's homepage is a longer, corporate product-suite page. In order: a dark hero with a dashboard screenshot and big-brand logos, four product cards (Send, Optimize, Validate, Inspect), one row per product, result stats, a Forrester study, one testimonial, and a sign-up band. It has no code sample.

### Cited Findings

**Mailgun homepage (https://www.mailgun.com/), in order**
1. **Pre-nav utility bar** (above the main nav): Search, "Sinch Email" sister brands, About, Blog, Help, and a language switcher (see Q2). — [Mailgun home](https://www.mailgun.com/)
2. **Main nav**: Mailgun Sinch logo, Pricing, Products, Developers, Solutions, Resources, plus Log in, **Start for free** and **Contact sales** on the right. — [Mailgun home](https://www.mailgun.com/)
3. **Announcement bar**: says Mailgun has a plugin for Cursor, linking to cursor.com's marketplace. — [Mailgun home](https://www.mailgun.com/)
4. **Hero (dark theme, glow effect)**: eyebrow "DELIVER EMAILS". H1 "Transactional Email Delivery Service & API for Developers". Subtext: one platform to send, validate, test and optimize email at scale, "Built for developers. Shared with marketers." CTAs: **Get started for free** (→ signup.mailgun.com/new/signup) and **Schedule a demo** (→ /contact/schedule-a-demo/). The visual is a product dashboard screenshot (image file "MG_APP_Email_Deliverability-Dark.png"). — [Mailgun home](https://www.mailgun.com/)
5. **Logo strip**: "Join over 150,000 businesses, including 8 of the 10 largest tech companies in the world", with Lyft, Microsoft, Dribbble, Wikipedia, NHL, American Express and Substack. — [Mailgun home](https://www.mailgun.com/)
6. **"Customize your email delivery and sending"**: 4 cards with images, one per product line: Send emails, Optimize emails, Validate emails, Inspect emails. — [Mailgun home](https://www.mailgun.com/)
7. **Send row**, eyebrow "RELIABLE SCALABILITY", H2 "Send and deliver emails with assurance". CTAs: Explore pricing (→ /pricing/) and Key features (→ /products/send/). Image on the side. — [Mailgun home](https://www.mailgun.com/)
8. **Optimize row**, eyebrow "EFFORTLESS PERFORMANCE", H2 "Optimize emails with purpose". CTAs: Explore pricing (→ /pricing/optimize/) and Key features (→ /products/optimize/). — [Mailgun home](https://www.mailgun.com/)
9. **Validate row**, eyebrow "EFFECTIVE VALIDATION", H2 "Validate email lists with accuracy". CTAs: Talk to sales and Key features (→ /products/validate/). — [Mailgun home](https://www.mailgun.com/)
10. **Inspect row**, eyebrow "Quality assurance", H2 "Preview with confidence" (Email on Acid tools). CTAs: Contact sales (→ /products/inspect/#form) and Key features. — [Mailgun home](https://www.mailgun.com/)
11. **Stats**, eyebrow "BUILT ON PROOF, NOT PROMISES", H2 "The data speaks for itself": 21% fewer bounces, 65% higher open rates, 100% more clicks ("results current customers see"). — [Mailgun home](https://www.mailgun.com/)
12. **Forrester section**, H2 "The leverage you need with an email delivery provider you can trust". CTAs: Download the Forrester TEI study (→ /resources/research/forrester-tei-study/) and Customer stories (→ /resources/case-studies/). — [Mailgun home](https://www.mailgun.com/)
13. **Single testimonial**: Omnisend's Head of Deliverability and Compliance Operations, with company logo and photo, and "Read the customer story" (→ the Omnisend case study). — [Mailgun home](https://www.mailgun.com/)
14. **Sign-up band**, H2 "Let's get sending.": get started free, "Send up to 100 emails/day free", button **Sign up for free**. It has a decorative graphic made of about 24 tiled images. — [Mailgun home](https://www.mailgun.com/)
15. **Footer** (see Q3). — [Mailgun home](https://www.mailgun.com/)

### Inferences

- Postmark leads with social proof from individual developers (tweets) and with code. Mailgun leads with enterprise logos, analyst studies and a multi-product story. A developer-focused newcomer like Lakio fits Postmark's pattern more closely.

- Both homepages use a "migration/switching" hook: Postmark's is on the homepage itself, Mailgun's is in the Developers menu and on /developers.

### Gaps

- Exact copy that JavaScript rotates or animates (for example, whether the tweet wall auto-scrolls) cannot be confirmed from HTML alone. That it scrolls is inferred from the wall being duplicated in the markup.

- I could not see the visual styling (colours, motion) without a rendered browser.

## Header navigation

### Takeaway

Mailgun has two nav bars. A small utility bar holds Search, Sinch Email, About, Blog, Help and Language. The main bar holds Pricing, Products, Developers, Solutions and Resources, as mega-menus with promo cards. Buttons: Log in, Start for free and Contact sales.

### Cited Findings

**Mailgun header** — [Mailgun home](https://www.mailgun.com/)
- **Utility bar (top)**:
  - Search (opens a search field)
  - *Sinch Email* (sister brands): Mailjet, Email on Acid
  - *About*: Company (/about/), Partners (→ /industries/martech/), Careers (/about/jobs/)
  - Blog (/blog/)
  - *Help*: Contact Support (/contact/support/), Help Center (help.mailgun.com), Documentation (documentation.mailgun.com), SDKs (docs SDK page), Status (status.mailgun.com), Security Portal (trust.sinch.com)
  - *Language*: English, Français (/fr/), Deutsch (/de/), Español (/es/), Portuguese (/pt/)
- **Main bar**:
  - **Pricing** → /pricing/
  - **Products** (each item has a one-line description): Send ("Email API & SMTP services to send, receive, and track emails"), Optimize ("Tools and services to improve your email deliverability"), Validate ("Clean your email list via API or bulk list upload"), Inspect ("Preview and test your emails before campaigns launch")
  - **Developers**: *Documentation*: API Documentation, Migration Guides (/developers/#migration-guides). *Tools*: SDKs, Integrations. Promo cards: Developer Blog (/blog/developers/) and Developer Hub (/developers/)
  - **Solutions**: *By Industry*: Martech, Fintech, Healthcare, Communications. *By use case*: Transactional Email Platform, Email Deliverability Services, Email Reputation Services, Blocklist Monitoring Services, Email Testing Services. *By feature*: Send Email API, SMTP Relay, Email Validation API, Email List Validation, Email Template Builder, Email Inbox Placement. Promo card: Enterprise (/enterprise/)
  - **Resources**: Learn (/resources/), Blog, Guides, Research reports, Case Studies, Integrations, Podcasts, Videos, Deliverability Academy, State of email deliverability. Promo cards: Documentation, Release Notes (/releases/), Email Impact Report
- **Right side**: Log in (login.mailgun.com), **Start for free** (signup.mailgun.com) and **Contact sales** (/contact/sales/)
- **Product sub-nav**: product pages such as /products/send/ add a sticky sub-menu (Send API, SMTP, Email Logs, Email Analytics, Email Routing, Contact Sales). /enterprise/ has its own sub-menu (Email Sending, Burst Sending, Security, Infrastructure, Consulting). — [Mailgun Send](https://www.mailgun.com/products/send/); [Mailgun Enterprise](https://www.mailgun.com/enterprise/)

### Inferences

- Postmark puts "vs. competitor" links directly in the main product menu, which is aggressive comparison marketing for a small vendor. Mailgun keeps "vs" pages out of the nav and relies on search (SEO) for them.

- Mailgun's "Partners" link points to the Martech industry page. This looks like a configuration quirk rather than intent (inferred).

### Gaps

- None material.

## Footer

### Takeaway

Mailgun's footer has a newsletter sign-up, socials, trust badges (ISO, CSA, GDPR), three columns (Platform, Resources, Company) and a legal bar that includes "Report Spam" and "Acceptable Use Policy".

### Cited Findings

**Mailgun footer** — [Mailgun home](https://www.mailgun.com/)
- **Left block**: logo, a **Start for free** button, "Subscribe to the Mailgun newsletter" form (email plus required Terms/Privacy checkboxes and newsletter consent), "Follow us" (LinkedIn, X, Facebook), and "Trusted & certified" badges: ISO, CSA, GDPR
- **Platform**: Send, Optimize, Validate, Inspect, Enterprise, Consulting (/enterprise/email-consulting-services/), SAML Authentication (/enterprise/saml-authentication/), Release Notes
- **Resources**: Customer Stories, Integrations, Help Center, API Documentation, Service Status, Send Feedback (feedback.mailgun.com), Become a Partner (/about/partners/get-in-touch/), State of Email Deliverability, Blog, Sitemap (links to the XML sitemap)
- **Company**: About Us, Careers, AI info (/ai-info/), Mailjet, Email on Acid, Sinch, Contact Sales, Try for Free
- **Bottom bar**: Copyright © 2026 Mailgun, Report Spam (/receiving-spam-from-mailgun/), Cookie Notice, GDPR Compliance (/gdpr/), Acceptable Use Policy (/legal/aup/), Terms of Service, Privacy Policy, DPA (on sinch.com)
- **Docs site footer** (documentation.mailgun.com) is separate and minimal: Sinch Security, Privacy, Legal & Compliance, Cookie Statement, © Sinch. It also has an "Ask AI" button. — [Mailgun docs](https://documentation.mailgun.com/)

### Inferences

- Both footers repeat the full feature list, a standard SEO pattern. Mailgun's "Report Spam" and "Acceptable Use Policy" links in the bottom bar are abuse-handling signals that matter for a shared-infrastructure sender like Lakio.

### Gaps

- None material.

## Full public site map

### Takeaway

Mailgun's sitemap is a WordPress/Yoast index of 31 sub-sitemaps, translated into FR/DE/ES/PT. The English side includes 25 feature pages, 17 solution pages, 25 compare pages, 10 "comparisons", 28 case studies, 26 integrations, 83 release notes, 116 glossary terms, about 506 blog posts, 46 podcasts and 49 videos. Its docs live on a separate subdomain.

### Cited Findings

**Mailgun: English pages by group** (all under https://www.mailgun.com) — [Mailgun sitemap index](https://www.mailgun.com/sitemap_index.xml)
- **Core pages**: /, /pricing/, /pricing/optimize/, /pricing/inspect/, /products/, /developers/, /enterprise/, /industries/, /about/, /contact/, /contact/sales/, /contact/support/, /contact/schedule-a-demo/, /schedule-meeting/, /security-privacy/, /gdpr/, /ai-info/, /supported-email-clients/, /bulk-sender-faq-google-yahoo/, /email-referrals/, /latest-stories/, /mailgun-renewal-team/, /receiving-spam-from-mailgun/, /email-verification/email-verifier/, and SLA pages (/sla/verifications-performance/, /sla/enterprise-performance/, /sla/enterprise-response-time/). — [Mailgun page sitemap](https://www.mailgun.com/page-sitemap.xml)
- **Products**: /products/send/, /optimize/, /validate/, /inspect/, plus deliverability-services, reputation-check and blocklist landers. — [Mailgun products sitemap](https://www.mailgun.com/products-sitemap.xml)
- **Features (24)**: email-api, smtp-server, email-logs, email-analytics, inbound-email-routing, email-parsing, email-templates, html-email-editor, email-send-time-optimization, email-view-time-optimization, managed-email-throttling, email-list-management, email-inbox-placement, email-validation-api, email-list-validation (+ preview), email-engagement-validation, email-id-verification, ai-insights, email-accessibility, code-analysis, link-validation, email-preview, image-validation. — [Mailgun features sitemap](https://www.mailgun.com/features-sitemap.xml)
- **Solutions / use cases (16)**: transactional-email-platform, email-service-provider, email-deliverability-service, email-reputation-service, email-blocklist-monitoring-service, email-testing-software, email-spam-checker, email-bounce-management-software, email-blast-service, email-list-cleaning-service, email-newsletter-service, rapid-fire-email-service, white-label-email-service, mass-email-service, email-marketing-software, free-bulk-email-marketing-services. — [Mailgun solutions sitemap](https://www.mailgun.com/solutions-sitemap.xml)
- **Industries**: healthcare, fintech, retail, martech (+ /redundancy, /migration), communications-providers. — [Mailgun industries sitemap](https://www.mailgun.com/industries-sitemap.xml)
- **Enterprise**: /enterprise/ (contact, thanks, saml-authentication, burst-sending, security, infrastructure, email-consulting-services; email-api is linked from its sub-nav). — [Mailgun enterprise](https://www.mailgun.com/enterprise/)
- **Compare / "vs" (24 + 9)**: /compare/ hub; "alternatives" pages (MailerLite, MailerSend, Moosend, Elastic Email, Mailchimp, Resend, Bird, SendGrid, Amazon SES, Brevo, Postmark, SMTP2GO, SMTP.com); head-to-head pages (vs SendGrid, Brevo, Elastic Email, Resend, MailerSend, Postmark, Bird/SparkPost, Amazon SES, Mailchimp Transactional, SMTP2GO, SMTP.com); plus older /resources/comparisons/ (vs Validity, SparkPost, Mailchimp; SparkPost/Sendinblue/Mailchimp/Mandrill/Mailgun alternatives; ESP comparisons). — [Mailgun compare sitemap](https://www.mailgun.com/compare-sitemap.xml); [comparisons sitemap](https://www.mailgun.com/comparisons-sitemap.xml)
- **"Mailgun vs Postmark" page structure**: hero with 2 CTAs, "Top reasons teams switch", a comparison table (for example free tier 100/day vs 100/month; 30 vs 45 days retention), inbox placement, support, a feature table, compliance comparison, review scores ("4.1 out of 5" vs "2.0 out of 5"), a pricing table by volume, "Choose Mailgun if…/Choose Postmark if…", a migration section, FAQ, CTA and internal links. — [Mailgun vs Postmark](https://www.mailgun.com/compare/mailgun-vs-postmark/)
- **Migration guides**: /resources/guides/ migrating from Bird, Mailchimp Transactional and SendGrid, plus guides on deliverability, supply-chain email and security compliance. — [Mailgun guides sitemap](https://www.mailgun.com/guides-sitemap.xml); [Mailgun developers](https://www.mailgun.com/developers/)
- **Developer hub (/developers/)**: hero "Everything you need to build with email" (Get your free API key, View Full Documentation), 4 cards (API docs, Integrations, Resources, Release Notes), API docs per product, 5 developer blog tutorials, 6 SDK cards (Go, Node.js, PHP, Java, Ruby, Python), featured integrations (WordPress, Webhooks, n8n, Lovable, MCP Server, Salesforce), migration guides, and a CTA ("Send up to 100 emails/day free"). — [Mailgun developers](https://www.mailgun.com/developers/)
- **Docs (separate subdomain)**: documentation.mailgun.com, with product tabs Send (/docs/mailgun), Optimize (/docs/inboxready), Validate (/docs/validate) and Inspect (/docs/inspect). Each has a Quickstart or OpenAPI reference, search and "Ask AI". Help centre is separate: help.mailgun.com (Zendesk). — [Mailgun docs](https://documentation.mailgun.com/)
- **Integrations (25)**: Zapier, Make, Slack, Shopify, Google Analytics, Datadog, Splunk, GitHub Actions, Webhooks, Mailgun API, n8n, Pipedream, Heroku, Replit, SAP S/4HANA, Lovable, MCP Server, HubSpot, Salesforce, Asana, ActiveCampaign, Workato, Salesforce Marketing Cloud Next, WordPress, Cursor. — [Mailgun integrations sitemap](https://www.mailgun.com/integrations-sitemap.xml)
- **Resources hub (/resources/)**: a filterable library ("Resources: 158") with filters for Research, Handbooks, Guides, Videos, Podcasts, Case studies and Integrations. — [Mailgun resources](https://www.mailgun.com/resources/)
- **Research**: Forrester TEI study, State of Deliverability 2023, email economy survey, email customer experience; plus the interactive reports /state-of-email-deliverability/ (9 chapters) and /email-impact-report/. — [Mailgun research sitemap](https://www.mailgun.com/research-sitemap.xml); [SOED chapters](https://www.mailgun.com/soed-chapter-sitemap.xml)
- **Case studies**: 27 (for example Omnisend, Fin, Airguru, ActivePipe, Avada, UserVoice). **Videos**: 48 (the "Deliverability Academy" series). **Podcasts**: 45. **Glossary**: 115 terms. **Release notes**: /releases/ (82 entries). **Blog**: /blog/ (categories Company, Deliverability, Developers, Email, Product; 44 pages; cards show category and read time). — [Mailgun blog](https://www.mailgun.com/blog/); counts from the sub-sitemaps at [Mailgun sitemap index](https://www.mailgun.com/sitemap_index.xml)
- **Free tools / templates**: /resources/tools/email-templates/ (newsletter, builder and transactional templates), /resources/learn/gdpr/, /resources/deliverability-academy/. The "email verifier" page (/email-verification/email-verifier/) is a marketing page whose CTA is sign-up, not a free in-browser checker. — [Mailgun resources sitemap](https://www.mailgun.com/resources-sitemap.xml); [Email verifier](https://www.mailgun.com/email-verification/email-verifier/)
- **About / company**: /about/ (Hello!, culture/support/global coverage, careers CTA to Workable, timeline 2010 founded → 2011 Y Combinator → 2012 Rackspace → 2017 independent → 2019 Thoma Bravo → 2021 Sinch), /about/jobs/, /about/regions/, /about/reviews/, /about/partners/maverick/ (partner programme + terms), /about/partners/get-in-touch/, and /about/events/ (4 events). — [Mailgun about](https://www.mailgun.com/about/); [about sitemap](https://www.mailgun.com/about-sitemap.xml)
- **Paid-ad landers**: /lander/ (25, for example mailgun-vs-sendgrid, smtp-services, languages-nodejs, languages-python, enterprise-email-openai, email-api-infrastructure-built-for-ai-apps). — [Mailgun lander sitemap](https://www.mailgun.com/lander-sitemap.xml)
- **Legal**: /legal/terms/, /legal/privacy-policy/, /legal/aup/, /legal/cookie-policy/, /legal/cookie-statement/, /legal/sla/, /legal/hipaa-baa/ (plus "-old" archived versions). Security/trust: security.mailgun.com and trust.sinch.com. — [Mailgun legal sitemap](https://www.mailgun.com/legal-sitemap.xml); [Mailgun Send](https://www.mailgun.com/products/send/)
- **Status**: status.mailgun.com. **Feedback**: feedback.mailgun.com. — [Mailgun home](https://www.mailgun.com/)

### Inferences

- Postmark keeps docs, changelog, support centre and comic on the main domain (one brand, one design). Mailgun splits across subdomains (docs, help, login, signup, status, feedback, security) because it is part of the larger Sinch group.

- For a v1 skeleton, Postmark's set is a good minimum. Mailgun's solutions, industries, glossary and lander pages are mostly SEO volume.

### Gaps

- Sub-pages of documentation.mailgun.com were not crawled one by one; only the portal's top-level structure is listed.

- The Mailgun blog URL count (about 506 English) comes from the sitemap, and the translation filter is approximate.

## Pricing page structure

### Takeaway

Mailgun splits pricing into tabs (Send / Optimize / Inspect), each with a volume slider and a USD/EUR/GBP currency switch. Send has 4 plans (Free, Basic, Foundation, Scale) with per-1,000 overage and validation prices on each card, a 4-group comparison table, an Enterprise block, "Why leading brands choose Mailgun" and an FAQ.

### Cited Findings

**Mailgun /pricing/ (Send)** — [Mailgun pricing](https://www.mailgun.com/pricing/)
- **Tab switcher** at the top: Send (/pricing/), Optimize (/pricing/optimize/), Inspect (/pricing/inspect/).
- **Hero**: eyebrow "Mailgun Send", H1 "Flexible plans built for email delivery".
- **Controls**: "I want to send 50,000 emails/month" (a slider with steps 10k, 50k, 100k, 250k, 500k, 750k, 1M, 2.5M, More) and a Currency selector ($ USD / € EUR / £ GBP). No monthly/annual toggle was found.
- **"Need more?" enterprise form**: "The full service for high volume senders".
- **Plan cards**: **Free** (3,000 emails/mo shown as included, but capped at 100 emails/day; 1 domain, 1 API key, 1-day logs, 1 inbound route; "Try for free"); **Basic** from $15/mo for 10k (no daily limit, overage options, customizable dashboard "New", 5 inbound routes; overage from $1.80/1,000 emails and $1.20/100 validations); **Foundation** "Free for 1 month, then" $35/mo for 50k (1,000 domains, template builder, 5-day logs, full inbound routing; overage $1.30/1,000); **Scale** "Free for 1 month, then" $90/mo for 100k (SAML SSO, 5,000 validations, dedicated IP pools, send-time optimization, live phone and chat support, 30-day logs; overage $1.10/1,000, $0.80/100 validations). A "Recommended" badge exists on every card in the HTML.
- **Comparison table**, 4 groups: *Email Sending* (SMTP, REST API, mailing lists, recipient variables, domains, log retention, bounce classification, message retention, analytics, inbound routing, templates, webhooks, uptime SLA, STO); *Deliverability and Performance* (validations, suppression, automated IP warm-up, SPF/DKIM/DMARC/BIMI, link tracking, dedicated IPs, IP pools, Inbox Placement and Reputation Monitoring "available on Optimize", Rapid Fire SLAs); *User Management and Security* (2FA, multi-user, roles, SAML SSO, subaccounts, RBAC API keys); *Customer Support* (knowledge centre, SDKs, feedback forum, docs, ticket, chat, phone, early access, managed support).
- **Enterprise services** block: everything in Scale plus custom features, deliverability services and burst-sending SLA. CTA "Request a quote".
- **"Why leading brands choose Mailgun"**: choose data region (US/EU), localized support, AI-powered send-time tools.
- **FAQ** ("Need answers? We got 'em"): upgrading; how Mailgun works; billing (prorated first month, overages billed at the start of the next month); API vs SMTP; dedicated IPs (extra IPs $59/IP/month); users per plan (unlimited except Free and Basic; Free = 1 user); how to test first.
- **Optimize tab**: Pilot ($49/mo after a free month: 2,500 validations, 25 inbox placement tests, AI Insights), Starter ($99/mo: adds spam-trap and blocklist monitoring, Google Postmaster and Microsoft SNDS integrations, health score), Contract (custom, technical account manager). Overages per placement test and per 100 validations. — [Mailgun Optimize pricing](https://www.mailgun.com/pricing/optimize/)
- **Inspect tab**: Basic ($99/mo after a free month: 1,000 previews), Premium ($199/mo: 2,000 previews plus accessibility, code analysis, link/image validation, spam checks, code editor), Contract (custom). $0.15/preview overage. It includes a "Not sure which plan is right for you?" estimator (by weekly test volume or by program questions). — [Mailgun Inspect pricing](https://www.mailgun.com/pricing/inspect/)

### Inferences

- The hidden "Hey Big Sender!" block is most likely revealed by JavaScript when the slider passes the top self-serve volume (inferred from the `hidden` attribute and its placement next to the cards). Mailgun's "Recommended" badge is likely moved by the slider in the same way (inferred).

- Both use a per-1,000 overage model and a volume slider. Postmark explains overage in the FAQ; Mailgun shows it on each card. A birr-priced Lakio could copy the slider plus on-card overage, and use the FAQ for "no rollover" and payment methods.

### Gaps

- Prices at other slider positions are rendered by JavaScript and were not captured. Only the default state (Postmark 10k, Mailgun 50k label with the 10k/50k/100k cards) is recorded.

## Distinctive elements and trust signals

### Takeaway

Mailgun's distinctiveness is enterprise proof: Fortune-scale logos, the Forrester TEI study, outcome stats, financially backed SLAs, an uptime figure, compliance badges and a multi-language site.

### Cited Findings

- **Mailgun trust signals**: "Join over 150,000 businesses, including 8 of the 10 largest tech companies"; outcome stats 21% / 65% / 100%; the Forrester TEI study; ISO, CSA and GDPR badges in the footer. — [Mailgun home](https://www.mailgun.com/)
- **Mailgun Send page stats**: "98% average email delivery rate", "24.6m average monthly volume", "0.42% average bounce rate". SLAs: Rapid Fire Delivery, Rapid Fire Throughput, Email Validation and Support Response Time, described as financial commitments. — [Mailgun Send](https://www.mailgun.com/products/send/)
- **Mailgun Enterprise stats**: "99.99%" and "650 billion plus emails". — [Mailgun Enterprise](https://www.mailgun.com/enterprise/)
- **Mailgun regions and language**: send through the US or EU (and a new Australian region from 10 Nov 2026, per the blog); site available in EN, FR, DE, ES and PT. — [Mailgun pricing](https://www.mailgun.com/pricing/); [Mailgun blog](https://www.mailgun.com/blog/); [Mailgun home](https://www.mailgun.com/)
- **Mailgun AI positioning**: Cursor plugin banner, MCP server and Lovable/Replit integrations, AI Insights feature, an /ai-info/ page, and AI-themed landers. — [Mailgun home](https://www.mailgun.com/); [Mailgun developers](https://www.mailgun.com/developers/)

### Inferences

- Postmark proves trust with transparent, live-looking numbers (delivery times, a support score) and personal voices (tweets). Mailgun proves it with scale and third-party validation. A small brand like Lakio can copy Postmark's transparent-numbers approach (for example, a public delivery-speed or status widget) without needing big logos.

### Gaps

- I could not judge the visual style (colours, animation, illustration look) beyond image alt text and file names, because no rendered screenshots were taken.
