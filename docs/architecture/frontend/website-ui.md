- **Status:** accepted
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Implementation:** partial

# Website UI Rules

How the public website looks and reads: colors, fonts, text sizes and hierarchy, spacing, buttons, icons, cards, code samples, header, footer, and accessibility. Which pages exist and what each says is in [`website.md`](../../product/website.md); the dashboard's own rules are in [`technology-and-ui.md`](technology-and-ui.md). The mascot and any animation beyond menus come later and are not covered here.

## Decisions (2026-12-16)

| Question | Decision |
| :--- | :--- |
| Where the website lives (`SC-10`) | Inside the dashboard app, in `frontend/src/modules/public/`, as [ADR-0012](../decisions/0012-frontend-stack-and-structure.md) already says. Before launch the public pages are pre-rendered so search engines read full pages; that change gets its own ADR. |
| How it looks next to the dashboard | **Same brand, bigger scale.** The same Oxford navy, the same Inter font, the same theme file; larger headlines, 16 px reading text, and larger buttons. |
| Button shape | The dashboard's rounded corners, in larger sizes. No pill buttons. |
| The homepage hero (owner, 2026-12-16) | **The one exception to the three rows above,** modelled on the Marklab Webflow template's hero, with our own code and colors: a deep-navy sky over a curved, glowing horizon (a huge pale oval rising from the bottom, its rim lit in a blue of the brand's own hue), a centered headline with one slanted serif accent word, a pill-shaped main button with a round arrow, a plain text link, and a hand-drawn arrow. No 3D object; the mascot may take that spot later. |

Plunk's marketing site was studied for structure ([`../../research/market/website-structure/plunk.md`](../../research/market/website-structure/plunk.md)); none of its code, colors, or wording is used ([ADR-0015](../decisions/0015-dashboard-mirrors-plunk-with-own-code.md)).

## Principles

1. **Facts over decoration.** Every block states something a developer can check: a code sample, a status, a price, a limit.
2. **One main action per section.** A section has at most one primary button.
3. **Color means something.** Navy is the brand; green, amber, and red appear only for states (delivered, pending, failed).
4. **Readable first.** Anything a visitor reads as a sentence is at least 16 px.
5. **Same parts as the dashboard.** Buttons, badges, cards, tabs, and dropdowns come from `src/core/ui/`, so a visitor who signs up meets the same pieces.

## Colors

- **Only theme tokens,** exactly as in the dashboard: no raw colors in components ([`technology-and-ui.md`](technology-and-ui.md#colors)).
- **Page background:** `background` (white). Alternate sections may sit on `muted` to separate them; never more than two backgrounds in a row of sections.
- **Text:** `foreground` (navy) for headings and body; `muted-foreground` for captions and secondary lines.
- **Brand:** `primary` (navy) fills the primary button and the code panels. No second brand color and no gradients, except the homepage hero.
- **Homepage hero:** its own tokens, all in the navy hue: `hero` (background), `hero-foreground`, `hero-muted` (lead text), `hero-glow` (the blue light), and `hero-haze` (where the glow fades out).
- **States:** `success`, `warning`, `danger` and their `-soft` backgrounds, only to show a state (a delivered badge, a failed example).
- **Code panels:** two new tokens, `code` (background) and `code-foreground` (text), defined in the theme file with the website frame. They are navy-based, so code reads as part of the brand.
- **Third-party logos** (frameworks, future customers) are shown in grey and never take over the page's colors.

## Font and text sizes

**Font:** Inter for all text, self-hosted as in the dashboard; code uses the system monospace font. One font family keeps the site fast and matches the dashboard. The only exception is the homepage headline's accent word, set in the `font-serif` stack (Palatino, falling back to Georgia), italic, from the fonts already on the visitor's device.

| Level | Used for | Classes | Size (phone → desktop) |
| :--- | :--- | :--- | :--- |
| Display | The homepage headline only, centered | `text-4xl sm:text-6xl lg:text-7xl font-semibold tracking-tight` | 36 → 72 px |
| Page title | The `h1` of every other page | `text-3xl sm:text-4xl lg:text-5xl font-bold tracking-tight` | 30 → 48 px |
| Section heading | Each section's `h2` | `text-2xl sm:text-3xl lg:text-4xl font-bold tracking-tight` | 24 → 36 px |
| Card title | `h3` in cards and tiles | `text-lg font-semibold` | 18 px |
| Lead | The sentence under a headline | `text-lg sm:text-xl text-muted-foreground` | 18 → 20 px |
| Body | Paragraphs, lists, FAQ answers | `text-base leading-7` | 16 px |
| Interface | Menus, buttons, table cells, tabs | `text-sm font-medium` | 14 px |
| Small | Captions, footnotes, legal dates | `text-xs` | 12 px |
| Code | Code samples and keys | `font-mono text-sm` | 14 px |

- **Weights:** 400 for text, 500 for interface, 600 for card titles, 700 for headings.
- **Line length:** body text stays within about 65 characters (`max-w-prose`); headlines within `max-w-3xl`.
- **Writing:** sentence case for every heading and button ("Start free in sandbox", not "Start Free In Sandbox"); short sentences; no exclamation marks; birr written as "ETB" next to numbers and "birr" in sentences.

## Hierarchy on a page

- **One `h1` per page,** then an `h2` for each section and `h3` inside sections. Levels are never skipped, so screen readers and search engines read the outline correctly.
- **A section's order is fixed:** heading, lead sentence, content, then one link or button. Nothing sits above the heading.
- **The hero** has the headline, one lead sentence, and at most two buttons: primary first, outline second. The homepage hero keeps that order but uses its own look (see Decisions) and a text link instead of the outline button.
- **The final call to action** repeats the main button, alone, on a `muted` background.

## Layout and spacing

- **Container:** centered, `max-w-6xl`, with `px-6` on phones and `sm:px-10` from 640 px.
- **Sections:** `py-16` on phones, `lg:py-24` on desktop. Inside a section, items sit close (`gap-4` to `gap-8`).
- **Grids:** one column on phones, two from `sm:`, three from `lg:`. A grid never leaves one lonely item on its last row: pick 2, 3, 4, or 6 items.
- **Mobile first:** written for 390 px, then widened, using the dashboard's breakpoints. Every page is checked at 390 px and 1280 px.

## Buttons and links

| Use | Variant | Size |
| :--- | :--- | :--- |
| The one main action of a section ("Start free in sandbox") | `default` | `lg` (40 px) |
| The second hero action ("Read the docs") | `outline` | `lg` |
| Log in, in the header | `ghost` | `default` (36 px) |
| Start free, in the header | `default` | `default` |
| "Learn more" links under a section or tile | `link`, followed by an arrow icon | — |

- **Labels start with a verb** and say what happens: "Read the docs", "See pricing", "Copy".
- **Links in body text** are underlined. External links show their destination in plain text, never "click here".
- **One `default` button per section;** two in the hero is the only exception.

## Icons

- `lucide-react` only. 16 px in buttons and links, 20 px inside feature tiles, where the icon sits in a 40 px rounded square on `muted`.
- Icons support a label; they never replace one. Decorative icons are hidden from screen readers.
- No emoji in headings or buttons.

## Cards, panels, and product drawings

- **Cards:** the dashboard's `Card` (`border`, `rounded-lg`, white). No shadows: layers are separated by a border or a background change.
- **Feature tiles:** icon, card title, one or two body sentences, an optional "Learn more" link.
- **Product drawings:** the product is shown as small pieces built in code (a status timeline, a log row, a calculator), never screenshots and never stock photos. They stay accurate when the product changes and load fast.
- **Badges** reuse the dashboard's status badges with their text, so color is never the only signal.

## Code samples

- **Tabs** for languages (cURL, Python, Node.js, PHP) using the shared `Tabs` component; the chosen tab is remembered while the visitor stays on the site.
- **A copy button** on every sample, using the dashboard's `CopyButton`.
- **Real, working requests** against the documented API, with `lk_test_` keys only. Samples are text, never images.
- **Panels** use the `code` tokens, `rounded-lg`, and scroll sideways on phones instead of wrapping.

## Header

- **Sticky** at the top, white, with a bottom border; 64 px high.
- **Desktop (from `lg:`):** logo on the left; the menu from [`website.md`](../../product/website.md#header); Log in and the main button on the right. Dropdown menus use the shared `DropdownMenu`, open on click and keyboard, and show a one-line description under each item.
- **Phones and tablets:** logo, the main button, and a menu button that opens a full-screen panel listing every link, with Log in at the bottom.
- **Built from the page list,** so a page switched live appears in the header without editing it.

## Footer

- **Four columns** from `lg:` (Product, Developers, Company, Legal), two on tablets, one on phones; built from the same page list.
- **Bottom bar:** the status line ("All systems working", linking to the status page), "© Lakio, Addis Ababa, Ethiopia", and social links. Text is `text-sm`, links `muted-foreground` turning `foreground` on hover.

## Motion

- Only menus and dialogs animate, with the dashboard's `tw-animate-css` open and close effects.
- Everything respects the visitor's "reduce motion" setting.
- The mascot comes in a later batch, with its own rules.

## Accessibility and search

- **Contrast:** text meets WCAG AA (4.5:1; 3:1 for headings of 24 px and up).
- **Keyboard:** a visible focus ring on everything clickable, a "Skip to content" link as the first focusable item, and menus that work with arrow keys (Radix handles this).
- **Landmarks:** `header`, `nav`, `main`, `footer` on every page.
- **Images:** meaningful ones have alt text; decorative ones have empty alt text.
- **Every page sets** a unique title and description through `PageMeta`, so search results and shared links read correctly.
- **Prices** come only from the pricing data and are formatted with `src/core/lib/format.ts`; no page types a price by hand ([`website.md`](../../product/website.md#how-the-website-grows-without-redesigns)).

## Where the code is

- Pages, layout, and shared blocks: [`frontend/src/modules/public/`](../../../frontend/src/modules/public/) (`pages/`, `components/`, `components/templates/`)
- The page list that drives the header, the footer, and each page's live switch: [`content/pages.ts`](../../../frontend/src/modules/public/content/pages.ts)
- The website's only prices, used by every page and the calculator: [`content/pricing.ts`](../../../frontend/src/modules/public/content/pricing.ts)
- The homepage hero: [`components/HomeHero.tsx`](../../../frontend/src/modules/public/components/HomeHero.tsx)
- Every capability and its "Coming soon" switch, used by the homepage tabs and use cases: [`content/platform.ts`](../../../frontend/src/modules/public/content/platform.ts)
- Lakio's web address, used by every page, sample, and address: [`content/site.ts`](../../../frontend/src/modules/public/content/site.ts)
- Legal page drafts: [`content/legal.ts`](../../../frontend/src/modules/public/content/legal.ts)
- `/llms.txt` and `/pricing.md`: built by [`content/aiFiles.ts`](../../../frontend/src/modules/public/content/aiFiles.ts) and served and written into the build by a small plugin in [`frontend/vite.config.ts`](../../../frontend/vite.config.ts)
- Contact addresses and support hours: [`content/contact.ts`](../../../frontend/src/modules/public/content/contact.ts); Changelog entries: [`content/changelog.ts`](../../../frontend/src/modules/public/content/changelog.ts)
- The website's page-not-found page, shown for unknown addresses outside the dashboard: [`pages/SiteNotFoundPage.tsx`](../../../frontend/src/modules/public/pages/SiteNotFoundPage.tsx), wired in [`RootLayout.tsx`](../../../frontend/src/app/layouts/RootLayout.tsx)
- Code-sample colors: [`frontend/src/styles/globals.css`](../../../frontend/src/styles/globals.css)
- Website routes: [`frontend/src/app/routes.ts`](../../../frontend/src/app/routes.ts), inside the `public-site` layout
- Tests: [`frontend/src/modules/public/__tests__/`](../../../frontend/src/modules/public/__tests__/)
