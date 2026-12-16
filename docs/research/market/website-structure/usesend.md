- **Status:** snapshot
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** live website research, 16 December 2026

> **Research, not decisions.** This is how useSend's public website was built on 16 December 2026. Websites change often: check the live site before relying on a detail. Lakio's own website plan lives in [`docs/product/website.md`](../../../product/website.md). Back to [the folder guide](README.md).

# useSend: public website structure

Method: raw HTML fetched with curl for every page listed below, plus the live site opened in a real browser to open the header dropdowns and read client-rendered pricing cards. useSend has no sitemap on its marketing site (`usesend.com/sitemap.xml` returns 404); its docs site has one. Counts are page counts in the sitemaps on 16 Dec 2026.

## Homepage, top to bottom

### Takeaway

useSend's homepage is a short single page: hero, sponsors, testimonials, five feature cards, a code sample, a pricing block with a cost calculator, a short "About", and a footer.

### Cited Findings

**useSend (usesend.com)**
1. **Hero.** H1 "The open source email platform for everyone". Subline: product, transactional and marketing emails; pay for what you send, not for storing contacts. Buttons: "Get started" (app.usesend.com) and "GitHub" with a live star count (showing 4.9K). Small mono line under them: open source, self-host for free, $10 a month on cloud. — [usesend.com](https://usesend.com)
2. **Sponsors.** "Proudly sponsored by" CodeRabbit, then a "Bronze sponsor" row (Sayr). Both are outbound links with UTM tags. — [usesend.com](https://usesend.com)
3. **Product hero image.** A large dashboard screenshot with separate light and dark versions (`hero-light.webp`, `hero-dark.webp`). — [usesend.com](https://usesend.com)
4. **"Builders and open source teams love useSend".** Five short tweet-style quotes, each linking to the person's product: Papermark (30k newsletter), Doras.to, jsx.email, Coolify, onetimefax.com. — [usesend.com](https://usesend.com)
5. **"Features".** Five cards, each with a screenshot: Analytics, Marketing Email Editor (a Notion-like WYSIWYG editor), Contact Management, Suppression List, SMTP Relay. — [usesend.com](https://usesend.com)
6. **"Developers".** Line: typed SDKs and simple APIs. Tabs: TypeScript, Python, Go, PHP, each a code sample with a copy button. CTA "Read the docs" (docs.usesend.com). — [usesend.com](https://usesend.com)
7. **"PRICING" (anchor `#pricing`).** Two cards and a calculator (see section 5). — [usesend.com](https://usesend.com)
8. **"About".** Says useSend runs on Amazon SES like most email products, and that it is bootstrapped, funded by the cloud plan and sponsors, with a "sponsoring us" link to GitHub Sponsors. — [usesend.com](https://usesend.com)
9. **Footer** (see section 3).

### Inferences

- useSend's homepage is basically one long landing page with an in-page `#pricing` anchor rather than a separate site. It sells three things: open source, low price, and running on SES. Lakio shares the "on SES" point.

## Header navigation

### Takeaway

useSend's header is minimal: logo, Pricing (in-page anchor), Docs, GitHub, and Get started.

### Cited Findings

**useSend header** — [usesend.com](https://usesend.com)
- Logo and wordmark go to `/`. Pricing goes to `#pricing` (same page). Docs goes to docs.usesend.com. GitHub goes to github.com/usesend/usesend. "Get started" goes to app.usesend.com. On mobile, an "Open menu" button. The header is sticky (CSS `position: sticky`, read in the browser). There are no dropdowns, no Sign in link (login happens on the app), and no theme toggle.

### Inferences

- useSend shows that a small product can launch with four header links.

## Footer

### Takeaway

useSend has a three-column footer (Product, Contact, Company) with a status badge and a copyright line.

### Cited Findings

**useSend footer** — [usesend.com](https://usesend.com)
- Logo, then three columns:
  - **Product**: Dashboard (app.usesend.com), GitHub, Docs.
  - **Contact**: Email (address hidden by Cloudflare email protection), X (Twitter), LinkedIn, Discord, Bluesky.
  - **Company**: Privacy `/privacy`, Terms `/terms`.
- Bottom: a live status badge image from status.usesend.com (badge API style suggests Uptime Kuma; inferred) and "© 2026 useSend. All rights reserved."
- Analytics script: Simple Analytics (privacy-friendly, no cookie banner seen). — [usesend.com](https://usesend.com) HTML

### Gaps

- None material.

## Full public site map

### Takeaway

useSend's marketing site is only three pages (`/`, `/privacy`, `/terms`) plus a Mintlify docs site, a status page, the app, and GitHub.

### Cited Findings

**useSend: everything public**
- Marketing site: `/` (all content), `/privacy` (sections: Who We Are, What We Collect, How We Use Information, Legal Bases, Sharing and Processors, Retention, International Transfers, Your Rights, Contact, Children, Changes), `/terms` (last updated 12/13/2026). `/pricing`, `/blog`, `/changelog`, `/about`, and `/sitemap.xml` all return 404. — [usesend.com](https://usesend.com); [usesend.com/privacy](https://usesend.com/privacy); [usesend.com/terms](https://usesend.com/terms)
- Docs (Mintlify, docs.usesend.com): tabs for docs and API Reference. Sidebar: Introduction; Get started (NodeJS, Python SDK, Go, Local Development, SMTP support); Self-hosting (overview, Railway); Guides (Webhooks, Double Opt-In, Campaign Personalization, Use with React Email); plus Support, Dashboard, GitHub, and Community links. The API reference covers emails (send, batch, get, list, update and cancel schedule), contacts and contact books, domains, campaigns (create, schedule, pause, resume, delete), and analytics (time series, reputation metrics). There is a `/changelog` page inside the docs and an `llms.txt`. The intro page says useSend is an open-source alternative to Resend, SendGrid, Mailgun, and Postmark. — [docs sitemap](https://docs.usesend.com/sitemap.xml); [docs llms.txt](https://docs.usesend.com/llms.txt); [docs intro](https://docs.usesend.com/introduction)
- Other: app at app.usesend.com, status at status.usesend.com, GitHub repo github.com/usesend/usesend, GitHub Sponsors, Discord. — [usesend.com](https://usesend.com)

### Inferences

- For Lakio, Resend shows the "full" version (about 20 page types) and useSend shows the "minimum viable" version (one page, two legal pages, docs, status). A sensible v1 sits between them.

### Gaps

- `/launch-weeks/6` and `/products/marketing-emails`, `/products/inboxes`, and `/features/forge` were not opened one by one; their layouts are not recorded. Launch-week content is rendered by script and returned no headings to curl.

- I did not count the useSend docs `/changelog` entries.

## Pricing page structure

### Takeaway

useSend: two cards (Self-host and Cloud) plus a two-slider cost calculator, all on the homepage.

### Cited Findings

**useSend `#pricing` (on the homepage)** — [usesend.com](https://usesend.com)
- Eyebrow "PRICING", line: pay for what you use, the most affordable email platform.
- **Self-host card: $0, free forever.** Open source on your own servers; sends through your own AWS SES; you pay AWS directly (about $0.10 per 1,000); unlimited domains, contact books, and team members; Docker or Railway setup. CTA "Self-hosting guide".
- **Cloud card: $10 a month, then pay as you go.** Includes 25,000 transactional or 10,000 marketing emails; then $0.40 per 1k transactional and $1 per 1k marketing; "We run it for you"; cancel anytime. CTA "Get started".
- **Pricing Calculator**: two sliders (marketing emails a month, transactional emails a month), each showing its subtotal and per-email rate, and an "Estimated Total" before taxes (default $10.00).
- No FAQ and no comparison table.

### Inferences

- A useSend-style slider calculator could be adapted to birr ("estimate your monthly bill in ETB"). Resend's "plan between Free and Pro?" and "does upgrading raise rate limits?" FAQs show which questions customers actually ask.

## Distinctive or unusual elements

### Takeaway

useSend's personality comes from being open source (live GitHub star count, sponsors, a self-host plan, Discord, a "consider sponsoring" note).

### Cited Findings

- **useSend**:
  - A live GitHub star count in the hero button (4.9K). — [usesend.com](https://usesend.com)
  - Sponsor tiers shown in the hero. — [usesend.com](https://usesend.com)
  - Light and dark hero screenshots that switch with the theme. — [usesend.com](https://usesend.com)
  - Says plainly that it uses Amazon SES ("as most email products"). — [usesend.com](https://usesend.com)
  - Bootstrapped funding note. — [usesend.com](https://usesend.com)
  - Mono-font microcopy line ("Open source • Self-host for free • $10 a month on cloud"). — [usesend.com](https://usesend.com)
  - Docs that say it is an alternative to Resend, SendGrid, Mailgun, and Postmark. — [docs intro](https://docs.usesend.com/introduction)

### Inferences

- A mascot (Lakio's pigeon idea) would be unique among these two competitors. Neither uses one.

- useSend shows that saying "built on Amazon SES" openly is accepted and even a selling point. That is relevant to how Lakio describes itself.

### Gaps

- I did not test cookie or consent behaviour in an EU locale. No banner appeared from this location on either site.
