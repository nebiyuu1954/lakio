- **Status:** accepted
- **Last reviewed:** 2026-12-11
- **Owner:** Nebiyu
- **Implementation:** partial

# Plunk Screen Map

Which Plunk screen or part each logged-in Lakio screen mirrors, and what changes for Lakio. The rule is [ADR-0015](../decisions/0015-dashboard-mirrors-plunk-with-own-code.md): **copy the look and behavior closely, write our own code, never paste Plunk's code.** Plunk paths are under `plunk/apps/web/src/` (commit `7e18c17`).

## How to build a screen

1. Open the Plunk screen named below and note its layout, sections, components, wording, empty and loading states, and what happens on each click.
2. Write Lakio's screen from scratch with `src/core/ui/` (shadcn/ui) and `src/core/components/`. Match sizes, spacing, and weights from [`technology-and-ui.md`](technology-and-ui.md).
3. Apply Lakio's rules on top: workspace in the URL, role and workspace-state gating ([`auth-and-routing.md`](auth-and-routing.md)), ETB money, test vs live keys.
4. Compare both screens side by side (desktop and 390 px) before calling it done. Note any deliberate difference in the table below.

## Screens

| Lakio screen | Mirrors Plunk | What changes for Lakio | When |
| :--- | :--- | :--- | :--- |
| Workspace layout and sidebar | `components/DashboardLayout.tsx` | Workspace switcher with role badge and status dot; Lakio's mail links; **Soon** rows for unshipped screens | Built (M0) |
| Overview | `pages/index.tsx`: greeting, stat cards, quick start, recent activity | Status banner instead of `HomeNotice`; stat cards show status, role, members, keys until delivery stats arrive (M3); quick start is verify domain (Soon) → create API key → invite team → go live; recent activity shows audit events until sending ships | Built (M0); stats in M3 |
| Logs (sent messages) | `pages/activity/index.tsx` with `ActivityFeed`, `ActivityItem` | Messages and their delivery events; filters by status, domain, and key; `ACCOUNTANT` never sees it | Built (M2: status filter and search); key and domain filters in M3 |
| Message detail and preview | `components/EmailPreviewModal.tsx` | Event timeline (queued → sent → delivered/bounced) next to the preview; HTML shown in a locked-down frame; `VIEWER` sees the timeline only ([logs](../../features/mail/logs.md)) | Built (M2) |
| Sandbox Inbox | No direct screen; built from the Activity list plus `EmailPreviewModal` | Shows emails sent with `lk_test_` keys; nothing reaches SES | M3 |
| Delivery stats | `pages/analytics/index.tsx`, `components/analytics/` (overview and deliverability tabs) | Delivery, bounce, and complaint rates only; engagement tabs wait for v2 | M3 |
| Domains | `components/DomainsSettings.tsx` (a Settings tab in Plunk) | DNS records to copy, verification status (`PENDING`, `VERIFIED`, `DEGRADED`, `FAILED`); a Settings tab like Plunk's ([UI-1](../../product/open-questions-and-risks.md#m1-first-email)) | Built (M1) |
| Suppressions | Plunk's list pages (`components/data-table/`) | Per-workspace bounce, complaint, and manual blocks; remove or add an address ([suppressions](../../features/mail/suppressions.md)) | Built (M2) |
| Webhooks | Plunk's list and settings card patterns | Endpoints, signing secret shown once, delivery attempts | M3 |
| Settings page frame | `pages/settings/index.tsx`: title, tab list with icons, one card per section | Tabs filtered by role ([`auth-and-routing.md`](auth-and-routing.md#what-each-role-sees)) | Built (M0) |
| Settings → General | Settings `general` tab | Rename, submit for review, transfer ownership, archive (danger zone card) | Built (M0) |
| Settings → Team & Invites | `components/TeamSettings.tsx` | Five roles, pending invites, choosing which keys to revoke when removing a member | Built (M0) |
| Settings → API Keys | `components/ApiKeyDisplay.tsx` (Plunk shows one project key) | Many keys in a table with environment, scope, expiry; the copy-once secret dialog uses `ApiKeyDisplay`'s look | Built (M0) |
| Settings → Audit Trail | No Plunk equivalent; uses Plunk's table and filter look | Who changed what, filtered by action | Built (M0) |
| Settings → Billing | `components/BillingConsumption.tsx`, `BillingInvoices.tsx`, `BillingLimits.tsx`, `UnpaidInvoiceBanner.tsx` | Prepaid ETB wallet, receipt upload for bank transfers, VAT invoices; a low-balance banner replaces the unpaid-invoice banner | M4 |
| Settings → Reputation | `components/SecuritySettings.tsx` (bounce and complaint rate cards) | Same cards per workspace, with the automatic pause thresholds | M5 |
| Account | `pages/account/index.tsx`: profile card, password card, project list, danger zone | Workspaces list with roles; delete account blocked while owning a workspace | Built (M0) |
| Create workspace | `pages/projects/create.tsx` | Starts in `SANDBOX` | Built (M0) |
| Developer onboarding | `pages/onboarding/developer.tsx` | First key, test send to the Sandbox Inbox, code snippet | M3 |
| Quick-jump menu (`Cmd+K`) | `components/CommandPalette.tsx` | Lakio's screens and workspaces only | M3 |
| Contacts, Segments, Campaigns, Templates | `pages/contacts`, `segments`, `campaigns`, `templates` | Marketing features | v2 |
| SMTP settings, Data settings | `components/SmtpSettings.tsx`, `DataManagementSettings.tsx` | SMTP relay and custom contact fields | v2 |
| Workflows | `pages/workflows`, `components/WorkflowBuilder.tsx` | Automation | v3 |

## Shared parts

| Lakio part (`src/core/` unless noted) | Mirrors Plunk | When |
| :--- | :--- | :--- |
| `PageHeader` | The page title block used on every Plunk page | Built |
| `EmptyState`, `LoadingState`, skeletons | `packages/ui` molecules `EmptyState`, `LoadingState`, atom `Skeleton` | Built |
| `ConfirmDialog` | `packages/ui` molecule `ConfirmDialog` | Built |
| `CopyButton` | Copy controls in `ApiKeyDisplay` | Built |
| `PaginationControls` and table | `components/data-table/` | Built (simple) |
| Data table with search, filter pills, column options, bulk actions | `components/data-table/` (`DataTable`, `SearchInput`, `FilterPill`, `FacetedFilterMenu`, `BulkActionBar`, `NoResultsState`) | M2–M3 |
| Sticky save bar for unsaved changes | `packages/ui` molecule `StickySaveBar` with `useBeforeUnload` | When a long settings form needs it |
| Animated stat numbers | `components/AnimatedNumber.tsx` | M3 |
| Segmented control | `components/Segmented.tsx` | M3 |
| Key–value editor (headers, metadata) | `components/KeyValueEditor.tsx` | M2 |
| Workspace status banner (`accounts` module) | `components/HomeNotice.tsx` | Built |

## Deliberate differences (checked 2026-12-06)

Every built screen was compared with its Plunk screen at desktop and 375 px width. These differences remain on purpose:

- **Account page has no sidebar.** Plunk shows it inside the dashboard; Lakio's `/account` sits outside any workspace, so it has a "Back to workspaces" link instead.
- **Removing a member** is an icon button on the row, not a "⋯" menu.
- **`Cmd+K` hint and Documentation link** in the sidebar wait for the quick-jump menu and the docs site (M3).
- **Avatars** use the brand color, not Plunk's per-user gradient.
- **Overview stats** show workspace facts until delivery numbers exist; trend chips and animated numbers come with M3.

## Open question

None open. Domains placement was settled as [UI-1](../../product/open-questions-and-risks.md#m1-first-email): a Settings tab.
