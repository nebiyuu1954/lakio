- **Status:** snapshot
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** live website research, 16 December 2026

> **Research, not decisions.** This is how Postmark's public website was built on 16 December 2026. Websites change often: check the live site before relying on a detail. Lakio's own website plan lives in [`docs/product/website.md`](../../../product/website.md). Back to [the folder guide](README.md).

# Postmark: public website structure

Method: I downloaded the live HTML of each page directly (no third-party summaries) and extracted the order of sections, headings, links and buttons. I also pulled both sitemaps (`postmarkapp.com/sitemap.xml`, 959 URLs; `mailgun.com/sitemap_index.xml`, 31 sub-sitemaps) to list every page. Text is paraphrased; short quotes are marked. Anything I could not see in the raw HTML (content loaded later by JavaScript) is listed under Gaps.

## Homepage, top to bottom

### Takeaway

Postmark's homepage is short and developer-first. In order: a wall of customer tweets, a one-line promise, a tabbed code sample in 7 languages, a "switching from…" migration picker, three illustrated reasons (deliverability, separate transactional/broadcast streams, support with a 95% happiness score), a feature grid, and a final call to action.

### Cited Findings

**Postmark homepage (https://postmarkapp.com/), in order**
1. **Announcement bar** (dismissible "x"): promotes teaching AI coding agents to send email with "Postmark Skills", with a Learn more link to the blog post. — [Postmark home](https://postmarkapp.com/)
2. **Header**: logo, nav (see Q2), "Log in" and "Start free trial". A mobile variant adds "Already have an account? Log in →". — [Postmark home](https://postmarkapp.com/)
3. **Hero ("lovewall")**: a scrolling wall of 9 real customer tweets with avatar photos. Each tweet links to the original on X/Twitter, and several name competitors (for example "Sendgrid = Frustration Postmark = 💌", and a tweet comparing Mailgun's 5–10s delivery with Postmark's under 1s). Over the wall sits the H1 "The email delivery service that people actually like". Subtext: stop worrying whether email reached the inbox and get back to building products. CTAs: **Start free trial** (→ account.postmarkapp.com/sign_up) and **API documentation →** (→ /developer). — [Postmark home](https://postmarkapp.com/)
4. **Logo strip** under the hero, captioned "Since 2010, we've delivered billions of emails…": Paddle, Indie Hackers, Faire, IKEA, Litmus, Desk, Minecraft, Livestream, UNICEF, Asana, Moz, Code Climate, LiveChat, 1Password, Wistia, Betterment, Webflow, InVision. — [Postmark home](https://postmarkapp.com/)
5. **"Start sending in minutes"**: a tabbed code block with cURL, Node, Python, Rails, Ruby, PHP and C#, plus a "More" link to /developer/integration/official-libraries. Each tab shows install and send code and links to its library docs. — [Postmark home](https://postmarkapp.com/)
6. **"Switching to Postmark?"**: a banner with a dropdown, "I'm switching from…" (SendGrid, Mailgun, Amazon SES, SparkPost, Mailchimp Transactional, Resend), that takes you to the matching migration guide. — [Postmark home](https://postmarkapp.com/)
7. **Reason 1, "Stellar deliverability (without paying for a dedicated IP)"**: an illustration plus copy about vetting every sender and never letting spammers in. Learn more →. — [Postmark home](https://postmarkapp.com/)
8. **Reason 2, "Promotional and transactional emails never mix"**: an illustration plus copy saying API/SMTP handles resets, notifications and newsletters, with promotional mail routed on a separate stream. "Learn more about Message Streams →". — [Postmark home](https://postmarkapp.com/)
9. **Reason 3, "Great support as a standard"**: an illustration plus a live-style stat widget, "95% Customer Happiness Rating" (Great 95% / Okay 3% / Not Good 2%, "gathered over the past 60 days"). The copy notes there is no extra charge for premium support. — [Postmark home](https://postmarkapp.com/)
10. **Interactive logo banner**: the same logos, linking to /customers ("Since 2010 we've delivered billions of emails…→"). — [Postmark home](https://postmarkapp.com/)
11. **"Explore our features"**: a 3-column link grid with Email API, SMTP Service, Message Streams, Transactional Email, Email Delivery, Email Templates, Inbound Email, Analytics, Webhooks, Security, Rebound, and Bulk API (tagged "New"). — [Postmark home](https://postmarkapp.com/)
12. **Bottom CTA banner**: "Ready to get started?", "Join thousands of businesses…", button "Try Postmark free · No Credit Card Required". — [Postmark home](https://postmarkapp.com/)
13. **Footer** (see Q3). — [Postmark home](https://postmarkapp.com/)

### Inferences

- Postmark leads with social proof from individual developers (tweets) and with code. Mailgun leads with enterprise logos, analyst studies and a multi-product story. A developer-focused newcomer like Lakio fits Postmark's pattern more closely.

- Both homepages use a "migration/switching" hook: Postmark's is on the homepage itself, Mailgun's is in the Developers menu and on /developers.

- Postmark's three "reasons" use one illustration each. This is the slot where a mascot-style illustration would sit naturally.

### Gaps

- Exact copy that JavaScript rotates or animates (for example, whether the tweet wall auto-scrolls) cannot be confirmed from HTML alone. That it scrolls is inferred from the wall being duplicated in the markup.

- I could not see the visual styling (colours, motion) without a rendered browser.

## Header navigation

### Takeaway

Postmark has 5 top-level items: Why Postmark?, Product (a 3-column mega-menu: Features / Postmark For / Postmark vs.), Pricing, Resources and Help. Buttons: Log in and Start free trial.

### Cited Findings

**Postmark header** — [Postmark home](https://postmarkapp.com/)
- **Why Postmark?** → /why
- **Product** (dropdown with 3 headed columns):
  - *Features*: Email API (/email-api), SMTP Service (/smtp-service), Message Streams (/message-streams), Transactional Email (/transactional-email), Email Delivery (/email-delivery), Email Templates (/email-templates), Inbound Email (/inbound-email), Analytics & Retention (/email-analytics), Integrations (/integrations), Bulk API "New" (/bulk-api)
  - *Postmark For*: Agencies, Enterprise, Startups, Bootstrapped Startups, Side Projects (/for/…)
  - *Postmark vs.*: SendGrid, Mailgun, Amazon SES, SparkPost, Mandrill, Resend "New" (/compare/…-alternative)
- **Pricing** → /pricing
- **Resources** (dropdown): Blog, API Documentation (/developer), Getting Started (/manual), Email Guides (/guides), Email Comic (/postmark-express), Webinars, Videos, Podcast, Labs, DMARC Digests (external, dmarcdigests.com), Glossary
- **Help** (dropdown): Support Center (/support), Contact Support (/contact), Talk to Sales (/talk-to-sales), Status (status.postmarkapp.com)
- **Right side**: Log in (account.postmarkapp.com/login) and **Start free trial** (account.postmarkapp.com/sign_up). There is no "Contact sales" button in the header; sales lives inside Help.
- The dropdown items have no sub-descriptions; they are plain links.

### Inferences

- Postmark puts "vs. competitor" links directly in the main product menu, which is aggressive comparison marketing for a small vendor. Mailgun keeps "vs" pages out of the nav and relies on search (SEO) for them.

### Gaps

- None material.

## Footer

### Takeaway

Postmark's footer is a large link directory: Product, Community (socials), Features, Postmark For, Postmark vs., Resources, Help, and "Visit ActiveCampaign for:", plus a legal bar.

### Cited Findings

**Postmark footer** — [Postmark home](https://postmarkapp.com/)
- **Product**: Pricing, Customers, Reviews (/reviews), Dedicated IPs (/dedicated-ips), Referral Partner Program (/lp/referral-partner-program), Latest Updates (/updates)
- **Community**: Discord, X, LinkedIn, YouTube (icons)
- **Features**: Email API, Bulk API, SMTP Service, Message Streams, Transactional Email, Email Delivery, Templates, Inbound Email, Analytics & Retention, Integrations, Webhooks (/email-webhooks), Security (/security), Email Experts (/email-experts), Rebound (/rebound)
- **Postmark For**: Agencies, Startups, Enterprise, Bootstrapped Startups, Side Projects, Developers (→ /send-email)
- **Postmark vs.**: SendGrid, SparkPost, Mailgun, Amazon SES, Mandrill (→ /compare/mailchimp-transactional-alternative), Resend
- **Resources**: Blog, API Documentation, API Explorer (/api-explorer), Getting Started, Email Guides, Email Comic, Videos, Podcast, DMARC Digests, Webinars, Labs, Migration Guides, Newsletter, Glossary
- **Help**: Support Center, Contact Support, Talk to Sales, Service Status
- **Visit ActiveCampaign for:** (parent-company cross-sell) Autonomous Marketing, Email Marketing, CRM & Sales Automation, WhatsApp Automation, SMS Automation, Forms & Landing Pages
- **Bottom bar**: "Made with [heart] at ActiveCampaign", Privacy Policy ↗ (ActiveCampaign's), Terms of Service, EU Data Protection (/eu-privacy), Cookie Policy, a "Cookie settings" button, and © ActiveCampaign, LLC, 2026. No language switcher.

### Gaps

- None material.

## Full public site map

### Takeaway

Postmark's sitemap has 959 URLs. The bulk is the support centre (253), blog (313), changelog "updates" (116), developer docs (52), guides (33) and customer stories (31), plus about 30 marketing pages.

### Cited Findings

**Postmark: every non-blog page group found** (all under https://postmarkapp.com) — [Postmark sitemap](https://postmarkapp.com/sitemap.xml)
- **Core / product**: / , /why, /pricing, /pricing.txt, /email-api, /smtp-service, /message-streams, /transactional-email, /email-delivery, /email-templates, /inbound-email, /email-analytics, /email-webhooks, /security, /email-experts, /rebound, /dedicated-ips, /api-explorer, /ios (mobile app), /slack-app, /mailmason, /transactional-email-templates, /bulk-api. /bulk-api is linked in the nav and returns 200 but is missing from the sitemap. — [Postmark sitemap](https://postmarkapp.com/sitemap.xml); [Bulk API page](https://postmarkapp.com/bulk-api)
- **Audience ("Postmark For")**: /for/agencies, /for/startups, /for/enterprise, /for/bootstrapped-startups, /for/side-projects. The /for/startups page links to a special offer on bootstrapped-startups. — [For startups](https://postmarkapp.com/for/startups)
- **Developers landing**: /send-email ("Postmark is for Developers") with per-language pages /send-email/php, /node, /net, /python, /ruby, /rails, /java, /wordpress, showing library counts (for example "PHP 19 libraries") and "View All 55 Libraries". — [Send email](https://postmarkapp.com/send-email)
- **Compare ("vs") pages**: /compare (hub with logo picker), /compare/sendgrid-alternative, /mailgun-alternative, /sparkpost-alternative, /amazon-ses-alternative, /mailchimp-transactional-alternative, /resend-alternative. — [Compare hub](https://postmarkapp.com/compare)
- **Migration guides**: /migration-guides plus /sendgrid, /mailgun, /amazon-ses, /sparkpost, /mailchimp-transactional-formerly-mandrill, /resend. — [Postmark sitemap](https://postmarkapp.com/sitemap.xml)
- **Integrations**: /integrations plus 22 partner pages (Supabase, Mailcoach, Datadog, Craft Campaign, Customer.io, Bubble, Craft CMS, Figma, Google Sheets, Gravity Forms, Gravity SMTP, Netlify, Slack, Stripe, Stripo, Typeform, WP Mail SMTP, Zapier, ActiveCampaign, Tabular, SureTriggers, Marka). — [Postmark sitemap](https://postmarkapp.com/sitemap.xml)
- **Developer docs** (on the main domain, /developer): a left sidebar with Overview (Introduction, Get started), Integration (Official libraries, Community libraries, Tools and Integrations, AI Prompts), User guide (API, SMTP, IP Allowlisting, Processing inbound, Tracking opens/links, Managing your account, Sandbox mode), API reference (Overview, Email, Bulk, Bounce, Templates, Server, Servers, Message Streams, Messages, Domains, Sender signatures, Stats, Inbound rules, Webhooks, Suppressions, Data Removal), and Webhooks (Delivery, Bounce, Spam complaint, Open, Click, Subscription change, Inbound, SMTP API Error). The intro page "Build with Postmark" lists "Things worth knowing first" (keep streams separate, verify sender, 10 MB per email, 50 recipients). — [Postmark developer](https://postmarkapp.com/developer)
- **Getting started manual**: /manual. **Support centre**: /support, with categories (getting-started, sending-emails, sending-best-practices, inbound-emails, email-delivery, dmarc-reports, account-billing, activecampaign) and 244 articles. — [Postmark sitemap](https://postmarkapp.com/sitemap.xml)
- **Guides (deliverability and content)**: /guides plus DMARC, DKIM (how it works, set up), SPF, troubleshooting delivery, Gmail inbox actions, transactional best practices, and best practices for welcome, password reset, receipt, trial expiration, invitation and comment-notification emails; bounce handling; choosing a provider; sending on behalf of users; domain reputation; domain warm-up; agency guides; broadcast best practices; vetting customers; SMTP; dedicated vs shared IPs; bounces; dunning (+ examples); deliverability; email design. — [Postmark sitemap](https://postmarkapp.com/sitemap.xml)
- **Glossary**: /glossary plus email-deliverability, domain-reputation, email-authentication, ip-reputation, dmarc, sender-policy-framework, dkim. — [Postmark sitemap](https://postmarkapp.com/sitemap.xml)
- **Customers / case studies**: /customers (31 stories, each card with a quote, for example Asana, 1Password, Minecraft, VSCO, Mastodon, LiveChat, Vet Tix, DriveWealth) plus /reviews and /loves/what-makes-postmark-different. — [Customers](https://postmarkapp.com/customers)
- **Content**: /blog (313 URLs; topics: Product news, Email delivery, Engineering, Newsletter, Challenge; paginated; newsletter sign-up in the sidebar), /webinars (13), /videos (23), /podcast (7 episodes), /postmark-express (the email comic "Journey to the inbox", chapters 1–6 plus glossary, TOC and subscribe; also "Dun dun dunning" and "Ruthy redemption"), /newsletter. — [Postmark blog](https://postmarkapp.com/blog); [Postmark sitemap](https://postmarkapp.com/sitemap.xml)
- **Changelog**: /updates, filterable by type (Web, Mobile, API, Labs, Libraries, Company), with dated entries and "Show details" expanders. Recent entries include the first SOC 2 Type 2 report (5 Nov 2026), 2FA on the free plan (23 Sep 2026) and IP Allowlisting (27 Aug 2026). — [Postmark updates](https://postmarkapp.com/updates)
- **Free tools (Labs)**: /labs lists DMARC Reports (dmarc.postmarkapp.com), SpamCheck (spamcheck.postmarkapp.com), the Slack bot, Rebound and SMTP Field Manual (smtpfieldmanual.com). Open source: Postmark Skills, Postmark MCP Server, Postmark CLI, MailMason, MailBrush, MailHandler, Email Templates, StyleMerge, Mustachio, a webhooks tool and PactMaker. DMARC Digests (dmarcdigests.com) is a paid sister product linked from the nav. — [Postmark Labs](https://postmarkapp.com/labs)
- **Sales / contact**: /contact, /talk-to-sales, /request-demo, /meetup-sponsorship, /write-for-us, /lp/referral-partner-program, /postmark-affiliate-referral-program-agreement. — [Postmark sitemap](https://postmarkapp.com/sitemap.xml)
- **Legal / trust**: /terms-of-service, /terms-of-service-dmarc, /terms-of-service-spamcheck, /eu-privacy, /dpa, /ccpa-notice, /cookie-policy, /do-not-track, /thank-you-soc-request, /postmark-activecampaign-faq. Privacy policy is hosted on activecampaign.com. Trust portal: trust.activecampaign.com. — [Postmark sitemap](https://postmarkapp.com/sitemap.xml); [Postmark updates](https://postmarkapp.com/updates)
- **Status**: status.postmarkapp.com ("All systems are go!", recent notices, history, a Status API, subscriber sign-in, "Powered by Sorry™"). — [Postmark status](https://status.postmarkapp.com/)
- No careers page or "About" page appears on postmarkapp.com (company pages sit with ActiveCampaign). — [Postmark sitemap](https://postmarkapp.com/sitemap.xml)

### Inferences

- Postmark keeps docs, changelog, support centre and comic on the main domain (one brand, one design). Mailgun splits across subdomains (docs, help, login, signup, status, feedback, security) because it is part of the larger Sinch group.

- For a v1 skeleton, Postmark's set is a good minimum. Mailgun's solutions, industries, glossary and lander pages are mostly SEO volume.

### Gaps

- I did not open /pricing.txt on Postmark. Its purpose (likely a machine-readable pricing file for AI assistants) is inferred, not confirmed.

## Pricing page structure

### Takeaway

Postmark has one pricing page: a volume slider, 4 plan cards (Free, Basic, Pro, Platform, with Pro marked "Most Popular!"), a hidden "Hey Big Sender!" sales form for high volume, a feature comparison table, 3 paid add-ons, a feature icon list, competitor logos, testimonials and a 10-question FAQ. There is no yearly toggle, and the FAQ says annual plans don't exist yet.

### Cited Findings

**Postmark /pricing** — [Postmark pricing](https://postmarkapp.com/pricing)
- **Hero**: H1 "Simple pricing that scales with your business". Subtext: no hidden fees. CTA "Start Free Trial · No Credit Card Required".
- **Slider**: "How many emails do you send and receive each month?" (default 10,000).
- **Plan cards** (at 10k): **Free** $0 (100 emails/month, no overages; "Perfect for:" testing, evaluating, side projects); **Basic** $15/mo (overage $1.80/1,000, 45-day retention, 5 domains); **Pro** $16.50/mo, "Most Popular!" (overage $1.30/1,000, retention up to 365 days, 10 domains, inbound processing); **Platform** $18/mo (overage $1.20/1,000, unlimited domains). CTAs: Start Free Trial / Buy Now (all go to sign-up).
- **Hidden section, "Hey Big Sender!"**: a contact-sales form (name, company email, current provider dropdown, volume bands <1.5M, 1.5–10M, >10M). It is marked `hidden` in the HTML.
- **"Get started risk-free, for free"** band: the free plan of 100 emails/month never expires.
- **Comparison table** (sticky plan header with prices and buttons). Groups: *Send and Receive* (REST API, SMTP, multi-region SMTP routing, transactional, Bulk API, batch, daily limit, inbound, transactional streams, broadcast streams, servers, domains, templates, template editor, vetted IPs, dedicated IPs, suppression, DKIM/SPF/DMARC); *Seamless Integration* (sandbox mode, dynamic API docs, migration guides, event webhooks, secure webhook endpoints, official SDKs); *Data & Analytics* (activity retention, full message retention 45 days, bounce data, rates, open/link tracking, tagging, Stats API); *Support & Security* (SOC 2, user roles, GDPR, pen-testing, DDoS protection, 2FA, API permissions); *Users* (up to 4 / 6 / unlimited).
- **Optional add-ons**: Dedicated IPs from $50/month per IP (for senders of 300k+/month, Pro and up); Custom activity retention from $5/month (Pro and up); DMARC monitoring from $14/month per domain.
- **Icon list**, "All the tools you need…": six illustrated features (speed "up to 4x faster", inbound to JSON, templates, 45-day history, delivery stats published on the status page, link tracking).
- **Compare strip**: "See how Postmark stacks up…" with logos linking to the vs pages.
- **Testimonials**: Asana (with "Read the full story"), Childcare.co.uk, Ten4 Design and Proposify.
- **FAQ (10)**: free trial; dedicated IPs; going over the monthly limit (overage billed with the next month's plan); payment types (cards only, no PayPal or POs); no tier between 100 and 10k; bulk marketing via Message Streams; high-volume plans; no rollover; bootstrapped discount ($75 credit if launched, charging and not externally funded); annual plans ("Not right now").
- **Closing banner**: "Trusted by leading businesses worldwide", logo wall, "Try Postmark Free".

### Inferences

- Both use a per-1,000 overage model and a volume slider. Postmark explains overage in the FAQ; Mailgun shows it on each card. A birr-priced Lakio could copy the slider plus on-card overage, and use the FAQ for "no rollover" and payment methods.

### Gaps

- Prices at other slider positions are rendered by JavaScript and were not captured. Only the default state (Postmark 10k, Mailgun 50k label with the 10k/50k/100k cards) is recorded.

## Distinctive elements and trust signals

### Takeaway

Postmark's personality comes from hand-drawn illustrations (paper planes, envelopes, a postbox, a clipboard), an email comic (Postmark Express), a tweet "lovewall", a live 95% support-happiness widget, published delivery times per inbox provider, and the transactional-vs-broadcast "Message Streams" story.

### Cited Findings

- **Postmark Message Streams story**: a dedicated page, "A better way to send all your application email", with sections "Postmark is no longer for transactional email only", "Separate streams to protect transactional and broadcast messages", "Transactional or broadcast?", "Proven deliverability", and a 9-question FAQ. The homepage section "Promotional and transactional emails never mix" points to it. — [Message Streams](https://postmarkapp.com/message-streams); [Postmark home](https://postmarkapp.com/)
- **Delivery-time stats**: /why and the vs pages show a widget of transactional delivery times for Gmail, Apple, Hotmail, AOL and Yahoo ("the last 30-60 days"). The pricing page says delivery stats are published on the status page. — [Why Postmark](https://postmarkapp.com/why); [Postmark pricing](https://postmarkapp.com/pricing)
- **/why page structure**: numbered reasons 1–4 (reliable delivery with times widget, 45-day history, templates, support with the 95% widget), then "Need more reasons?" (GDPR, simple monthly plans "start at $15", quick setup), a feature grid and a CTA. — [Why Postmark](https://postmarkapp.com/why)
- **Postmark compare pages**: tabbed comparison (Sending, Inbound, Data & Analytics, Reliability, Security), with "Let us know" links if a comparison is wrong. Then a delivery-times widget, support, screenshots of the activity feed, templates with links to best-practice guides, about 9 tweets from people who switched, "What would it take to switch?" linking to the migration guide, pricing and FAQ. The /compare hub offers a free delivery consultation and "we'll double your first purchase" for switchers. — [Postmark vs Mailgun](https://postmarkapp.com/compare/mailgun-alternative); [Compare hub](https://postmarkapp.com/compare)
- **Postmark AI-agent positioning**: announcement bar for Postmark Skills, MCP server, an "AI Prompts" docs section, and blog posts about the MCP server. — [Postmark home](https://postmarkapp.com/); [Postmark Labs](https://postmarkapp.com/labs); [Postmark blog](https://postmarkapp.com/blog)
- **Postmark ownership**: the footer credits ActiveCampaign and cross-sells its products. Copyright is © ActiveCampaign, LLC. — [Postmark home](https://postmarkapp.com/)

### Inferences

- Postmark proves trust with transparent, live-looking numbers (delivery times, a support score) and personal voices (tweets). Mailgun proves it with scale and third-party validation. A small brand like Lakio can copy Postmark's transparent-numbers approach (for example, a public delivery-speed or status widget) without needing big logos.

- Postmark's illustration style and comic show that one playful brand element can coexist with a professional site. This is relevant to the planned pigeon mascot.

### Gaps

- The actual delivery-time numbers (per inbox provider) are loaded by JavaScript and were not in the HTML of /why or status.postmarkapp.com, so I could not record them.

- I could not judge the visual style (colours, animation, illustration look) beyond image alt text and file names, because no rendered screenshots were taken.
