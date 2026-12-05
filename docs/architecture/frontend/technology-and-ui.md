- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu
- **Implementation:** partial

# Frontend Technology and UI Rules

What the dashboard uses for each job, why, how Plunk does the same job, and the agreed look and feel (colors, fonts, text sizes, buttons, icons, toasts, layout on small screens). Add a row here before adopting a new tool or style. Folder layout is in [`structure-and-conventions.md`](structure-and-conventions.md); API and routing in [`auth-and-routing.md`](auth-and-routing.md).

Plunk was checked at commit `7e18c17` (2026-11-26), mostly `apps/web/package.json`, `apps/web/src/styles/globals.css`, `apps/web/src/pages/_app.tsx`, `apps/web/src/components/DashboardLayout.tsx`, and `packages/ui/`.

**Status:** **Built** (in the code now), **Planned** (chosen, arrives later).

## Technology

| Job | Lakio uses | Why | Plunk uses | Status |
| :--- | :--- | :--- | :--- | :--- |
| App framework | React 19 single-page app built with Vite | Fast builds; Django already serves the API, so no server-side React needed ([ADR-0012](../decisions/0012-frontend-stack-and-structure.md)) | Next.js (Pages Router) | Built |
| Language | TypeScript, strict, no `any` | Catches mistakes before users do | TypeScript | Built |
| Pages and links | TanStack Router, with page settings in the URL checked by Zod (for example `?tab=team`) | Typed links and URL state; the workspace lives in the URL | Next.js pages, with `nuqs` for URL state | Built |
| Loading and caching server data | TanStack Query | Caching, refetching, and per-workspace cache keys ([`auth-and-routing.md`](auth-and-routing.md#data-caching)) | SWR | Built |
| Calling the API | `openapi-fetch` with types generated from Django's OpenAPI schema | Every call is type-checked against the backend | Hand-written `network.fetch` helper | Built |
| Forms | React Hook Form, Zod schemas, `@hookform/resolvers`; backend field errors shown under inputs | Fast forms with instant checks; the backend stays the final check | React Hook Form and Zod (shared schemas) | Built |
| UI building blocks | shadcn/ui components on Radix, owned in `src/core/ui/` | Accessible (keyboard, focus, screen readers) and fully editable | Own `@plunk/ui` package on the same Radix + `class-variance-authority` base | Built |
| Styling | Tailwind CSS v4 with theme tokens | One file controls all colors | Tailwind CSS v4 | Built |
| Icons | `lucide-react` | Clean, consistent set; only used icons are bundled | `lucide-react` | Built |
| Toasts | `sonner` | Small, accessible, works with Radix | `sonner` | Built |
| Tables | Owned table component and `PaginationControls`; `@tanstack/react-table` added with the message logs | Plain tables until sorting and column controls are needed | `@tanstack/react-table` | Built (simple); Planned M2–M3 |
| Charts | `recharts` | Same as Plunk; enough for delivery stats | `recharts` | Planned M3 |
| Quick-jump menu (`Cmd+K`) | `cmdk` | Standard command menu | `cmdk` | Planned |
| Dates and numbers | The browser's built-in `Intl` (`src/core/lib/format.ts`); money as ETB | No extra library; correct local formats | `dayjs` and `react-intl` | Built |
| Animation | `tw-animate-css` for open and close effects | Light; no animation library | `tw-animate-css`, `framer-motion`, and custom easing for overlays | Built |
| Email editor | Not in v1 (customers send finished HTML) | Templates come in v2 | TipTap rich-text and CodeMirror HTML editors | v2 |
| Tests and checks | Vitest, React Testing Library, ESLint, Prettier | See [`standards-and-testing.md`](../../development/standards-and-testing.md) | ESLint, Vitest | Built |
| Package manager | npm | Simple, comes with Node.js | npm workspaces | Built |

## Look and feel

Every logged-in screen mirrors Plunk's dashboard closely, written with our own code ([ADR-0015](../decisions/0015-dashboard-mirrors-plunk-with-own-code.md)); which Plunk screen each one copies is in [`plunk-screen-map.md`](plunk-screen-map.md). Public pages (landing, login, register) are Lakio's own design. The sizes and styles below follow Plunk's.

### Colors

- **Only theme tokens in components** (`bg-primary`, `text-muted-foreground`, `border-border`, `bg-destructive`…), defined once in `src/styles/globals.css`. Never raw colors like `bg-blue-600` or `#1e3a5f`, so a brand change touches one file. (Plunk's buttons use raw neutral colors directly.)
- **Palette (decided 2026-12-06):** white background, dark navy primary (`hsl(221 51% 16%)`), light grey for muted and secondary areas, red for destructive actions. Plunk uses a near-black slate primary. A future Lakio brand color changes only the theme file.
- **Status colors** follow meaning, not decoration: green (`success`) for success and `ACTIVE`, amber (`warning`) for `SANDBOX` and `PENDING_REVIEW`, red (`danger`) for errors and `SUSPENDED`, grey for `ARCHIVED` and revoked items. Each has a pale `-soft` background used by badges, banners, and the danger zone, as in Plunk.
- **Contrast:** text meets WCAG AA (4.5:1 for normal text).
- **Dark mode:** not in v1 (decided 2026-12-06). Plunk's dashboard has no dark-mode switch either; because every color is a token, it can be added later.

### Font and text sizes

- **Font:** Inter for everything, self-hosted with the app (`@fontsource-variable/inter`, decided 2026-12-06) so no visitor's browser contacts Google, as Plunk does; the system font is the fallback. Code and keys use the system monospace font.
- **Text sizes** (Tailwind's scale, matching Plunk's pages and cards):

| Use | Class | Size |
| :--- | :--- | :--- |
| Page title | `text-2xl sm:text-3xl font-bold` | 24 px on phones, 30 px from 640 px |
| Card title | `font-semibold` (inherits `text-base`) | 16 px |
| Body text, inputs, buttons, table cells | `text-sm` | 14 px |
| Help text, labels under fields, timestamps, badges | `text-xs` | 12 px |
| Big numbers on stat cards | `text-3xl font-semibold` | 30 px |

- Weights: regular (400) for text, medium (500) for buttons and labels, semibold (600) for card titles, bold (700) for page titles, as in Plunk.

### Buttons

| Variant | Use |
| :--- | :--- |
| `default` (primary) | The main action on a screen or dialog; **at most one per view** |
| `outline` / `secondary` | Other actions, such as Cancel |
| `ghost` | Low-emphasis actions in tables, menus, and toolbars |
| `destructive` | Only inside a confirmation dialog (archive, delete, revoke, remove) |
| `link` | Inline text actions |

- Sizes: `default` (36 px high), `sm` (32 px, in tables and toolbars), `lg` (40 px, public pages), `icon` (36 px square).
- While saving, the button is disabled and shows a spinner, so it cannot be clicked twice.
- Same set as Plunk; Plunk adds a red ghost button for destructive actions in lists, which Lakio adds only if needed.

### Icons

- `lucide-react` only; 16 px inside buttons and menus (set by the button styles), 20 px in the sidebar.
- Decorative icons are hidden from screen readers; an icon-only button must have a text label (`aria-label`) and a tooltip.

### Toasts and messages

| Situation | How it is shown |
| :--- | :--- |
| A change saved (created, renamed, revoked, invited) | Green success toast, short and specific ("Invitation sent to …") |
| Unexpected error after a click (`500`, network) | Red error toast with the copyable request id |
| A form field is wrong (`400`) | Message under the field, **no toast** |
| A page cannot load its data | An error banner on the page with a retry, **no toast** |
| Workspace state (sandbox, suspended, archived) | The status banner at the top ([`auth-and-routing.md`](auth-and-routing.md#workspace-status-banner)) |

- Toasts appear **bottom-right** with colored styles (decided 2026-12-06; Plunk uses top-right), so they never cover the page title and header buttons.
- A destructive action always asks first in a confirmation dialog; a toast never replaces that question.

### Loading, empty, and error states

- **Loading:** grey skeleton shapes in the layout of the real content; a spinner only inside buttons.
- **Empty:** an `EmptyState` with a short explanation and the next action ("No API keys yet. Create your first key").
- **Errors:** `ErrorBanner` on the page; a top-level error screen for crashes; a not-found page for bad links.

### Small screens

- **Mobile first:** styles are written for phones, then widened with `sm:` (640 px), `md:` (768 px), and `lg:` (1024 px).
- **Sidebar:** fixed 256 px column from `lg:` up; below that it is hidden behind a menu button in a top bar and slides in from the left over a dark backdrop. Same pattern as Plunk.
- **Content** is centered with a maximum width (`max-w-6xl`) and padding that grows with the screen.
- Wide tables scroll sideways inside their card instead of breaking the page; page headers stack their actions under the title on phones.
- Every screen is checked at 390 px wide.

### Sidebar and layout

Logo header; a workspace dropdown with **Create workspace** inside it; grouped delivery and configuration links; **Settings** and the **Account** menu pinned to the bottom. Mail screens that have not shipped show as disabled **Soon** rows, never as dead links.

### Accessibility

- Radix components handle keyboard use, focus, and screen-reader labels; keep their behavior when restyling.
- A visible focus ring on everything clickable; every input has a label.
- Color is never the only signal: status badges also have text.
