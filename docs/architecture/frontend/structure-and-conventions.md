- **Status:** accepted
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Implementation:** partial

# Frontend: Structure and Conventions

The dashboard and public pages are one **React 19 + Vite + TypeScript + Tailwind CSS v4** single-page app in `frontend/`, managed with `npm` ([ADR-0012](../decisions/0012-frontend-stack-and-structure.md)). It mirrors the backend's layout so a feature lives in matching places on both sides. How it talks to the backend, logs in, and routes is in [`auth-and-routing.md`](auth-and-routing.md).

## The main ideas

1. **One origin with Django.** The browser only talks to one address; `/api/*` goes to Django. Session and CSRF cookies just work, with no cross-origin setup.
2. **Typed API calls generated from the backend.** The backend's OpenAPI schema becomes TypeScript types, so a backend change that breaks the dashboard fails the type check.
3. **The workspace is in the URL** (`/workspaces/$workspaceId/...`), so each browser tab works on its own workspace.
4. **Custom public pages, Plunk-style dashboard.** Landing, login, register, verify, reset, and accept-invite pages are Lakio's own design; every logged-in screen mirrors Plunk's dashboard closely, written with our own code ([ADR-0015](../decisions/0015-dashboard-mirrors-plunk-with-own-code.md), [screen map](plunk-screen-map.md)).
5. **Same feature slices as the backend:** `src/modules/{accounts,mail,billing}/features/<feature>/`.

### Where Lakio differs from Plunk's dashboard

| Plunk | Lakio |
| :--- | :--- |
| Next.js with SWR | Vite, TanStack Router, TanStack Query |
| Active project in browser storage and an `X-Project-Id` header | Workspace only from the URL |
| Shared TypeScript validation packages | Types generated from Django's OpenAPI schema |
| Simple member roles | Five roles and five workspace states |

## Folder layout

```text
frontend/src/
├── main.tsx          app start
├── styles/           Tailwind theme tokens (colors live here only)
├── app/              router, route map (routes.ts), providers, layouts   ← mirrors backend/config/
├── core/             shared code with no business logic                 ← mirrors backend/core/
│   ├── api/          generated types, API client, CSRF, error class, uploads
│   ├── ui/           owned shadcn/ui building blocks (Button, Dialog, Table…)
│   ├── components/   generic patterns (DataTable, PageHeader, CopyButton…)
│   ├── hooks/, lib/  small helpers (formatting, env, query client)
└── modules/          one folder per backend app                         ← mirrors backend/apps/
    ├── public/       landing page
    ├── accounts/     auth, workspaces, invitations, members, audit, API keys
    ├── mail/         domains (M1); logs, suppressions (M2); webhooks later
    └── billing/      placeholder until M4
```

Inside each module:

```text
modules/<module>/
├── index.ts          the only thing other modules may import   ← like facade.py
├── lib/              module helpers (role map, lifecycle, navigation)
├── components/       widgets shared inside the module (WorkspaceLayout, WorkspaceSidebar)
└── features/<feature>/
    ├── api.ts        typed calls and cache keys
    ├── hooks.ts      data hooks (queries and mutations)
    ├── schemas.ts    form validation
    ├── components/   dialogs, forms, tables
    ├── pages/        screens, mapped in app/routes.ts
    └── __tests__/    tests for this slice
```

Create only the files a feature uses. `marketing` and `workflows` modules are added only when their backend apps exist (v2, v3).

## Boundaries

- Other modules import a module only through its `index.ts`, never its insides. Screens (`pages/`) are never re-exported there, so each screen still loads only when visited.
- `core/` never imports from `modules/` or `app/`.
- Both rules are enforced by ESLint in `npm run check`, mirroring `import-linter` on the backend.

**Where a component goes** (move it up only when a second feature needs it):

1. `core/ui/`: plain building blocks.
2. `core/components/`: generic app patterns.
3. `modules/<module>/components/`: knows about the module's domain.
4. `features/<feature>/components/`: used by one feature (the default).

## Look and feel, tools, and forms

Every tool choice and the UI rules (colors, font, text sizes, buttons, icons, toasts, forms, loading and empty states, small screens) are in [`technology-and-ui.md`](technology-and-ui.md). The public website's rules (larger type, page hierarchy, header, footer, code samples) are in [`website-ui.md`](website-ui.md).

## Naming

Follow the [glossary](../../product/domain-glossary.md): `Workspace` / `workspaceId` (never project), `Message` and `EmailEvent` for email records (never mixed with `AuditEvent`), and `lk_live_` / `lk_test_` in key labels.

## Checks and tests

`npm run check` runs the type check (strict, no `any`), ESLint (including the boundary rules), Prettier, Vitest, and a production build. The root `python check.py` runs it too.

Each feature's tests cover:

1. Error handling: field errors, `403`, and `429` feedback.
2. Role and state gating: actions hidden or disabled per role; only the recovery actions while `SUSPENDED`; nothing while `ARCHIVED`.
3. Key flows: login, verify, reset, accept invite, switching workspace by URL, choosing keys to revoke when removing a member.
