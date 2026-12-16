- **Status:** snapshot
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** live website research, 16 December 2026

> **Research, not decisions.** This is how MailBluster's public website was built on 16 December 2026. Websites change often: check the live site before relying on a detail. Lakio's own website plan lives in [`docs/product/website.md`](../../../product/website.md). Back to [the folder guide](README.md).

# MailBluster: public website structure

Method: I fetched the live pages directly (raw HTML via curl, plus WebFetch for rendered text) and read both sites' sitemap.xml files.

## Homepage, top to bottom

### Takeaway

MailBluster runs a cheaper-looking, more cluttered page: a promo bar, "Send bulk emails at the least cost", a logo wall, a feature list, big stats, testimonials, a pricing CTA and an awards wall.

### Cited Findings

**MailBluster homepage (https://mailbluster.com/)**
0. **Above the header:** A dismissible promo bar ("BFCM Deals… Save Up to 90%", "Get discount" to `/offer`). Below the nav sits a second announcement strip, "MailBluster SMTP is Released", which links to a blog post. — [MailBluster home](https://mailbluster.com/)
1. **Hero:** H1 "Send bulk emails at the least cost", with the subhead "Affordable, powerful email marketing for everyone". CTAs are "Sign up free" (`app.mailbluster.com/auth/signup`) and "Schedule a demo" (`/schedule-a-demo`). Visuals include decorative corner images, cloud illustrations, a ball illustration and a background video element. — [MailBluster home](https://mailbluster.com/)
2. **Logo wall:** "Trusted by 59,659 businesses and email marketers" over a looping logo grid that includes Atlassian, UC Berkeley and SAP. — [MailBluster home](https://mailbluster.com/)
3. **Intro:** A "Why use MailBluster?" label, the H2 "Powerful. Simple. Affordable." and a feature-cloud illustration. — [MailBluster home](https://mailbluster.com/)
4. **Feature list:** Seven items, each with an illustration and a "More details" link: List segmentation (`/features/email-segmentation`), A/B testing ("See screenshots" opens four images), Email templates (`/features/templates`), Real-time tracking & report (`/features/real-time-tracking`), Drag & drop composer (`/features/drag-and-drop-editor`), Double opt-in (`/features/double-opt-in`), and Multi SMTP providers, tagged "New" (`/features/smtp-service`). — [MailBluster home](https://mailbluster.com/)
5. **"More to love":** Ten unlinked bullets: deliverability, custom fields, merge tags, import without re-confirmation, mass actions, tags, multiple brand users and roles, bounce/complaint handling, developer API, and custom campaign URLs. — [MailBluster home](https://mailbluster.com/)
6. **"Fun facts" stats:** 1,763,071,455 emails sent, 14,909,285 managed subscribers and 10,000 customers, each with a spot illustration. — [MailBluster home](https://mailbluster.com/)
7. **Testimonials:** H2 "People love talking about us", with six reviewer cards with avatars and Capterra and SourceForge badges. — [MailBluster home](https://mailbluster.com/)
8. **Pricing CTA:** H2 "Send more emails. Spend less." with "View pricing" (`/pricing`) and "Get 14 day free trial" (sign-up). — [MailBluster home](https://mailbluster.com/)
9. **Awards spotlight:** A trophy illustration, H2 "Here's why we are the best!", eight unlinked badges, and "Browse all awards by year" linking to `/awards`. — [MailBluster home](https://mailbluster.com/)

### Inferences

- Both sites end with social proof plus a repeat CTA. EmailOctopus leads on simplicity and support; MailBluster leads on price and volume numbers.

## Header navigation

### Takeaway

MailBluster has Features, Pricing, a Resources dropdown and an Integration mega-menu, plus "Sign in" and "Try it free".

### Cited Findings

**MailBluster header** — [MailBluster home](https://mailbluster.com/); [MailBluster pricing](https://mailbluster.com/pricing)
- A dismissible promo bar sits above the header.
- **Features:** An anchor link to the homepage section `/#features`. No dropdown; `/features` itself shows homepage-style content.
- **Pricing:** `/pricing`
- **Resources** (dropdown): Blog (`/blog`), Help (`/help`), API Doc (`app.mailbluster.com/api-doc`), Public Roadmap (`/public-roadmap#/all-ideas/`), Templates (`/features/templates`).
- **Integration** (mega-menu of logo tiles, each with a one-line description). Most tiles point to blog how-to posts or third-party sites, not a directory: WordPress (wordpress.org plugin), WooCommerce, Salesforce, Zapier, Zoho, Make (all blog posts), Pabbly Connect (pabbly.com), Integrately (blog), and Monkedo (monkedo.com).
- **Right side:** "Sign in" (`app.mailbluster.com/auth/signin`) and "Try it free" (`app.mailbluster.com/auth/signup`).

### Inferences

- MailBluster's integrations menu points to blog posts, which suggests no real integrations directory. That is a weaker pattern.

## Footer

### Takeaway

MailBluster has three groups (a collapsible Comparisons list, unlabeled Company and Legal groups), social icons and a copyright line.

### Cited Findings

**MailBluster footer** — [MailBluster home](https://mailbluster.com/)
- Grey logo; social icons for YouTube, Facebook, LinkedIn, Instagram and X; "© MailBluster 2026".
- **Comparisons** (a collapsible toggle): vs Sendy, vs Ongage, vs Mailchimp, vs GetResponse, vs EmailOctopus. All are blog posts under `/blog/...`.
- **Company (unlabeled):** About, Contact, Blog, Branding (`/branding`), Write for us, Affiliate program.
- **Legal (unlabeled):** Terms, Privacy policy, Cookie policy, Acceptable use policy, Data processing terms, Vulnerability disclosure policy.
- There is no address, no language switcher and no status link.

### Inferences

- Neither footer links a status page. EmailOctopus has one at status.emailoctopus.com (see section 4); I found none for MailBluster.

## Full public site map

### Takeaway

MailBluster has about 30 marketing pages, but its help centre has about 394 articles and its template gallery 125 templates in about 70 categories.

### Cited Findings

**MailBluster** (from the sitemap index's 5 child sitemaps) — [MB sitemap index](https://mailbluster.com/sitemap.xml); [page sitemap](https://mailbluster.com/page-sitemap.xml)
- **Marketing pages (30):** `/`, `/pricing`, `/features`, `/about`, `/contact`, `/help`, `/awards`, `/branding`, `/deals`, `/offer`, `/winter-sale-2026`, `/flash-ltd-terms-2026`, `/public-roadmap`, `/schedule-a-demo`, `/schedule-a-call`, `/affiliate-program`, `/affiliate-terms`, `/write-for-us`, `/security-disclosure-acknowledgements`, `/vulnerability-disclosure-policy`, plus legal: `/terms`, `/privacy`, `/cookies`, `/acceptable-use-policy`, `/data-processing-terms`. — [page sitemap](https://mailbluster.com/page-sitemap.xml)
- **Feature pages (`/features/...`):** smtp-service, email-segmentation, real-time-tracking, double-opt-in, drag-and-drop-editor, templates. — [page sitemap](https://mailbluster.com/page-sitemap.xml)
  - Feature page template (`/features/email-segmentation`): hero with "Sign up free" and "Schedule a demo" plus a hero illustration, 3 sub-features each with a "Watch tutorial" YouTube link, "Why segmentation matters" (3 stat cards, e.g. "95.11% inbox placement"), "Explore more features", FAQs, a "Badges of honor" awards row, related blog and help links, and "Ready to send smarter emails?". — [Segmentation](https://mailbluster.com/features/email-segmentation)
  - **BYO-SMTP / SES page (`/features/smtp-service`):** "Best SMTP providers for faster delivery". It has provider cards for Amazon SES, Postmark, Mailgun and SMTP2GO, each with "Integrate now" (a help article) and "Watch tutorial" (YouTube). Then "Don't see your favorite SMTP service? Add to roadmap", FAQs and awards. — [SMTP service](https://mailbluster.com/features/smtp-service)
- **Template gallery:** `/features/templates` ("Email newsletter templates"), with 125 template detail pages (`/features/templates/<slug>`) and about 70 category pages (`/features/templates/category/<slug>`: agency, black-friday, newsletter, onboarding, transactional, welcome, invoice, etc.). — [Templates](https://mailbluster.com/features/templates); [template sitemap](https://mailbluster.com/template-sitemap.xml); [category sitemap](https://mailbluster.com/template_category-sitemap.xml)
- **Help centre:** `/help` ("How can we help?") lists every article grouped by 19 category pages (`/help/<cat>`): aws, mailbluster, pricing, campaigns, templates, spam-bounce, leads, brand, forms, segments, billing, account, integration, automation, reports, managed-smtp, postmark, mailgun, smtp2go. The individual-article sitemap (`/helps/<slug>`) lists about 394 articles, with an AWS/SES-heavy set (sandbox exit, domain verification, SNS, "via amazonses.com", account pause). — [Help](https://mailbluster.com/help); [help sitemap](https://mailbluster.com/help-sitemap.xml); [helps sitemap](https://mailbluster.com/helps-sitemap.xml)
- **Blog:** `/blog` (26 paginated pages), with category tabs: All, Amazon SES & AWS, Best Practices, Comparison, Deals & Discounts, Features, Integration, Marketing, News, Security, Templates. Comparison and integration content lives here. — [Blog](https://mailbluster.com/blog)
- **About:** "Get to Know Us". Says MailBluster is powered by Amazon SES, founded 2015, incorporated in Delaware and founder-owned. Founding story: built for sister startup ThemeWagon. Culture section; contact hello@. No team photos or address. — [About](https://mailbluster.com/about)
- **Contact:** "We love it when you reach out to us", with Email us, Chat with us, a marketing-inquiries email and social icons. — [Contact](https://mailbluster.com/contact)
- **Awards:** `/awards` with badges grouped by year (2026, 2025, 2024, 2023, 2022). — [Awards](https://mailbluster.com/awards)
- **Brand kit:** `/branding` with a logo zip download, glyph and wordmark, minimum clearance, primary/secondary/grey palettes with copy buttons, and Nunito typography. — [Branding](https://mailbluster.com/branding)
- **Public roadmap:** `/public-roadmap` with tabs "Public Roadmap" and "Submit Ideas/Issue". — [Roadmap](https://mailbluster.com/public-roadmap)
- **Demo:** `/schedule-a-demo` links to Calendly, then testimonials and "Ready to send emails that actually reach inboxes?". — [Demo](https://mailbluster.com/schedule-a-demo)
- **Promotions:** `/offer` (BFCM countdown with coupon cards for Pro, Executive and Managed), `/deals` ("Smart email bundles…" with a MailBluster vs MailerLite vs Brevo feature breakdown), `/winter-sale-2026`. — [Offer](https://mailbluster.com/offer); [Deals](https://mailbluster.com/deals); [Winter sale](https://mailbluster.com/winter-sale-2026)
- **Affiliate:** `/affiliate-program`, hosted on FirstPromoter (recurring commission, 90-day cookie, etc.), with FAQs and terms. — [Affiliate](https://mailbluster.com/affiliate-program)
- **Write for us:** A guest-post guidelines page. — [Write for us](https://mailbluster.com/write-for-us)
- **API docs:** `app.mailbluster.com/api-doc` is a JavaScript single-page app; the static HTML has only a title. — [API doc](https://app.mailbluster.com/api-doc)
- **Status page:** status.mailbluster.com did not resolve (no response). — fetched 16 Dec 2026

### Inferences

- MailBluster's help centre is its real SES-education moat (dozens of AWS/SES articles). Lakio's equivalent would explain domain verification, DNS and deliverability in plain language for Ethiopian developers.

### Gaps

- I did not render the MailBluster API docs layout (JavaScript only).

## Pricing page structure

### Takeaway

MailBluster prices by **emails sent**, with Pro and Executive (bring-your-own SMTP, a flat fee plus $0.60 per 1,000 emails) and Managed (bundled SMTP), plus a cost calculator and a 9-question FAQ.

### Cited Findings

**MailBluster `/pricing`** — [MB Pricing](https://mailbluster.com/pricing)
- Hero "Simple, Transparent Pricing", then a Monthly/Yearly toggle ("Save 28.5%").
- **Pro** (bring your own SMTP): ~~$7~~ $5/mo + $0.60 per 1,000 emails.
- **Executive** (bring your own SMTP): ~~$14~~ $10/mo + $0.60 per 1,000 emails, adding 1-to-1 setup, 3-year retention and a 5% yearly reward.
- **Managed** (marked "Recommended"): ~~$17~~ $12.14/mo, with volume tiers from 10k to 1M emails/month, a 14-day free trial, no credit card, and a dedicated account manager.
- Blocks for "Always free, no credit card required" and "Money back guarantee" (100% refund).
- **Cost calculator:** Enter emails/month and choose BYO SMTP (Pro/Executive plus a provider: Amazon SES, Postmark, Mailgun, SMTP2GO, with a line-item breakdown) or Managed (pack price plus overage).
- **FAQ (9):** whether you need to connect SMTP; Managed vs BYO; whether pricing includes SMTP fees; other costs; switching providers; free plan; monthly plans; overage; high-volume pricing.
- "Still have a question? … Chat with us". No currency switcher and no feature comparison table.
- Internal inconsistencies on the page: the toggle says yearly saves 28.5% while an FAQ says 10%, and the Managed card shows $12.14 while the calculator shows a $15 pack.

### Inferences

- Lakio's model (birr, SES-backed) sits between the two. EmailOctopus's two-product split (managed vs Connect/BYO-SES) on separate URLs and MailBluster's per-email calculator are both useful references. A single page with a toggle may be clearer than EmailOctopus's separate URL.

- EmailOctopus's 5-question FAQ is far leaner than MailBluster's SMTP-heavy FAQ; Lakio's FAQ will likely need SES/DNS answers like MailBluster's.

## Brand illustrations and mascot

### Takeaway

MailBluster has a lightly used mascot (only found on the affiliate page) and otherwise uses cartoon spot illustrations (clouds, ball, bolt, trophy).

### Cited Findings

- MailBluster's affiliate page hero uses `mascot-top.png`, alt "MailBluster mascot". No other fetched MailBluster page referenced a mascot. — [Affiliate](https://mailbluster.com/affiliate-program)

- MailBluster's homepage and feature pages use illustration sets: cloud corners, a ball, a feature cloud, spot illustrations for stats, a trophy for awards, and per-feature PNGs (segmentation, A/B testing, SMTP providers). — [MB home](https://mailbluster.com/); [Segmentation](https://mailbluster.com/features/email-segmentation)

- MailBluster publishes a brand kit page (logo, glyph, palettes, Nunito font). — [Branding](https://mailbluster.com/branding)

### Gaps

- I did not view the MailBluster mascot image itself, so its character type is unknown.
