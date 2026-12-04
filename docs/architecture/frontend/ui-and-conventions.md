- **Status:** accepted
- **Last reviewed:** 2026-12-04
- **Owner:** Nebiyu
- **Implementation:** partial

# Frontend UI System, Plunk Parity & Coding Conventions

Standards governing all TypeScript, React, Tailwind CSS, and frontend test changes in `frontend/`—mirroring [`../../development/coding-standards.md`](../../development/coding-standards.md).

## 1. Visual Design System & Color-Theme Tokens

Lakio's logged-in dashboard replicates Plunk's layout ergonomics (sidebar width `256px`, spacing, typography, cards, data tables, `Cmd+K` palette) while separating **custom public pages** from the **dashboard shell**:

- **Tailwind CSS v4 (`@tailwindcss/vite`):** Configured CSS-first inside `src/styles/globals.css` using `@import "tailwindcss";` and `@theme` tokens mapped to CSS variables (`--background`, `--foreground`, `--primary`, `--primary-foreground`, `--secondary`, `--muted`, `--accent`, `--destructive`, `--border`, `--ring`, `--radius`, `--chart-1..5`).
- **Theme-token discipline (for effortless color changes):** Never hardcode brand colors inside components or feature pages. Always use semantic tokens (`bg-primary`, `text-primary-foreground`, `bg-card`, `border-border`, `text-muted-foreground`) so future brand palette updates happen in `src/styles/globals.css` alone.
- **Dark-mode readiness:** Preserve `.dark` CSS variable overrides in `globals.css` from Day 1 even if the initial P0 UI defaults to light mode.

## 2. Owned UI Primitives (`src/core/ui/`) & Shared Components (`src/core/components/`)

- **shadcn/ui ownership:** Copy-own Radix UI + `class-variance-authority` (`cva`) + `cn()` (`clsx` + `tailwind-merge`) primitives directly into `frontend/src/core/ui/` (`Button`, `Input`, `Label`, `Card`, `Dialog`, `AlertDialog`, `DropdownMenu`, `Select`, `Tabs`, `Badge`, `Table`, `Skeleton`, `Tooltip`, `Switch`, `Form`, etc.).
- **Icons, toasts & command menu:** Standardize on `lucide-react`, `sonner` (`<Toaster />`), and `cmdk` (`Cmd+K` / `Ctrl+K` quick jump across workspace pages).
- **Tables & charts (staged with features):** Introduce `@tanstack/react-table` alongside Phase 1 Audit Trail / Phase 2 Delivery Logs (`DataTable`, column visibility, pagination wrapper matching Django's `StandardPageNumberPagination` `25`/`100`), and `recharts` when Phase 2/3 Analytics & Usage charts ship.
- **Keep public bundle light:** Enable TanStack Router's `autoCodeSplitting: true` in `vite.config.ts` so `DashboardLayout` and workspace modules (`modules/accounts`, `modules/mail`, `modules/billing`) load lazily and visitors on `/`, `/login`, and `/register` never download dashboard-only charts or tables.
- **Page titles & error boundaries:** Use `<PageMeta title="..." />` (React 19 native `<title>`/`<meta>` hoisting) per route, plus a top-level `AppErrorBoundary` and `*` `NotFoundPage` fallback configured on `createRouter`.

## 3. Forms, Validation & Server Error Display

- **React Hook Form + Zod (`@hookform/resolvers/zod`):** Every mutating form defines a focused Zod schema in `features/<feature>/schemas.ts` (client UX validation only; backend DRF serializers remain authoritative).
- **Server validation parity:** On submit error (`LakioApiError` with `code === "VALIDATION_ERROR"`), call `applyServerValidationErrors(err, form.setError)` so field messages from Django's `details` appear directly under the offending input, and surface unexpected `500` errors with their copyable `request_id`.
- **Idempotency & double-submit safety:** Always bind submit button `disabled={mutation.isPending}` and show loading state (`IconSpinner`) on mutations; include explicit confirmation dialogs (`AlertDialog`) for destructive actions (`archive`, `transfer-ownership`, `delete account`, `revoke API key`, `remove member`).

## 4. Naming, Domain Vocabulary & Code Hygiene

- **Canonical glossary ([`../../product/domain-glossary.md`](../../product/domain-glossary.md)):**
  - Always name tenant concepts **`Workspace`** / `workspaceId` (never `Project` / `projectId`).
  - Always name email records **`Message`** and delivery/tracking events **`EmailEvent`** (separating from security `AuditEvent`).
  - Use **`lk_live_`** and **`lk_test_`** prefixes in API key UI copy and badges.
- **TypeScript & lint checks (`npm run check`):**
  - `tsc --noEmit` (`strict: true`, no `any`, no unguarded type assertions).
  - `eslint .` (React Hooks rules, TanStack Query lint rules if added, plus cross-module `no-restricted-imports` boundary enforcement).
  - `prettier --check .` (consistent formatting).
  - `vitest run` (unit & component tests) and `vite build` (bundle + route tree sanity).

## 5. Testing Conventions (React Testing Library + Vitest)

Every vertical feature slice under `src/modules/<module>/features/<feature>/__tests__/` tests:
1. **API / Error mapping:** Validates `400 VALIDATION_ERROR` field mapping, `403`, and `429` feedback without leaking unhandled exceptions.
2. **RBAC & Lifecycle gating:** Verifies role-restricted actions/nav items hide or disable properly (`ACCOUNTANT` vs. `DEVELOPER` vs. `VIEWER`) and `SUSPENDED` workspaces allow only the 3 `ADR-0011` recovery writes while `ARCHIVED` disables all writes.
3. **Critical user flows:** Login/verify/reset/accept-invite, workspace switching via URL, and member-removal `created-keys` checkbox selection.
