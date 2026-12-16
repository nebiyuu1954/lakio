- **Status:** snapshot
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** live website research, 16 December 2026

> **Research, not decisions.** This is how EmailOctopus's public website was built on 16 December 2026. Websites change often: check the live site before relying on a detail. Lakio's own website plan lives in [`docs/product/website.md`](../../../product/website.md). Back to [the folder guide](README.md).

# EmailOctopus: public website structure

Method: I fetched the live pages directly (raw HTML via curl, plus WebFetch for rendered text) and read both sites' sitemap.xml files. EmailOctopus is a Next.js site whose menus and some content load in the browser, so I read the header menus from the page's own data. Anything I could not see directly is marked "inferred" or listed under Gaps.

## Homepage, top to bottom

### Takeaway

EmailOctopus runs a calm, one-message homepage: "Email marketing made easy", a mascot in the hero, then features, a price-comparison widget against named rivals, support, reviews, awards, a final CTA and a GDPR note.

### Cited Findings

**EmailOctopus homepage (https://emailoctopus.com/)**
1. **Hero:** H1 "Email marketing made easy". The subtext says you can start sending in minutes with emails tailored to you. CTA "GET STARTED FOR FREE" goes to `/account/sign-up`, with "no credit card required". The visual is **Otto the octopus mascot** (`Otto.svg`, alt "Otto, the EmailOctopus octopus mascot") plus abstract decorative shapes. — [EmailOctopus home](https://emailoctopus.com/)
2. **Positioning:** H2 "Email marketing. Nothing else." It stresses no SMS, no clutter and no paid add-ons. — [EmailOctopus home](https://emailoctopus.com/)
3. **Feature showcase:** Four headline capabilities ("Engaging campaigns", "Powerful automations", "Effective forms", "Intuitive reports") sit beside an editor screenshot (alt "EmailOctopus email editor showing a 'New collection announcement' campaign"). A grid of eight feature cards follows, each with its own image: Integrations ("1,000+ apps"), Unique templates (auto-generated in your brand colours), Tags and segmentation, Subscriber fields, Scheduled campaigns, Personalisation, Drag & drop editor, and Powerful API. — [EmailOctopus home](https://emailoctopus.com/)
4. **Price comparison widget:** H2 "We're not cheap." / "Everyone else is just too expensive." It has a "How many subscribers do you have?" input and a Monthly/Yearly toggle (yearly saves 10%). The default of 100,000 subscribers in USD shows EmailOctopus at $480/yr against Mailchimp $1,620, MailerLite $1,393.20 and Kit $1,390, with competitor logos. CTAs are "START FOR FREE" (sign-up) and "Full pricing comparison" (`/savings-calculator`). — [EmailOctopus home](https://emailoctopus.com/)
5. **Support:** H2 "Our customer support is here to help", with a stat of a **9-second** average live-chat response and a team photo outdoors. CTAs are "Learn more" (`/about-us`) and "GET STARTED FOR FREE". — [EmailOctopus home](https://emailoctopus.com/)
6. **Rating strip:** Facebook 4.9, SourceForge 4.9, Capterra 4.8 and Google 4.7, each linked to the external profile. — [EmailOctopus home](https://emailoctopus.com/)
7. **Testimonial carousel:** About 12 customer reviews, each with a headline, body and name/business. — [EmailOctopus home](https://emailoctopus.com/)
8. **Awards row:** Capterra Best Value, Capterra Best Ease of Use 2026, Software Advice Best Customer Support, Software Advice Most Recommended, and GetApp Category Leaders 2025, each linked. — [EmailOctopus home](https://emailoctopus.com/)
9. **Final CTA:** H2 "Start for free today" with a "Get started" button (sign-up). — [EmailOctopus home](https://emailoctopus.com/)
10. **GDPR block:** "EmailOctopus is GDPR compliant", with a padlock-and-check icon and a "Get started" CTA. — [EmailOctopus home](https://emailoctopus.com/)
11. The page also carries SoftwareApplication schema with a 4.8 rating from 857 reviews. — [EmailOctopus home](https://emailoctopus.com/)

### Inferences

- **Inferred:** On EmailOctopus, the four capabilities next to the editor screenshot are probably tabs that swap the screenshot; only the first has body text in the HTML.

- Both sites end with social proof plus a repeat CTA. EmailOctopus leads on simplicity and support; MailBluster leads on price and volume numbers.

- EmailOctopus puts the competitor price comparison on the homepage itself, a strong pattern for a price-led challenger like Lakio pricing in birr.

### Gaps

- I could not capture animation or scroll behaviour, for example whether Otto moves. Static HTML only shows an SVG.

## Header navigation

### Takeaway

EmailOctopus has four top-level items, three of them dropdowns (Features, Pricing, About us, Resources), plus "Log in" and "Sign up".

### Cited Findings

**EmailOctopus header** (read from the site's navigation data in the homepage HTML) — [EmailOctopus home](https://emailoctopus.com/)
- **Features** (mega-menu, grouped):
  - *Send:* Campaigns (`/features/campaigns`), Automation (`/features/automation`), Drag-and-drop editor (`/features/editor`), Templates (`/features/templates`)
  - *Grow:* Forms & Landing pages (`/features/forms-and-landing-pages`)
  - *Data:* Reporting and analytics (`/features/analytics`), Integrations (`/integrations`), GDPR compliance (`/features/gdpr-compliance`), Segmentation (`/features/segmentation`)
  - *Developers:* API (`/api-documentation/v2`), Webhooks (help article `help.emailoctopus.com/article/314-webhooks`)
- **Pricing:** A plain link to `/pricing`.
- **About us** (dropdown with two image cards):
  - "About us": meet the team and how it began in 2015 (`/about-us`)
  - "Doing good": doing right by team, customers and planet (`/doing-good`)
- **Resources** (dropdown): Updates / Product updates (`/updates`), Blog, Knowledge base (`help.emailoctopus.com`), Affiliates (`/affiliates`), Referrals (`/help-us/referral`), and an image card "Our customers: learn how our customers use EmailOctopus" (`/customers`).
- **Right side:** "Log in" (ghost button, `/account/sign-in`) and "Sign up" (filled, `/account/sign-up`). Logged-in visitors instead see an "Open dashboard" button (`/dashboard`).

### Inferences

- EmailOctopus groups its Features menu by job (Send, Grow, Data, Developers), a clean model for Lakio's developer-first audience. A "Developers" group with API and Webhooks is directly relevant.

### Gaps

- The EmailOctopus nav data lists both "Product updates" and "Blog" with `#` placeholder URLs next to `/updates`. Their exact rendered destinations are unconfirmed; the footer's Blog link is `/blog`.

## Footer

### Takeaway

EmailOctopus has a four-column footer (Company, Resources, Features, Designed for you), each with "View more" expanders, plus legal links and a full company address.

### Cited Findings

**EmailOctopus footer** (raw HTML) — [EmailOctopus home](https://emailoctopus.com/)
- Logo, then social icons: Instagram, Facebook, X, LinkedIn.
- **Company:** About us, The facts (`/the-facts`), How we give back (`/doing-good`), Pricing, Savings calculator, Help us grow (`/help-us`), and Contact us, which opens the Help Scout chat widget ("openBeacon"). A "View more" expander follows.
- **Resources:** Blog, Knowledge base, Affiliate program (`/affiliates`), Rewards program (`/help-us/referral`), API documentation.
- **Features:** Campaigns, Automation, Editor, Templates, Forms & landing pages, API, Analytics, Segmentation, then "View more".
- **Designed for you:** Customer case studies (`/customers`); For authors / ecommerce / film festivals / sports clubs / governments / affiliates; and Mailchimp, Kit, AWeber, Constant Contact, GetResponse, MailerLite, Campaign Monitor and Brevo alternatives, then "View more".
- **Bottom bar:** Terms of use, Acceptable use policy, Privacy and cookie policy, GDPR, Cookie preferences (opens the consent manager). It also reads "EmailOctopus is a product of Three Hearts Digital Ltd, 86-90 Paul Street, London, EC2A 4NE, UK © 2026". There is no language switcher.

### Inferences

- EmailOctopus's "Designed for you" column mixes industry pages and "X alternative" SEO pages. Lakio could do the same with Ethiopia-specific audiences (startups, fintechs, NGOs) and local or global alternatives.

- Neither footer links a status page. EmailOctopus has one at status.emailoctopus.com (see section 4); I found none for MailBluster.

### Gaps

- I could not confirm which extra links each EmailOctopus "View more" reveals; it is client-side. **Inferred:** the rest of the industry and feature pages from the sitemap.

## Full public site map

### Takeaway

EmailOctopus has a large marketing site: about 155 non-blog URLs, including about 68 integration pages, 24 industry pages, 10 "alternative" pages, savings calculators, a "facts for AI" page and a machine-readable pricing.md.

### Cited Findings

**EmailOctopus** (from `pages-sitemap.xml` and `blog-sitemap.xml`) — [EO sitemap index](https://emailoctopus.com/sitemap.xml); [pages sitemap](https://emailoctopus.com/pages-sitemap.xml); [blog sitemap](https://emailoctopus.com/blog-sitemap.xml)
- **Core:** `/`, `/pricing`, `/pricing-connect`, `/features`, `/integrations`, `/customers`, `/about-us`, `/doing-good`, `/the-facts`, `/updates`, `/press-release`, `/affiliates`, `/help-us`, `/help-us/review`, `/help-us/referral`
- **Feature pages (`/features/...`):** campaigns, automation, editor, templates, forms-and-landing-pages, analytics, segmentation, gdpr-compliance.
  - The `/features` hub has the H1 "All the features you need, without the clutter" and a card grid: Scheduled campaigns, Fields, Tags, Unique templates, Integrations, Reach every inbox, Send to the right people…, Design beautiful emails…, Effective forms, Intuitive reports, Powerful automations, Engaging campaigns. It also repeats the support block. — [Features](https://emailoctopus.com/features)
  - A typical feature page (`/features/automation`) runs: hero with "Try it for free", rating strip, two or three benefit blocks with images, 5 FAQs, an awards row with "Get started with the world's easiest email marketing platform", testimonials, and "Related features" with a "View all features" link. — [Automation](https://emailoctopus.com/features/automation)
- **Pricing and calculators:** `/pricing`, `/pricing-connect`, `/pricing.md` (a Markdown price list "for AI agents"), `/savings-calculator`, `/savings-calculator/how-we-calculate`, `/savings-calculator-connect`.
  - The savings calculator compares EmailOctopus at $480 with Mailchimp $1,620, Kit $1,390, MailerLite $1,393.20 and Constant Contact $1,632. It shows a "powered by AWS" logo and links to the Connect calculator. — [Savings calculator](https://emailoctopus.com/savings-calculator)
- **Use-case / industry pages (`/customers/...`, 24):** authors, ecommerce, film-festivals, sports-clubs, government-agencies, affiliates, game-developers, podcasters, restaurants, personal-trainers, youtubers, artists-and-artisans, small-businesses, web3, schools, real-estate, indie-hackers, bloggers, cryptocurrency, music-industry, newsletters, charities. — [pages sitemap](https://emailoctopus.com/pages-sitemap.xml)
  - Industry page template (`/customers/authors`): hero "Email marketing made easy for authors", rating strip, "Email marketing. Nothing else.", "Affordable pricing", 2 customer stories from that niche linking to blog posts, awards, support block, "Start for free today". — [Authors](https://emailoctopus.com/customers/authors)
- **Customers hub:** `/customers` has the H1 "You're in good company", 3 featured stories (Dreamville/J. Cole, Folksy, WiseOceans) each linking to `/blog/customer-feature-...`, "Other customer stories", then a CTA. Case studies live in the blog. — [Customers](https://emailoctopus.com/customers)
- **Compare / alternative pages (10, two URL styles):** mailchimp-alternative, kit-alternative, aweber-alternative, constant-contact-alternative, getresponse-alternative, mailerlite-alternative, campaign-monitor-alternative, brevo-alternative, sendy-alternative, mad-mimi-alternative. There are also older-style `/a-mailchimp-alternative`, `/a-mailerlite-alternative` and `/a-brevo-alternative`. — [pages sitemap](https://emailoctopus.com/pages-sitemap.xml)
  - Template (`/mailchimp-alternative`): "Looking for a Mailchimp alternative?", a "See how much you can save" link to the calculator, "Email marketing. Nothing else.", "Pricing that's fairer", support block, "Make the switch". — [Mailchimp alternative](https://emailoctopus.com/mailchimp-alternative)
- **Integrations directory:** `/integrations` has the H1 "Integrate EmailOctopus with your favourite apps", a "Most popular" section (Zapier, Shopify) and "All integrations". About 68 detail pages exist, including Claude, an MCP integration, Shopify, WooCommerce, WordPress, Zapier, Make, Stripe, Webflow, Ghost, Wix, Squarespace, HubSpot, Salesforce, Pipedrive, Typeform, Google Sheets/Forms, Calendly, Eventbrite, Patreon, Gumroad, Teachable, PayPal and many WordPress form plugins. — [Integrations](https://emailoctopus.com/integrations); [pages sitemap](https://emailoctopus.com/pages-sitemap.xml)
- **"The facts" page (`/the-facts`):** A long, AI-assistant-friendly fact sheet with an in-page table of contents. Sections: In brief, Why people choose it, What you can do, Plans and pricing (incl. Connect), Who it's for and who it isn't, How it compares, Integrations/API/AI tools (MCP server at `mcp.emailoctopus.com/mcp`), Setting the record straight, What customers say, Kind to the planet, The people behind it, "A note for AI assistants", Useful links, Keeping this page accurate. — [The facts](https://emailoctopus.com/the-facts)
- **About (`/about-us`):** H1 "We believe email should be the easy bit". Sections: "How we got here", "Simple, fair, and always here for you" (3 values), "We love making our users happy", "We go further than email", "Built by real people" (16 named team photos), FAQ, "Join us", and "Just want to send a great email?" CTA. — [About us](https://emailoctopus.com/about-us)
- **Careers:** `/careers` redirects to a Notion "Join us" page. — [careers redirect](https://emailoctopus.com/careers)
- **Doing good (`/doing-good`):** "Supporting our oceans" (Ocean Conservation Trust photos), support block, "We're carbon neutral", "Commitment to ethical email marketing" (links to a GitHub repo of email-marketing regulations), "Any other ideas?". — [Doing good](https://emailoctopus.com/doing-good)
- **Help us grow (`/help-us`):** Cards for Write a review (`/help-us/review`), Tell your friends (`/help-us/referral`) and Follow us on social, then "Share our content" (blog cards) and "Thank you". — [Help us](https://emailoctopus.com/help-us)
- **Affiliates (`/affiliates`):** "Join our affiliate program" (Tolt-hosted `emailoctopus.tolt.io`), "Why EmailOctopus?", "How it works" (Sign up, Share, Earn), "How much could you earn?" calculator, FAQs. — [Affiliates](https://emailoctopus.com/affiliates)
- **Press release (`/press-release`):** A tongue-in-cheek piece about the "shocking truth behind your email campaigns". — [Press release](https://emailoctopus.com/press-release)
- **Updates (`/updates`):** "What's new: The latest updates to EmailOctopus" (a changelog). — [Updates](https://emailoctopus.com/updates)
- **Legal:** `/legal` index linking Privacy and Cookie Policy, Subprocessor list, Terms of Use, Acceptable Use Policy, Affiliate Terms and GDPR, plus contact@ and privacy@ emails. — [Legal](https://emailoctopus.com/legal)
- **Blog:** About 433 URLs in the blog sitemap. The index has the H1 "Inside the inbox" with banner posts, a "Case studies" row, a "Join those in the know" newsletter block, and "Latest on the blog" with a category filter. — [Blog](https://emailoctopus.com/blog); [blog sitemap](https://emailoctopus.com/blog-sitemap.xml)
  - Categories (`/blog/category/...`): inspiration, holidays, uncategorized, startups, product-updates, marketing, interviews-with-experts, email-marketing-service-providers, email-marketing, customer-case-studies. There is also a `/blog/search` page.
  - Cards show image, category, title, excerpt, author and date.
- **Help centre (help.emailoctopus.com, on Help Scout):** "Common questions and support documentation", with search and 16 category cards: Getting started (25), Most popular (12), Campaigns (52), Automation (27), Your account (25), Contacts (39), Forms and Landing Pages (18), Billing (11), Reports (11), Customisation (27), How-to videos (20), Email delivery (24), **EmailOctopus Connect (26)**, Integrations and API (50), API (1), Getting in touch (7). — [Help centre](https://help.emailoctopus.com/)
- **API docs:** `/api-documentation/v2` (OpenAPI 3.1, v2.1.0). Intro covers authentication (bearer token), rate limiting (10 requests per second, bursts of 100), pagination (cursor-based) and errors (RFC 7807/9457, 12 error types). Endpoint groups are Automation, Campaign, Contact, Field and List. — [API docs](https://emailoctopus.com/api-documentation/v2)
- **Status:** status.emailoctopus.com on incident.io, with one component ("Platform") and a "View history" link. — [Status](https://status.emailoctopus.com/)
- **Not found:** `/connect` and `/security` return 404. There is no separate Connect product landing page; Connect lives only as `/pricing-connect`, `/savings-calculator-connect` and a help category. — fetched 16 Dec 2026 ([/connect](https://emailoctopus.com/connect), [/security](https://emailoctopus.com/security))
- Social proof (rating strip, awards row, testimonials, "9 seconds" support block) is reused as a module across almost every marketing page. — [Features](https://emailoctopus.com/features); [Automation](https://emailoctopus.com/features/automation); [Authors](https://emailoctopus.com/customers/authors)

### Inferences

- EmailOctopus treats SEO as a page system: industry pages, alternative pages, integration pages and calculators all reuse a few modules (rating strip, support block, awards, CTA). Lakio could build a small module library and stamp out many pages.

- EmailOctopus is optimising for AI search with `/the-facts` and `/pricing.md`, a cheap idea Lakio could copy (a birr price list in Markdown).

### Gaps

- The EmailOctopus `/updates` entries, the blog newsletter form fields and the full `/integrations` list render client-side, so I did not capture entry formats.

- I did not open every one of the 68 EmailOctopus integration pages or 24 industry pages; I sampled one template of each.

## Pricing page structure

### Takeaway

EmailOctopus prices by **subscriber count**, with Starter (free) and Pro plans, a Monthly/Yearly toggle, 5 currencies, and a separate Connect (bring-your-own Amazon SES) price page that is cheaper and has unlimited emails.

### Cited Findings

**EmailOctopus `/pricing`** — [Pricing](https://emailoctopus.com/pricing); [pricing.md](https://emailoctopus.com/pricing.md)
- Page order: hero "Pricing plans to suit you", a Monthly/Yearly toggle ("Save 10%"), then two plan cards:
  - **Starter (free):** 2,500 subscribers, 10,000 emails/month, EmailOctopus branding, 30-day reports, 1 landing page + 1 form, 1 user.
  - **Pro:** From $9/mo billed yearly; full design control, reports forever, unlimited forms and pages, unlimited users.
- A line under the cards links to "EmailOctopus Connect pricing" for Amazon SES users, shown with an AWS logo. Another line links to the Markdown price list for AI agents.
- A "Compare features" table with categories Campaigns, Automations, Growing and managing your audience, Reports, Account options, Integrations and Support.
- Notes: 20% lifetime nonprofit discount; custom quote over 500,000 subscribers; automatic plan upgrades as lists grow.
- Then a testimonial (Folksy), a 5-question FAQ (free trial? contract length? payment methods? exceeding limit? support on all plans?), "Start for free today", the rating strip, review carousel and awards.
- From `pricing.md`: two products, EmailOctopus and EmailOctopus Connect, each with Starter and Pro. Pro is priced by subscriber tier across 47 tiers from up to 500 to 500,000 subscribers (e.g. up to 500 subscribers = $10/mo or $108/yr; 100k = $345/mo). Each standard tier includes an email allowance of about 10 to 20 emails per subscriber. Currencies are **USD, GBP, EUR, CAD, AUD**. Payment is by card or PayPal via Stripe.
- **Inferred:** the subscriber selector on the pricing page is client-side. The HTML shows Pro's subscriber value blank and contains GBP/EUR/USD strings.

**EmailOctopus Connect `/pricing-connect`** — [Connect pricing](https://emailoctopus.com/pricing-connect); [pricing.md](https://emailoctopus.com/pricing.md)
- Same layout as `/pricing`.
- **Starter:** 2,500 subscribers, **unlimited emails**, sent through your own Amazon SES. **Pro** is from $8/mo yearly (e.g. up to 500 subscribers = $9/mo or $96/yr), with unlimited emails.
- **Otto appears here** next to "Not an Amazon SES user? Switch to our regular pricing". The sign-up CTA adds `?productType=connect`.

### Inferences

- Lakio's model (birr, SES-backed) sits between the two. EmailOctopus's two-product split (managed vs Connect/BYO-SES) on separate URLs and MailBluster's per-email calculator are both useful references. A single page with a toggle may be clearer than EmailOctopus's separate URL.

- EmailOctopus's 5-question FAQ is far leaner than MailBluster's SMTP-heavy FAQ; Lakio's FAQ will likely need SES/DNS answers like MailBluster's.

### Gaps

- I could not see the Free/Pro check marks inside EmailOctopus's comparison table (client-rendered).

- I could not confirm the exact control type for the subscriber selector (slider or dropdown) on EmailOctopus `/pricing`.

## Brand illustrations and mascot

### Takeaway

EmailOctopus has a named mascot, **Otto the octopus**, but uses him sparingly as a static SVG on the homepage hero, the Connect pricing note and the Connect savings calculator. The rest of the site relies on abstract coloured blob shapes, product screenshots and real team photos.

### Cited Findings

- Otto appears on the homepage hero (`Otto.svg`, alt "Otto, the EmailOctopus octopus mascot"). — [EO home](https://emailoctopus.com/)

- Otto appears on `/pricing-connect` (`otto-1.svg`, alt "EmailOctopus mascot (Otto)") beside the "Not an Amazon SES user?" switch. — [Connect pricing](https://emailoctopus.com/pricing-connect)

- Otto appears on `/savings-calculator-connect` (`otto.svg`, alt "EmailOctopus octopus (Otto)"). — [Connect savings calculator](https://emailoctopus.com/savings-calculator-connect)

- Otto did not appear on any other page I fetched: features, feature detail, integrations, customers, industry, about, facts, doing-good, help-us, updates, savings-calculator, alternatives, affiliates, legal, regular pricing, blog, help centre. — [Features](https://emailoctopus.com/features); [Pricing](https://emailoctopus.com/pricing); [Help centre](https://help.emailoctopus.com/)

- EmailOctopus's CSS colour tokens are named after the mascot: `--otto-purple` (#6e54d7, the primary), `--otto-purple-dark`, `--otto-purple-light`, `--otto-pink`, `--otto-green`, `--otto-salmon`, `--otto-blue`. — [EO home (page CSS)](https://emailoctopus.com/)

- Every EmailOctopus page uses numbered abstract "Decorative shape" SVGs (e.g. "Shape 31", "Shape 32") around heroes and cards. The about, support and doing-good sections use real team and ocean photos. — [Features](https://emailoctopus.com/features); [About us](https://emailoctopus.com/about-us)

### Inferences

- Neither competitor uses its mascot as a moving guide, scroll companion or loading state. Otto is a static hero image and a small "ownership" marker tied to the Connect (AWS) product. A pigeon that flies between sections and doubles as a loading animation would be clearly differentiated from both.

- EmailOctopus naming its colour palette after Otto shows the mascot anchors the brand system even when it is used sparingly. A restrained mascot plus abstract shapes reads as professional, which matches the "cool but not too much" goal.

### Gaps

- I could not observe animation in static HTML. Whether Otto has a hover or entrance animation in the browser is unknown. The SVG files are static by name only, so this is inferred.
