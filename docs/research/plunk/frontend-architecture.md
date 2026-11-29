- **Status:** snapshot
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned
- **Inspected commit:** `7e18c178209c60b9fe130ba91b544871b91789d8` (branch `next`)

> **Not our design:** This is a snapshot of Plunk at the inspected commit. It is not our design. Do not treat it as such.

# Plunk Frontend Architecture

Plunk's dashboard (`apps/web`) is built with **Next.js Pages Router**, **SWR**, **React Hook Form + Zod (`@plunk/shared`)**, `nuqs` URL query state, and UI components from `@plunk/ui` (`apps/web/package.json`, `apps/web/src/pages/_app.tsx:1-195`). It contains no direct database queries; all data flows over HTTP to `apps/api`.

## Application Root & Route Guards

In `apps/web/src/pages/_app.tsx:120-195`:

- `WithProviders` wraps the tree in `NuqsAdapter`, global `SWRConfig` (`fetcher: (url) => network.fetch('GET', url)`, `shouldRetryOnError: false`), `DefaultSeo`, and `ActiveProjectProvider`.
- `AuthGuard` (`_app.tsx:59-89`) calls `useUser()` (`GET /users/@me`). Unauthenticated users on non-public routes (outside `/auth/login`, `/auth/signup`, `/auth/reset-password`, `/auth/verify-email`, `/unsubscribe`, `/subscribe`, `/manage`) are redirected to `/auth/login`.
- `ProjectGuard` (`_app.tsx:91-114`) calls `useProjects()` (`GET /users/@me/projects`). Users with zero projects are redirected to `/projects/create` unless visiting `/projects/create` or `/account`.

## Active Project Identification & API Client

- **Project selection (`ActiveProjectProvider.tsx:18-77`, `activeProject.ts:13-24`):** After `useProjects()` resolves, `pickActiveProject(projects, localStorage.getItem('activeProjectId'))` selects the stored project if still valid or falls back to `projects[0]`, persists `activeProjectId` in `localStorage`, and triggers `mutate(() => true)`. Switching projects in `DashboardLayout.tsx:107-147` updates `localStorage` and invalidates all SWR keys.
- **HTTP client (`network.ts:26-118`):** `network.fetch()` and `network.upload()` prepend `API_URI` (`apps/web/src/lib/constants.ts:5`), read `localStorage.getItem('activeProjectId')` on every call, set `X-Project-Id` if non-null, pass `credentials: 'include'` (carrying the `next_token` cookie), and redirect to `/auth/verify-email` when `res.error?.code === 'EMAIL_VERIFICATION_REQUIRED'`.

## Known Project-Selection Race Condition

As documented explicitly in `ActiveProjectProvider.tsx:22-43` and `activeProject.ts:6-12`:

- `activeProject` state starts `null` until `useProjects()` finishes, yet mounted page hooks (such as `useDashboardStats.ts:21-41` calling `/activity/stats`, `/contacts?limit=1`, `/campaigns?page=1&limit=1`) issue SWR requests immediately on mount.
- Those initial requests go out **without `X-Project-Id`** (or with a stale ID from a prior session) and fail with `400`/`403` because `SWRConfig` sets `shouldRetryOnError: false`.
- `ActiveProjectProvider` works around this by calling `mutate(() => true)` after writing `activeProjectId`, whereas newer hooks such as `useAnalyticsData()` (`useAnalytics.ts:99-108`) pass a `null` SWR key until `activeProject` is populated and embed `activeProject.id` in the cache key.

## How to Reproduce

Inspected directly in `apps/web/src/pages/_app.tsx`, `apps/web/src/lib/network.ts`, `apps/web/src/lib/activeProject.ts`, `apps/web/src/lib/contexts/ActiveProjectProvider.tsx`, `apps/web/src/lib/hooks/useDashboardStats.ts`, `apps/web/src/lib/hooks/useAnalytics.ts`, `apps/web/src/lib/hooks/useUser.ts`, `apps/web/src/lib/hooks/useProject.ts`, and `apps/web/src/components/DashboardLayout.tsx`.
