- **Status:** snapshot
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** live website research of ten competitors, 16 December 2026

> **Research, not decisions.** This compares ten competitor websites as they were on 16 December 2026 and ends with the research's suggested site for Lakio. That suggestion is input, not a decision: Lakio's own website plan lives in [`docs/product/website.md`](../../../product/website.md). Each competitor's full notes are in its own file; see [the folder guide](README.md).

# Ten rival sites reveal Lakio's blueprint

All ten competitor websites, checked live on 16 December 2026, are built on the same skeleton. Each has a homepage that runs from a hero with two buttons, to proof, to features, to a final sign-up band. Each header has four to six items, always including Pricing, Docs, Log in and a sign-up button. Each footer is a large link directory that ends in legal links. Each site has pricing, docs, a status page and a changelog. The differences are in size and personality. useSend gets by with **three marketing pages** plus docs. Resend runs about **1,100 URLs** and Brevo about **1,940 English URLs**. Most of that bulk is search-engine pages ("vs Mailgun", "send email with Django", free DNS checkers, glossaries) stamped out from one template. Two gaps matter most for Lakio. **None of the ten prices in birr or offers Amharic**: Brevo's 17 currencies, EmailOctopus's five and Mailgun's three all leave out ETB. And **none has an animated mascot**: EmailOctopus's octopus Otto is a still image on three pages, and MailBluster's mascot appears on one page. My recommendation is to launch Lakio with **about 15 pages**: home, pricing, docs, a "why Lakio on Amazon SES" page, about, contact, status, changelog, security, and the legal set. Use a five-item header and a four-column footer. Then grow toward 60+ pages as v2 and v3 features ship. The pigeon should perch on six homepage "landing spots" that follow an email's journey from sending to delivered. That gives the mascot a job, so it doesn't feel like decoration.

## How to read this report, and the words that need explaining

The findings come from five sets of research notes. Researchers fetched each site's live pages, opened the header dropdowns in a real browser, and read each site's sitemap (the machine-readable list of every page a site publishes). Headlines below are **paraphrased**, not quoted. Follow the source links to see the exact wording. Animation was not captured anywhere (only page text and still screenshots), so this report doesn't say how competitors move things on scroll. A few smaller items were inferred rather than seen, and those are marked.

| Term | Plain meaning |
| :--- | :--- |
| **Hero** | The first screen of a page: big headline, one or two buttons, a picture. |
| **CTA (call to action)** | A button asking the visitor to do something: "Start for free", "Read the docs", "Book a demo". |
| **Mega-menu / dropdown** | A header item that opens a panel of links when clicked. |
| **Logo wall / social proof** | A row of customer logos, reviews or tweets that says "others trust us". |
| **SEO pages** | Pages written mainly so Google (and now AI assistants) send visitors: "X vs Y", "best X alternatives", "how to send email with Django". |
| **Changelog** | A dated public list of what the product team shipped. |
| **Status page** | A separate small site showing whether the service is up right now, usually on a `status.` subdomain. |
| **llms.txt / pricing.md** | Plain-text files written for AI assistants (ChatGPT, Claude) so they describe the product and its prices correctly. |
| **MCP** | A standard plug that lets AI coding agents (Claude Code, Cursor) operate a product directly. |
| **DPA / AUP** | Data Processing Agreement (a privacy contract for business customers) and Acceptable Use Policy (the rules on what may not be sent). |
| **Rive** | An animation tool whose characters react to inputs such as scroll position or loading state. Lakio plans to use it for the pigeon. |

The ten sites fall into three sizes. That matters because Lakio should launch near the small end and grow toward the middle, not copy the giants.

| Site | Size | Approx. public pages | Header items | Footer columns | Mascot |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **useSend** | Tiny | 3 marketing pages + docs ([usesend.com](https://usesend.com)) | 4 | 3 | None |
| **Plunk** | Small, SEO-heavy | 79 ([sitemap](https://www.useplunk.com/sitemap-0.xml)) | 4 | 7 | None |
| **MailBluster** | Small site, big help centre | ~30 marketing + 394 help articles + 125 templates ([sitemap](https://mailbluster.com/sitemap.xml)) | 4 | 3 groups | One-page mascot |
| **EmailOctopus** | Medium | ~155 non-blog + ~433 blog ([sitemap](https://emailoctopus.com/sitemap.xml)) | 4 | 4 | **Otto**, static |
| **Loops** | Medium | 303 ([sitemap](https://loops.so/sitemap.xml)) | 5 | 4 | None |
| **Postmark** | Large | 959 ([sitemap](https://postmarkapp.com/sitemap.xml)) | 5 | 8 | None (hand-drawn illustrations) |
| **Resend** | Large | ~1,100 ([sitemap](https://resend.com/sitemap.xml)) | 7 | 5 | None |
| **Mailgun** | Very large, 5 languages | 31 sub-sitemaps ([index](https://www.mailgun.com/sitemap_index.xml)) | 5 + utility bar | 3 + legal bar | None |
| **Brevo** | Very large, 6 languages | ~1,940 English ([sitemap](https://www.brevo.com/sitemap_en.xml)) | 5 | 5 | None |
| **SendGrid** | Folded into Twilio | ~30 email pages inside Twilio's ~9,800 ([hub](https://www.twilio.com/en-us/sendgrid)) | Twilio's 5 + utility bar | 4 (Twilio's) | None |

## Competitor by competitor: what each site contains, header to footer

Each profile below gives the homepage section order (purpose, paraphrased headline, buttons), every header item and dropdown entry, every footer column and link, the public site map, and a one-line summary of the pricing page.

### Resend: a large developer brand with culture pages and AI-agent pages

Resend's homepage is a long, dark product tour. It moves from developer tools to the AI story, then marketing tools, then deliverability, then proof ([resend.com](https://resend.com)).

| # | Section (purpose) | Paraphrased headline | Buttons / interaction |
| :--- | :--- | :--- | :--- |
| 1 | Hero | Email built for developers, reaching humans instead of spam | Get started; "Setup prompt" (inferred to copy an AI-agent prompt). 3D cube visual |
| 2 | Logo wall | Trusted by companies of all sizes (12 logos, e.g. Warner Bros, Supabase) | Links to Enterprise |
| 3 | Integrate | Simple interface, SDKs for your language | Code editor with 13 language tabs and 9 framework tabs |
| 4 | Developer experience | Built by a team of engineers | Interactive "Send" button that prints fake success responses |
| 5 | Test mode | Simulate events without emailing real people | Learn more (docs) |
| 6 | Webhooks | Real-time events | Learn more (docs) |
| 7 | AI / MCP | Control email from your AI agent | Connect your agent; links to Claude Code, Cursor, Codex and others |
| 8 | Editor | Write with a visual editor | Product mock |
| 9 | Contacts & analytics | Go beyond editing | Links to Audiences and Broadcasts |
| 10 | React Email | Build emails in React | Get started; Check the docs |
| 11 | Deliverability grid | Reach humans, not spam folders (9 tiles) | Jargon words act as tooltip buttons (inferred) |
| 12 | Single big quote | Vercel CEO quote | Send with Next.js |
| 13 | Dashboard showcase | Everything in your control (3 tabs) | — |
| 14 | Testimonials | 10 quote cards in a scrolling marquee | — |
| 15 | Final CTA | Email reimagined, available today | Get started |

The **header** has seven items ([resend.com](https://resend.com)):

| Item | What's inside |
| :--- | :--- |
| Features ▾ | Email API, SMTP, Inbound, Audiences, Broadcasts, Automations, Templates, CLI, Webhooks, Dedicated IPs, plus cards for Inbox, Transactional emails, Marketing emails |
| Company ▾ | About, Blog, Careers, Customers, Humans (staff directory), Handbook, Philosophy |
| Enterprise ▾ | Talk to sales, Customers, Security, SOC 2, GDPR, featured "next billion emails" card |
| Help ▾ | Support, Status, Migrate, Knowledge base |
| Docs ▾ | Getting started, API reference, Integrations, Changelog, SDKs, plus 16 framework icons |
| AI ▾ | Cursor, Claude, Claude Code, Codex, GitHub Copilot, Gemini, v0, Bolt, Lovable, Replit, Agents, MCP, Skills |
| Pricing | Plain link |
| Right side | Log in; Get started. No GitHub button, no theme toggle |

The **footer** has a left block with the logo, a San Francisco postal address, X, GitHub, LinkedIn and YouTube icons, and a live status dot. Then five columns: **Features** (Automations, Audiences, Broadcasts, Inbound, Inboxes, Templates, Webhooks, Dedicated IPs); **Resources** (Changelog, Pricing, Enterprise, Security, SOC 2, GDPR, Brand); **Company** (About, Blog, Careers, Clubs, Customers, Humans, Philosophy); **Help** (Support, Status, Migrate, Knowledge base, Legal policies); and **Community** (Events, Insiders, Open source, Wallpapers). Privacy and terms are reached only through "Legal policies" ([resend.com](https://resend.com)).

The **site map** has twelve sitemap groups: blog 192, changelog 119, docs 431, customers 48, handbook 65, humans 63, guides 13, legal 7, migrate 5, security 3, clubs 6, and 136 "other" pages ([sitemap](https://resend.com/sitemap.xml)). The "other" pages are 11 feature pages, 3 product pages, about 38 framework pages (`/nextjs`, `/django`, `/laravel`…), about 23 AI-tool pages (`/cursor`, `/claude-code`…), `/enterprise`, `/pricing` with a machine-readable `/pricing.md`, migration guides from SendGrid, Mailgun, Postmark, Customer.io and Mailchimp (instead of "vs" pages), security and legal sets, a support page with photos of the support team, culture pages (clubs, events, their own conference, launch weeks, an ambassador programme, wallpapers, open source, brand kit), a nonprofit discount, and about 14 startup-investor perk pages ([other sitemap](https://resend.com/other/sitemap.xml); [migrate](https://resend.com/migrate); [support](https://resend.com/support)). **Pricing** has a Transactional/Marketing toggle, a volume selector, four cards (Free, Pro $20, Scale $90, Enterprise), pay-as-you-go blocks, add-ons, a six-group comparison table, a 13-question FAQ and testimonials ([pricing](https://resend.com/pricing)).

### useSend: the minimum viable site, one page plus docs

useSend shows how little a credible email platform needs at launch ([usesend.com](https://usesend.com)).

| # | Section | Paraphrased headline | Buttons |
| :--- | :--- | :--- | :--- |
| 1 | Hero | The open-source email platform for everyone; pay for sends, not stored contacts | Get started; GitHub (live star count, 4.9K). Mono line: open source, self-host free, $10/mo cloud |
| 2 | Sponsors | Proudly sponsored by (tiers) | Outbound links |
| 3 | Product image | Dashboard screenshot (light and dark versions) | — |
| 4 | Testimonials | Builders and open-source teams love it (5 tweet-style quotes) | — |
| 5 | Features | Analytics, editor, contacts, suppression list, SMTP relay | — |
| 6 | Developers | Typed SDKs, simple APIs (4 language tabs) | Read the docs |
| 7 | Pricing (in-page) | Self-host $0 vs Cloud $10/mo, plus a two-slider cost calculator | Self-hosting guide; Get started |
| 8 | About | Runs on Amazon SES like most email products; bootstrapped | Sponsor link |

The **header** has four links and no dropdowns: Pricing (jumps down the same page), Docs, GitHub, Get started. It is sticky (stays on screen while scrolling), and there is no separate Sign in link. The **footer** has three columns: **Product** (Dashboard, GitHub, Docs), **Contact** (Email, X, LinkedIn, Discord, Bluesky) and **Company** (Privacy, Terms), plus a live status badge and copyright. The **site map** is `/`, `/privacy`, `/terms`, a docs site with quickstarts, self-hosting, guides and API reference, a docs changelog, an `llms.txt` file, a status page and the GitHub repository. `/pricing`, `/blog` and `/about` all return "not found" ([usesend.com](https://usesend.com); [docs](https://docs.usesend.com/introduction)). Notably, useSend **openly says it runs on Amazon SES**, the same foundation as Lakio.

### Plunk: an indie, open-source site that is mostly search pages

*Structure only. Lakio must never copy Plunk's code, text or assets (AGPL licence).*

Plunk's homepage is light and minimal. Instead of screenshots it uses small drawn interface cards ([useplunk.com](https://www.useplunk.com/)).

| # | Section | Paraphrased headline | Buttons |
| :--- | :--- | :--- | :--- |
| 1 | Hero | An open-source email platform; transactional, campaigns and workflows on one contact list | Start for free; Read the docs. Floating mini status cards |
| 2 | Logo strip | Built into products at (6 logos) | — |
| 3 | Three value cards | Easy to start, serious at scale: 5-minute setup, pay per email not per contact, no lock-in | GitHub link |
| 4 | Features bento | Everything you need, nothing you don't (workflows, segments + 6 small cards) | Links to each feature page |
| 5 | One contact timeline | One contact, complete history | — |
| 6 | AI agent | Your agent can run your email (with approval before sending) | Explore the MCP server |
| 7 | Replace your stack | Cards for 5 rivals, each "vs" | All comparisons |
| 8 | Pricing teaser | Simple per-email price with a bar chart against 3 rivals | Start for free; Pricing details |
| 9 | Testimonials | 6 named founders | — |
| 10 | FAQ | 5 questions | — |
| 11 | Final CTA | Start sending in 5 minutes | Start for free; Read the docs |

The **header** has **Features ▾** (transactional email, scheduling and throttling, campaigns, workflows, segments, email editor, inbound email, SMTP, MCP server, and a "See what shipped recently → Changelog" bar), **By humans** (founder page), **Pricing**, and **Docs**. On the right are a GitHub stars badge ("5k"), Sign in, and Start for free. The **footer** has seven columns: **Product** (Pricing, Amazon SES dashboard, EU hosting & GDPR, Open source, Changelog, Documentation, Guides, Tools, Made by humans); **Checkers** (SPF, DMARC, DKIM); **Features** (9); **Compare** (all comparisons + 6 "vs"); **Community** (Discord, GitHub, Status); **Legal** (Privacy, Terms, DPA); **Guides** (7 deliverability explainers). Below that sit the copyright and a link to a Markdown copy of the page for AI readers ([useplunk.com](https://www.useplunk.com/)).

The **site map** has 79 URLs: home, 9 feature pages, 3 positioning pages (an "Amazon SES dashboard" page, an EU page and an open-source page), pricing, 16 "vs" pages, 8 "alternatives" pages (including an honest "alternatives to Plunk" page), 17 guides, 9 "send email with {framework}" pages, 9 free tools, changelog, a founder page and three legal pages. It has **no blog, customers, careers, templates or security page** ([sitemap](https://www.useplunk.com/sitemap-0.xml); [vs hub](https://www.useplunk.com/vs); [aws-ses](https://www.useplunk.com/aws-ses)). **Pricing** is two cards (Free and pay-as-you-go per email, with a monthly spend cap), an "every feature, every plan" list and a self-host block. There is no FAQ ([pricing](https://www.useplunk.com/pricing)).

### Loops: an AI-agent-first hero and big content libraries

Loops targets SaaS marketing teams. The site is darker and more premium ([loops.so](https://loops.so/)).

| # | Section | Paraphrased headline | Buttons |
| :--- | :--- | :--- | :--- |
| 1 | Hero | One platform for every email (marketing, product, transactional), from early startup to public company | Start for free; Book a demo. Logos with "customer since" dates |
| 2 | Interactive agent demo | Tabs for Claude, ChatGPT, Codex and Terminal show an agent building a workflow | Use in Claude; MCP setup |
| 3 | Workflows | Lifecycle workflows that run themselves | "Learn" links into docs |
| 4 | Design | Design every email from one theme | Learn links |
| 5 | Marketing in sync | Goals, churn and segments | Learn links |
| 6 | Engineering | An easy yes from engineering (code sample, npm count) | View on npm |
| 7 | Share with engineering | A pre-written pitch email the marketer can copy or send to their developer | Copy; Email |
| 8 | Integrations | Works with tools you already use (11 logos) | View all |
| 9 | Reputation protection | Built-in protection for sender reputation | Learn links, DNS checker |
| 10 | Results | 3 stat cards linked to case studies | Read the story |
| 11 | Final CTA | Start sending better email today | Start for free; Book a demo |

The **header** has **Product ▾** (use cases: product, marketing and transactional email, email for agents; features: workflows, deliverability, goals, email editor, email API), **Guides ▾** (best practices, 6 integrations, 6 SDKs, each with "View all" into the docs), **Customers**, **Pricing**, **Docs**, then Log in and Start for free ([loops.so](https://loops.so/)). The **footer** has four columns: **Company** (Customers, About, Careers, Credits), **Product** (Pricing, Docs, llms.txt, Templates, Examples, Compare), **Resources** (Changelog, Resources, Free tools, Agents, Migrate, Agent setup) and **Connect** (Email, LinkedIn, X, YouTube). The bottom bar holds the legal entity name, Privacy, Terms, a SOC 2 trust portal, DPA, DPF, an agent feedback address and a live status pill. The **site map** has 303 URLs: 8 product pages, pricing, 11 agent pages, 9 compare pages (each with an honest "when the rival fits better" section), 8 customer pages, 20 integrations, about 38 templates, 17 examples, 10 free tools, 37 resources (where `/blog` now redirects), a 79-term glossary, 48 changelog entries, a small engineering blog, about, careers, credits, a free-for-open-source page, a "powered-by" page for people who click the footer of free-plan emails, an `/ai-info` fact page for AI assistants, and legal ([sitemap](https://loops.so/sitemap.xml); [compare/sendgrid](https://loops.so/compare/sendgrid); [powered-by](https://loops.so/powered-by)). **Pricing** has three plans priced by subscribed contacts, with a slider across the cards, a grouped comparison table, an 8-question FAQ and demo booking ([pricing](https://loops.so/pricing)).

### EmailOctopus: the only real mascot, used sparingly

EmailOctopus sells simple, cheap newsletter marketing and, unusually, a cheaper **"Connect" product for customers who bring their own Amazon SES** ([emailoctopus.com](https://emailoctopus.com/); [pricing-connect](https://emailoctopus.com/pricing-connect)).

| # | Section | Paraphrased headline | Buttons |
| :--- | :--- | :--- | :--- |
| 1 | Hero | Email marketing made easy | Get started for free (no card). **Otto the octopus** illustration |
| 2 | Positioning | Email marketing and nothing else, no add-ons | — |
| 3 | Features | 4 capability tabs beside an editor screenshot, then 8 feature cards | — |
| 4 | Price comparison widget | We're not cheap; everyone else is too expensive. Subscriber input, monthly/yearly toggle, prices vs Mailchimp, MailerLite, Kit | Start for free; Full pricing comparison |
| 5 | Support | Live-chat reply in about **9 seconds**, team photo | Learn more; Get started |
| 6 | Rating strip | Facebook, SourceForge, Capterra, Google scores | — |
| 7 | Testimonials | ~12 review cards | — |
| 8 | Awards | 5 review-site awards | — |
| 9 | Final CTA | Start for free today | Get started |
| 10 | GDPR note | GDPR compliant | Get started |

The **header** has **Features ▾**, grouped by job: Send (campaigns, automation, editor, templates), Grow (forms and landing pages), Data (analytics, integrations, GDPR, segmentation) and Developers (API, webhooks). Then **Pricing**, **About us ▾** (About us, Doing good), and **Resources ▾** (updates, blog, knowledge base, affiliates, referrals, a customers card). On the right: Log in and Sign up, which becomes "Open dashboard" for logged-in visitors. The **footer** has four columns: **Company** (About, The facts, How we give back, Pricing, Savings calculator, Help us grow, Contact us), **Resources** (Blog, Knowledge base, Affiliate program, Rewards, API docs), **Features** (8 + view more) and **Designed for you** (case studies, 6 industry pages, 8 "X alternative" pages). The bottom bar has Terms, Acceptable use, Privacy and cookies, GDPR, cookie preferences, and a full London company address ([emailoctopus.com](https://emailoctopus.com/)). The **site map** includes 8 feature pages, pricing and Connect pricing, `/pricing.md`, savings calculators, 24 industry pages (authors, schools, charities…), 10 alternative pages, about 68 integration pages, a long AI-friendly fact sheet (`/the-facts`), about, doing good, help us grow, affiliates, a tongue-in-cheek press release, updates, legal, a 433-post blog, a Help Scout knowledge base, API docs and a status page ([pages sitemap](https://emailoctopus.com/pages-sitemap.xml); [the-facts](https://emailoctopus.com/the-facts)). **Pricing** is priced by subscribers, with Starter and Pro plans, a monthly/yearly toggle, five currencies (USD, GBP, EUR, CAD, AUD), a comparison table and a 5-question FAQ ([pricing](https://emailoctopus.com/pricing); [pricing.md](https://emailoctopus.com/pricing.md)).

Otto appears on **only three pages**: the homepage hero, Connect pricing, and the Connect savings calculator. Everywhere else the site uses abstract shapes and team photos. Even so, the site's colour palette is named after him in the code (`--otto-purple` and similar), so the mascot anchors the whole brand system ([emailoctopus.com](https://emailoctopus.com/)).

### MailBluster: cheap bulk email on your own SES, with a help centre as its real asset

MailBluster's homepage is busier and promotion-led ([mailbluster.com](https://mailbluster.com/)).

| # | Section | Paraphrased headline | Buttons |
| :--- | :--- | :--- | :--- |
| 0 | Promo bars | Black Friday discount; "SMTP released" announcement | Get discount |
| 1 | Hero | Send bulk emails at the lowest cost | Sign up free; Schedule a demo |
| 2 | Logo wall | Trusted by ~59,659 businesses | — |
| 3 | Intro | Powerful, simple, affordable | — |
| 4 | Feature list | 7 features with "More details" (segmentation, A/B, templates, tracking, editor, double opt-in, multi-SMTP) | — |
| 5 | More to love | 10 unlinked bullets | — |
| 6 | Fun facts | 1.76 billion emails sent, 14.9M subscribers, 10,000 customers | — |
| 7 | Testimonials | 6 reviewer cards | — |
| 8 | Pricing CTA | Send more, spend less | View pricing; 14-day trial |
| 9 | Awards | Trophy wall | Browse all awards |

The **header** has **Features** (jumps to a homepage section), **Pricing**, **Resources ▾** (Blog, Help, API doc, Public roadmap, Templates) and **Integration ▾** (logo tiles that mostly point to blog how-to posts rather than a real directory). On the right: Sign in and Try it free. The **footer** has a collapsible **Comparisons** group (5 "vs" blog posts), an unlabelled **Company** group (About, Contact, Blog, Branding, Write for us, Affiliate program) and an unlabelled **Legal** group (Terms, Privacy, Cookies, Acceptable use, Data processing terms, Vulnerability disclosure), plus socials and copyright. There is **no status link**, and `status.mailbluster.com` did not respond ([mailbluster.com](https://mailbluster.com/)). The **site map** has about 30 marketing pages (including awards, branding, deals and sale pages, a public roadmap, demo booking, affiliates and write-for-us), 6 feature pages, including a "bring your own SMTP" page listing Amazon SES, Postmark, Mailgun and SMTP2GO, a gallery of 125 templates in about 70 categories, and a **394-article help centre heavy on Amazon SES set-up topics** (leaving the SES sandbox, domain verification) ([help](https://mailbluster.com/help); [smtp-service](https://mailbluster.com/features/smtp-service)). **Pricing** offers bring-your-own-SMTP plans at a flat fee plus $0.60 per 1,000 emails, a managed plan, a cost calculator and a 9-question FAQ ([pricing](https://mailbluster.com/pricing)).

### Postmark: developer trust through transparency and hand-drawn charm

Postmark (owned by ActiveCampaign) is the closest model for a developer-first transactional product ([postmarkapp.com](https://postmarkapp.com/)).

| # | Section | Paraphrased headline | Buttons |
| :--- | :--- | :--- | :--- |
| 1 | Announcement bar | Teach AI coding agents to send with Postmark | Learn more |
| 2 | Hero over a "lovewall" | The email delivery service developers genuinely like, over 9 real customer tweets (several mocking rivals) | Start free trial; API documentation |
| 3 | Logo strip | Billions of emails delivered since 2010 (18 logos) | — |
| 4 | Code sample | Start sending in minutes (7 language tabs) | More libraries |
| 5 | Switching picker | "I'm switching from…" dropdown (6 rivals) | Opens the matching migration guide |
| 6 | Reason 1 (illustrated) | Great deliverability without paying for a dedicated IP; every sender is vetted | Learn more |
| 7 | Reason 2 (illustrated) | Promotional and transactional email never mix | Message Streams page |
| 8 | Reason 3 (illustrated) | Great support as standard, live **95% happiness** widget | — |
| 9 | Logo banner | Links to customers | — |
| 10 | Feature grid | 12 features | — |
| 11 | Final CTA | Ready to get started? | Try free, no credit card |

The **header** has **Why Postmark?**, **Product ▾** (three columns: Features, with 10 items; "Postmark For" agencies, enterprise, startups, bootstrapped startups and side projects; and "Postmark vs." SendGrid, Mailgun, Amazon SES, SparkPost, Mandrill and Resend), **Pricing**, **Resources ▾** (Blog, API docs, Getting started, Email guides, Email comic, Webinars, Videos, Podcast, Labs, DMARC Digests, Glossary) and **Help ▾** (Support centre, Contact support, Talk to sales, Status). On the right: Log in and Start free trial ([postmarkapp.com](https://postmarkapp.com/)). The **footer** has eight groups: **Product** (Pricing, Customers, Reviews, Dedicated IPs, Referral programme, Latest updates), **Community** (Discord, X, LinkedIn, YouTube), **Features** (14), **Postmark For** (6), **Postmark vs.** (6), **Resources** (14, including API Explorer, Migration guides, Newsletter), **Help** (4) and a parent-company cross-sell column. The bottom bar has privacy, terms, EU data protection, cookie policy and cookie settings. The **site map** has 959 URLs: about 25 product pages, 5 audience pages, a developers landing with 8 language pages, 7 compare pages and 6 migration guides, 22 integration pages, on-site developer docs, a 244-article support centre, 33 guides, a glossary, 31 customer stories plus a reviews page, a 313-post blog, webinars, videos, podcast, a **six-chapter email comic** ("Postmark Express"), a 116-entry changelog, a Labs page of free tools and open-source projects, sales and contact pages, and a legal and trust set. There is no About or Careers page; those sit with ActiveCampaign ([sitemap](https://postmarkapp.com/sitemap.xml); [labs](https://postmarkapp.com/labs); [updates](https://postmarkapp.com/updates)). **Pricing** has a volume slider, four cards (Pro marked "Most Popular"), a hidden high-volume sales form, a five-group comparison table, three add-ons, testimonials and a 10-question FAQ. The FAQ admits there are no annual plans and offers a bootstrapped-startup credit ([pricing](https://postmarkapp.com/pricing)).

### Mailgun: an enterprise, multi-product, multi-language site

Mailgun (part of Sinch) sells to large companies, and its homepage has **no code sample** ([mailgun.com](https://www.mailgun.com/)).

| # | Section | Paraphrased headline | Buttons |
| :--- | :--- | :--- | :--- |
| 1 | Utility bar + announcement | Cursor plugin banner | — |
| 2 | Hero (dark) | Transactional email delivery service and API for developers, shared with marketers | Get started for free; Schedule a demo |
| 3 | Logo strip | 150,000+ businesses, 8 of the 10 largest tech companies | — |
| 4 | Product cards | Send, Optimize, Validate, Inspect | — |
| 5–8 | One row per product | Send with assurance / Optimize / Validate / Preview | Explore pricing or Talk to sales; Key features |
| 9 | Stats | 21% fewer bounces, 65% higher opens, 100% more clicks | — |
| 10 | Analyst study | Forrester TEI study | Download; Customer stories |
| 11 | Testimonial | Omnisend | Read the story |
| 12 | Sign-up band | Let's get sending (100 emails/day free) | Sign up for free |

Mailgun runs **two header bars**. The thin top bar holds Search, sister brands (Mailjet, Email on Acid), About (Company, Partners, Careers), Blog, Help (Contact support, Help centre, Documentation, SDKs, Status, Security portal) and a **language switcher** (English, French, German, Spanish, Portuguese). The main bar holds **Pricing**, **Products ▾** (4 products with one-line descriptions), **Developers ▾** (API docs, migration guides, SDKs, integrations, developer blog, developer hub), **Solutions ▾** (4 industries, 5 use cases, 6 features, an Enterprise card) and **Resources ▾** (10 items plus Docs, Release notes and Email Impact Report cards). On the right are Log in, Start for free and **Contact sales** ([mailgun.com](https://www.mailgun.com/)). The **footer** has a newsletter sign-up, socials and ISO, CSA and GDPR badges, then **Platform** (8), **Resources** (10, including Send feedback and Become a partner) and **Company** (8, including an `/ai-info/` page). The bottom bar includes **"Report Spam"**, a cookie notice, GDPR, **Acceptable Use Policy**, terms, privacy and DPA. The **site map** includes 24 feature pages, 16 solution pages, 5 industries, an enterprise section, 24 compare pages plus older comparisons, migration guides, a developer hub, a separate docs subdomain, 25 integrations, a filterable resources library, research reports, 27 case studies, 48 videos, 45 podcasts, a 115-term glossary, 82 release notes, about 506 blog posts, 25 paid-advert landing pages, about and partner pages, and a legal set with SLA and HIPAA pages ([sitemap index](https://www.mailgun.com/sitemap_index.xml); [developers](https://www.mailgun.com/developers/)). **Pricing** has product tabs, a volume slider, a **USD/EUR/GBP currency switch**, four plans with overage prices printed on each card, a four-group table, an Enterprise block and an FAQ ([pricing](https://www.mailgun.com/pricing/)).

### SendGrid: no longer a standalone site

SendGrid's own domain now **redirects to a thin hub page on Twilio.com**. That page playfully announces that SendGrid now lives on Twilio's site, offers two product cards (Email API, Marketing Campaigns), a six-card resources grid (docs, help centre, partners, blog, resource centre, status) and Twilio's footer. It has no testimonials, logos or stats ([Twilio SendGrid hub](https://www.twilio.com/en-us/sendgrid)). The Email API product page is the de facto developer homepage. In order: a dark hero (205+ billion emails a month), a how-it-works diagram, tabbed use cases with customer stories, 9 feature tiles, a "how we stack up" link, an integrate-in-minutes section, partners, a deliverability guide, a stats band (99.99% uptime, 1.9-second median delivery), a free-trial band, an 11-question FAQ and an AI "product recommender" pop-up ([Email API](https://www.twilio.com/en-us/products/email-api)). The **header** is Twilio's: a utility bar with language, support and a three-way login, then mega-menus for Products, Solutions, Why Twilio, Resources and Pricing (email is one item among about 30). On the right are Contact sales and Start for free. Product pages add a sticky sub-menu. The **footer** is Twilio's four columns (Considering Twilio?, Products and Features, Use Cases, Developers), a legal row that includes an `llms.txt` link, and an unusual **"Get an AI summary" row** that opens ChatGPT, Gemini or Claude with this page pre-loaded ([hub](https://www.twilio.com/en-us/sendgrid)). The email slice of the **site map** covers product and feature pages, two pricing pages, a compare matrix and "vs" landing pages, a developer hub, docs on twilio.com, a resource centre, product-tour demos, changelog entries, a separate help centre and a shared Twilio status page ([compare](https://www.twilio.com/en-us/sendgrid/email-api/compare); [docs](https://www.twilio.com/docs/sendgrid)). **Pricing** has an 8-step volume slider, four cards, a full feature table with jump tabs, a downloadable PDF and a 6-question FAQ, in USD only ([Email API pricing](https://www.twilio.com/en-us/products/email-api/pricing)).

### Brevo: an all-in-one marketing suite with the strongest localisation

Brevo (formerly Sendinblue) runs a conventional big-SaaS homepage aimed at marketers first ([brevo.com](https://www.brevo.com/)).

| # | Section | Paraphrased headline | Buttons |
| :--- | :--- | :--- | :--- |
| 1 | Hero | Turn every [email / SMS / order / interaction] into a lifetime customer (rotating word) | Sign up free. G2 4.5 rating |
| 2 | Logo wall | 600,000+ customers | — |
| 3 | Three value blocks | Multichannel, all-in-one, AI-first | Learn more; Sign up free |
| 4 | Channel carousel | 11 channel cards (email, SMS, WhatsApp, push…) | — |
| 5 | AI section | Four AI agent cards | Discover Aura AI |
| 6 | Audience tabs | Small business / Enterprise / **Developers** | — |
| 7 | Awards | 6 badges | — |
| 8 | Case studies | 3 cards, each with one big metric | — |
| 9 | Integrations strip | 150+ tools, scrolling logos | See integrations |
| 10 | Final CTA | Ready to grow? | Sign up free; Get a demo |

The **header** has **Platform ▾** (6 capabilities, 8 channels, Enterprise and product-update cards, 10 integration logos), **Developers ▾** (AI: MCP, Agents, Skills; Connect: 11 AI coding tools; Docs: developer hub, API quickstart, SDKs, CLI, webhooks, events API), **Why Brevo? ▾** (4 solutions, 5 trust pages, 4 comparisons), **Resources ▾** (Learn, Community, Brevo help) and **Pricing**. On the right are a **globe language switcher** (6 languages), Log in, Sign up free and Get a demo ([brevo.com](https://www.brevo.com/)). The **footer** has five columns: **Product** (11), **Compare** (10 SEO links), **Resources** (10, including platform status and "Migrate from Mailchimp"), **Partners** (6) and **Company** (9, including B Corp, carbon footprint, non-profits and "Facts about Brevo"). The bottom bar has cookie settings, Acceptable Use Policy, privacy, terms, legal notice and responsible disclosure. A cookie consent banner appears on the first visit. The **site map** (about 1,940 English URLs) includes 9 product pages, about 27 features, solutions, pricing with a full-features page and per-plan pages, about 63 AI and developer pages (including "send email with Django / Laravel / Node" recipes and "migrate from Mailgun, Postmark or Amazon SES"), about 18 single-rival compare pages and 14 category SEO pages, about 347 integrations, about 128 resources, about 507 blog posts, a 101-term glossary, 12 free tools and calculators, about 84 success stories, about 164 release notes, partner and affiliate pages, company, careers, press and legal ([sitemap](https://www.brevo.com/sitemap_en.xml); [tools](https://www.brevo.com/tools/); [send with Django](https://www.brevo.com/ai/send-email-with-django/)). **Pricing** has a free banner, a monthly/yearly toggle, a **currency dropdown backed by 17 currencies**, four cards, a "customise your plan" calculator, social proof, an FAQ and a link to a Markdown price list "for LLM agents" ([pricing](https://www.brevo.com/pricing/); [pricing.md](https://brevo.com/pricing.md)).

## Every site shares one skeleton; the giants just stamp out more pages

Put side by side, the ten homepages tell the same eight-beat story with different emphasis. **Promise, then proof, then show the product, then show the code, then prove trust, then price, then answer doubts, then ask again.** Every homepage opens with a hero carrying one main button (sign up) and one second button (docs, or "book a demo" for sales-led companies like Loops, Mailgun, MailBluster and Brevo). Almost every one follows the hero with proof: logos, tweets, sponsors or ratings. Every one shows features, and nearly every one ends with a repeat sign-up band. The developer-first sites (Resend, useSend, Postmark, Loops) put a **tabbed code sample** on the homepage, and Postmark and Resend make it interactive. The marketer-first sites (EmailOctopus, MailBluster, Brevo) swap code for screenshots and review badges. Four sites (useSend, Plunk, EmailOctopus, MailBluster) put **prices on the homepage itself**, which is the pattern of price-led challengers, and Lakio is one. AI agents have moved onto the homepage at six of the ten (Resend, Plunk, Loops, Postmark, Mailgun, Brevo), so by December 2026 "works with your AI coding tool" is a common message, not a differentiator.

Headers are remarkably consistent. A focused product uses **four or five top-level items**. Pricing and Docs always appear, a Product or Features dropdown is near-universal, and the right side always pairs a quiet Log in with a filled sign-up button. Only the sales-led sites add "Contact sales" or "Get a demo". Footers are where the bulk goes: they act as an internal-link hub for search engines, repeating every feature and every comparison page. Every one ends with a legal bar.

| Element | How many of 10 have it | Who doesn't |
| :--- | :--- | :--- |
| Docs | 10 | — |
| Privacy + Terms pages | 10 | — |
| Dedicated pricing page | 9 | useSend (homepage section only) |
| Status page | 9 | MailBluster (none found) |
| Changelog / product updates | 9 | MailBluster (public roadmap instead) |
| Pricing slider or calculator | 9 | Plunk |
| AI-assistant material (llms.txt, Markdown copies, AI fact pages, MCP pages) | 9 | MailBluster |
| Comparison ("vs") or migration pages | 9 | useSend (only a line in its docs) |
| About / founder page | 8 | useSend (a homepage section), Postmark (lives with parent) |
| Blog or resource hub | 8 | useSend, Plunk |
| Customer stories | 7 | useSend, Plunk, MailBluster |
| Careers | 6 | useSend, Plunk, MailBluster, Postmark |
| Security / trust page | 6 | useSend, Plunk, EmailOctopus, MailBluster |
| Integrations directory | 5 | Resend (in docs), useSend, Plunk, MailBluster (blog posts), SendGrid |
| Templates gallery | 5 | Loops, MailBluster, Postmark, Mailgun, Brevo have one |
| Glossary | 5 | Loops, Postmark, Mailgun, Brevo, SendGrid (docs) have one |
| Free tools (DNS checkers, spam testers) | 4 | Only Plunk, Loops, Postmark, Brevo have real ones |
| Language switcher | 3 | Only Mailgun, SendGrid/Twilio, Brevo |
| Currency choice on pricing | 3 | Mailgun (3), EmailOctopus (5), Brevo (17), none including birr |
| Any mascot | 2 | Only EmailOctopus (static) and MailBluster (one page) |
| Animated mascot | **0** | — |

Counts come from the profiles above. Where a site keeps a page on a subdomain (such as a status page) it still counts.

The pattern behind the big numbers matters for planning. Resend's 1,100 pages, Brevo's 1,940 and Mailgun's thousands are **not hand-designed pages**. They are a handful of templates filled in many times: one "vs" template, one "send email with {framework}" template, one integration template, one glossary template. EmailOctopus is the clearest case. Its industry pages, alternative pages and calculators all reuse the same rating strip, support block, awards row and CTA ([authors page](https://emailoctopus.com/customers/authors); [automation](https://emailoctopus.com/features/automation)). For Lakio, the useful lesson is to design about six reusable page templates, then grow the site by filling them in, not by designing new pages.

## Where competitors stand apart, and the gaps nobody fills

Each site's personality comes from one or two distinctive moves layered on the common skeleton. None of these needs a big budget.

| Competitor | Distinctive move | Why it works | Lakio translation |
| :--- | :--- | :--- | :--- |
| Resend | Interactive "Send" button; 63 staff profile pages; clubs, handbook, wallpapers | Makes the product tangible and the team human ([humans](https://resend.com/humans)) | The pigeon carries the test email when the visitor presses Send |
| useSend | Live GitHub star count; says plainly it runs on Amazon SES | Honesty about the foundation builds trust ([usesend.com](https://usesend.com)) | Say "built on Amazon SES" openly; explain what Lakio adds |
| Plunk | Founder page in the header; Markdown copy of every page; an honest "alternatives to us" page; an "Amazon SES dashboard" page | Indie candour as a brand ([made-by-humans](https://www.useplunk.com/made-by-humans); [aws-ses](https://www.useplunk.com/aws-ses)) | A "Made in Addis" founder story; an "SES, made easy" page (structure only, own words) |
| Loops | "Share with your engineering team" pre-written email; "powered-by" page for free-plan footers; `/ai-info` | Turns the buyer into a messenger; turns free emails into ads ([powered-by](https://loops.so/powered-by)) | "Send this to your boss" for budget approval in birr; a "sent with Lakio" landing page |
| EmailOctopus | Otto mascot; homepage savings calculator against named rivals; 9-second support stat | Price proof on the homepage; a warm brand ([savings calculator](https://emailoctopus.com/savings-calculator)) | Birr cost calculator next to dollar providers plus card fees |
| MailBluster | Public roadmap; awards wall; SES-heavy help centre | Help articles are the moat for SES users ([help](https://mailbluster.com/help)) | Plain-language DNS and domain-verification guides for Ethiopian developers |
| Postmark | Tweet "lovewall"; "switching from…" picker; 95% happiness widget; email comic; published delivery times | Transparent numbers and one playful element on a professional site ([why](https://postmarkapp.com/why); [Postmark Express via sitemap](https://postmarkapp.com/sitemap.xml)) | Live status and delivery-speed numbers; the pigeon as the comic's equivalent |
| Mailgun | "Report Spam" link in the footer; Forrester study; 5 languages | Abuse handling made visible ([mailgun.com](https://www.mailgun.com/)) | "Report abuse" link, which fits Lakio's abuse-control rule |
| SendGrid | "Get an AI summary" footer row | Meets visitors who research with AI ([hub](https://www.twilio.com/en-us/sendgrid)) | Cheap to copy later |
| Brevo | Rotating hero word; audience tabs; currency dropdown separate from the language switcher | Language and currency handled independently ([pricing](https://www.brevo.com/pricing/)) | English/Amharic switch; birr default, USD optional later |

Three gaps stand out, and Lakio can own all three. The first is **local money**. Even Brevo, the most localised, offers 17 currencies with no birr, and EmailOctopus and Mailgun offer five and three ([pricing.md](https://brevo.com/pricing.md); [EmailOctopus pricing.md](https://emailoctopus.com/pricing.md); [Mailgun pricing](https://www.mailgun.com/pricing/)). No competitor explains paying without a foreign card. The second is **local language**. Only three sites translate at all, into European languages and Japanese, and none into Amharic ([Brevo FR](https://www.brevo.com/fr/pricing/); [Twilio sitemap index](https://www.twilio.com/sitemap.xml)). The third is **a character with a job**. EmailOctopus proves a mascot can sit on a professional site without cheapening it, because Otto appears on only three pages yet names the colour palette ([Connect pricing](https://emailoctopus.com/pricing-connect)). Postmark proves a playful element (hand-drawn illustrations, a whole comic) can coexist with serious developer trust ([Postmark home](https://postmarkapp.com/)). Nobody animates a mascot, moves it with scroll, or reuses it as a loading state. A pigeon also carries meaning that an octopus doesn't: carrier pigeons *delivered messages*, which is exactly what Lakio sells.

One caution balances this. Several large sites invest in things a solo founder shouldn't copy at launch, such as Resend's 65-page public handbook, Mailgun's paid-advert pages and Brevo's 300 affiliate pages. Plunk, also a one-person company, skips the blog, customers and careers entirely and still looks complete, because its footer is full of useful links ([Plunk sitemap](https://www.useplunk.com/sitemap-0.xml)). Lakio should follow that discipline.

## Lakio's recommended site: about 15 pages at launch, a pigeon on every perch

The recommendation follows Lakio's own roadmap. v1 is a **paid, API-only transactional email service priced in ETB** for developers sending one-time codes, receipts and notifications. It includes a prepaid birr wallet topped up with Telebirr/CBE receipts, a free Sandbox Inbox for test sends, signed webhooks, message logs, suppression lists, and a go-live review that vets every sender. SMTP, templates, campaigns, Chapa payments and SDKs come in v2. Workflows, inbound email and dedicated IPs come in v3 ([versions](../../../product/versions.md); [M3](../../../roadmap/m3-developer-experience.md); [M4](../../../roadmap/m4-money.md)). The website should never promise more than the current version delivers. Every "later" page below opens when its feature ships.

### Site map: what to build now and what to grow into

| Page | What it's for | Precedent | When |
| :--- | :--- | :--- | :--- |
| **Home** | The story below, with the pigeon | All ten | Launch |
| **Pricing** | Birr calculator, wallet explained, Telebirr/CBE top-up steps, VAT invoices, FAQ, "for AI agents" Markdown copy | useSend calculator; Postmark FAQ; Resend/Brevo `pricing.md` | Launch |
| **Docs** | Quickstart, API reference, domains and DNS set-up, webhooks, Sandbox Inbox, errors | All ten; Postmark keeps docs on the main domain | Launch |
| **Why Lakio** (Built on Amazon SES) | Says openly that Lakio runs on SES and explains what Lakio adds: birr billing, no foreign card, vetting, logs, support | useSend about; Plunk SES page; Postmark "Why" | Launch |
| **Security & sender vetting** | How the go-live review protects everyone's inbox placement; data handling | Postmark vets senders; Resend security page | Launch |
| **About** | Founder story, made in Addis Ababa, values | Plunk founder page; EmailOctopus about | Launch |
| **Contact / Support** | Email, Telegram (owner to confirm the channel), hours in East Africa Time | Resend support page; EmailOctopus support block | Launch |
| **Status** (status subdomain) | Up or down, incident history | 9 of 10 | Launch |
| **Changelog** | Dated list of shipped improvements; proves momentum | 9 of 10 | Launch |
| **Legal**: Terms, Privacy, Acceptable Use Policy, Report abuse | Required for a shared-reputation sender | Mailgun, Brevo, EmailOctopus | Launch |
| **404 page** | A lost pigeon pointing home | None, so this is unique | Launch |
| **llms.txt + pricing.md** | So ChatGPT and Claude describe Lakio and its birr prices correctly | 9 of 10 have AI material | Launch (tiny effort) |
| **Guides** (5–10) | SPF/DKIM/DMARC in plain language, leaving spam folders, sending one-time codes reliably | Plunk, Postmark, Resend guides | Months 1–3 |
| **Send email with {framework}** | Django, Laravel, Node/Express, Next.js, PHP (owner to confirm the most common local stacks) | Resend, Plunk, Brevo, Postmark | Months 1–3 |
| **Migrate / compare** | One honest hub on "paying in dollars vs birr", then "migrate from SendGrid / raw SES" guides | Postmark picker; Resend migrate; Loops "when the rival fits better" | Months 1–3 |
| **Free tool: DNS checker** | Checks a domain's SPF/DKIM/DMARC; attracts developers | Plunk, Loops, Postmark | Months 3–6 |
| **Blog** | Launch notes, Ethiopian developer stories | 8 of 10 | Months 3–6 |
| **Customers** | Case studies once beta users agree | 7 of 10 | After paid beta |
| **Amharic version** (`/am/`) | Language switch independent of currency | Brevo's language plus currency split | v2 |
| **Feature pages**: SMTP, Templates, Campaigns | Each opens with its v2 feature | Resend, Loops, Postmark | v2 |
| **Integrations**: WordPress, Odoo, Chapa | For SMEs reached by v2 | Postmark, Loops, EmailOctopus directories | v2 |
| **Use-case pages**: fintech one-time codes, e-commerce receipts, schools, NGOs | Local audience pages | Postmark "For…"; EmailOctopus industries | v2 |
| **Template gallery** | Receipt, password reset, welcome templates | Loops, MailBluster, Postmark | v2 |
| **Startup / NGO programme** | Discount pages | Resend nonprofits; Postmark bootstrapped credit | v2 |
| **Workflows, Inbound, Dedicated IPs; Enterprise** | v3 features; a sales page | Resend, Mailgun | v3 |
| **Glossary, brand kit, partners/affiliates, careers** | Scale-stage pages | Loops, Mailgun, MailBluster, Resend | v3 or later |

### Header: five items, built to grow

At launch the header should read: **logo (pigeon mark) → Product ▾ → Pricing → Docs → Resources ▾ → Why Lakio**, with **Log in** (quiet) and **Start free in sandbox** (filled) on the right. The Sandbox Inbox is free with test keys, so this button is honest even though v1 is a paid service ([M3](../../../roadmap/m3-developer-experience.md)). The Product dropdown should group by job, following EmailOctopus's Send/Grow/Data/Developers model ([emailoctopus.com](https://emailoctopus.com/)). At launch it lists **Send** (Email API, batch and attachments), **Deliver** (domains and authentication, suppression, sender vetting) and **Observe** (logs, webhooks, Sandbox Inbox), each with a one-line description as Plunk and Mailgun do. It ends with a "What shipped recently → Changelog" bar. Resources holds Guides, Changelog, Status and, later, Blog. In v2 the header gains an **Engage** group (SMTP, templates, campaigns), a **Solutions** dropdown for the local use-case pages, and an **EN / አማ** language switch. Lakio shouldn't add "Contact sales" until an enterprise offer exists. Every site that shows one sells to large companies.

### Footer: four columns plus a trust bar

| Column | Launch links | Added later |
| :--- | :--- | :--- |
| **Product** | Email API, Domains & deliverability, Webhooks & logs, Sandbox Inbox, Pricing, Changelog | SMTP, Templates, Campaigns, Integrations |
| **Developers** | Docs, Quickstart, API reference, Guides, Status, llms.txt | Framework pages, DNS checker, SDKs, compare/migrate |
| **Company** | About, Why Lakio (Built on SES), Contact, Security & vetting | Blog, Customers, Brand kit, Careers |
| **Legal** | Terms, Privacy, Acceptable Use Policy, **Report abuse** | DPA, cookie policy if tracking cookies are added |

The bottom bar should carry a **live status dot** (Resend, Loops and useSend do this), the copyright with "Addis Ababa, Ethiopia", social icons, and a small sleeping pigeon perched on the footer line. In v2 it adds the language switch. Leaving out marketing cookies keeps the site free of a consent banner, as useSend's privacy-friendly analytics show ([usesend.com](https://usesend.com)).

### Homepage section order, with the pigeon's landing spots

The order below follows the universal eight-beat skeleton, so it feels familiar and professional. Two things make it Lakio's own. The pigeon's flight path traces **the life of one email**, from "queued" to "delivered", which mirrors Lakio's real message status machine ([CLAUDE.md, rule 4](../../../../CLAUDE.md)). And the sections lead with birr and local trust, which no competitor can say.

| # | Section | Purpose | Draft headline idea | Buttons | Pigeon |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Hero** | Promise | Email delivery for Ethiopian developers, paid in birr | Start free in sandbox; Read the docs | Perched on a rooftop mailbox. Takes off on first scroll |
| 2 | **Fact strip** (logos later) | Early proof without logos | Built on Amazon SES · Priced in ETB · Every sender vetted · Support in Amharic and English | — | Flies past |
| 3 | **Send your first email** | Show the code | One API call, four language tabs | Interactive **Send** button | Lands on the code window. On Send, grabs the envelope and flies off |
| 4 | **Follow every message** | Show the product | Queued → sending → delivered, with webhooks and logs | Learn more (docs) | Flies along the status timeline and drops a "delivered" tag |
| 5 | **Three reasons** | Differentiate | Pay in birr, no dollar card · Inbox-ready deliverability with vetting · Local support | — | Lands on each card in turn |
| 6 | **Built for developers** grid | Depth | Batch, attachments, idempotent retries, scoped API keys, team roles, Sandbox Inbox | "Learn" links into docs (Loops pattern) | Rests |
| 7 | **Pricing teaser** | Price proof | Estimate your monthly bill in birr | See pricing | Perches on the calculator |
| 8 | **Why not raw Amazon SES?** | Honest positioning | What Lakio adds on top of SES | Why Lakio | — |
| 9 | **FAQ** (5–6) | Remove doubts | How do I pay without a foreign card? What happens when my wallet runs out? Is it really SES? What is the go-live review? Can I send newsletters yet? | — | — |
| 10 | **Final CTA** | Ask again | Your first message is one API call away | Start free in sandbox | Lands on the button |
| 11 | **Footer** | Navigate | — | — | Tucks its head and sleeps |

Add later: customer logos in place of the fact strip, a testimonial row after section 5, an AI-agent section once an MCP server exists (six competitors already have one), and v2 marketing and integration strips.

The pigeon has four rules that keep it "cool but not too much". **First, it never covers text or buttons, and it flies only between sections, never during reading.** Its flight is triggered by scroll position, which Rive's state machine supports with states such as idle, take-off, fly, land, carry-envelope, delivered, sleep and loading. **Second, it respects the "reduce motion" setting on phones and computers.** It switches to still poses there, and on small screens it perches without flying, which is a design recommendation and not a competitor finding. **Third, the same character does real work across the product.** The flapping loop becomes the loading state in the dashboard and on the site, the lost pigeon becomes the 404 page, and a sleeping pigeon fills empty states. **Fourth, it gets a name and anchors the colour palette**, as Otto does at EmailOctopus ([emailoctopus.com](https://emailoctopus.com/)). Naming it is the owner's decision.

### Pricing page structure for Lakio

The pricing page combines the most useful competitor patterns into one page. It opens with a headline and one-line model. Then comes a **birr calculator** (useSend's two-slider pattern, here monthly emails and attachment size, since large PDF attachments raise Lakio's own cost), followed by wallet top-up or pack cards with the price per 1,000 emails printed on each card (Mailgun's on-card overage). Next is a "How to pay" strip (Telebirr and CBE receipts now, Chapa in v2), a short comparison table, and an FAQ covering rollover, refunds, VAT invoices and rate limits, the questions Resend's and Postmark's FAQs show customers actually ask. It closes with an "Are you an AI agent? Read pricing.md" line ([useSend](https://usesend.com); [Mailgun pricing](https://www.mailgun.com/pricing/); [Resend pricing](https://resend.com/pricing); [Postmark pricing](https://postmarkapp.com/pricing); [pricing margins research](../../../research/market/pricing.md)). The exact plan shapes (packs versus pure wallet) remain an open M4 decision, so the page layout should work for either.

## Conclusion

The research changes the question. Competitors don't win on which pages they have, because by now the pages are standard and the skeleton is shared. They win on **one or two honest, memorable moves** layered on top: Postmark's tweet wall, Loops' "share with engineering" email, EmailOctopus's homepage savings calculator, useSend's plain admission that it runs on SES. Lakio already has three moves no rival can claim: birr pricing without a foreign card, Amharic, and a messenger bird whose flight *is* the product story. So the launch site can stay small, about 15 pages, and still feel more distinctive than sites a hundred times larger.

The practical implication is to build templates before pages. Six reusable templates (feature, guide, framework recipe, compare/migrate, use case, changelog entry) will let Lakio grow from 15 pages to 60 or more at v2 without redesigning anything, which is how Plunk reached 79 pages as a solo founder. The pigeon should be designed once as a Rive state machine with clear states, because the same character then covers the homepage, loading, empty states and the 404 page. That turns one illustration budget into the brand's whole personality.
