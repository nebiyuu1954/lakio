- **Status:** snapshot
- **Last reviewed:** 2026-11-27
- **Owner:** unassigned
- **Inspected commit:** `7e18c178209c60b9fe130ba91b544871b91789d8` (branch `next`)

> **Not our design:** This is a snapshot of Plunk at the inspected commit. It is not our design. Do not treat it as such.

# Plunk Authorization and Multi-Tenancy Workflows

## Membership Model & Effective Roles

- **Schema (`schema.prisma:103-118, 813-817`):** `Membership` uses composite PK `@@id([userId, projectId])` with `Role` enum (`OWNER`, `ADMIN`, `MEMBER`, default `MEMBER`) and `onDelete: Cascade` on `Project`.
- **Joining & management (`Users.ts:240-245`, `Projects.ts:129-263`, `MembershipService.ts:196-307`):**
  - Creating a project creates an `OWNER` membership (`Users.ts:218-226` blocks creation if `SecurityService.userHasDisabledProject(userId)` is true).
  - Existing `ADMIN`/`OWNER` members add registered users by email (`Projects.ts:153-163`), update roles, or remove members. `MembershipService` forbids changing/removing `OWNER` (`lines 247, 291`), and `Projects.ts:252` blocks self-removal. There is no ownership-transfer endpoint.
- **Role boundaries:**
  - `requireAuth` (`auth.ts:320-327`) verifies only membership **existence** (`getMembership`), so `MEMBER` users can read/create/edit/delete contacts, templates, segments, campaigns, workflows, events, analytics, and uploads.
  - `MembershipService.requireAdminAccess` (`ADMIN` or `OWNER`) is checked only on domains (`Domains.ts:43, 142`), members (`Projects.ts:150, 204, 249`), and project settings/billing/reset/delete (`Users.ts:264-889`).

## `X-Project-Id` Resolution & Per-Resource Scoping

Dashboard requests pass `X-Project-Id` from `localStorage` (`network.ts:35-43`). Backend services isolate data at the application layer by taking `projectId` from `res.locals.auth.projectId`:

| Resource / Surface | Verified Scoping Mechanism | Source Evidence |
| :--- | :--- | :--- |
| Contacts | Composite unique `(projectId, email)`; `ContactService` filters by `projectId`; raw SQL uses parameterized `"projectId" = ${projectId}`. *(Public `/contacts/public/:id` & `/unsubscribe/:id` intentionally use UUID `Contact.id`.)* | `ContactService.ts:45-378, 853-931`, `Contacts.ts:234-361`, `Unsubscribe.ts:49-94` |
| Emails & Templates | `Actions.send` scopes templates `{id, projectId}`; `Emails` routes scope `getEmail`/`reschedule`/`cancelScheduled` by `projectId`. | `Actions.ts:238-243`, `EmailService.ts:123-183` |
| Domains | Composite unique `(projectId, domain)`; `Domains.ts` checks `domain.projectId !== auth.projectId`; `DomainService.verifyEmailDomain` rejects foreign domains (`403`). | `Domains.ts:19-28, 111, 136`, `DomainService.ts:350-389` |
| Segments & Campaigns | `SegmentService` and existing-campaign CRUD/bulk methods scope by `{id, projectId}` or `{id: {in: uniqueIds}, projectId}` *(create-time segment validation details omitted pending upstream notice)*. | `SegmentService.ts:34-420`, `CampaignService.ts:53-595` |
| Workflows | `WorkflowService` scopes workflows by `projectId` and child steps/transitions/executions by `{workflowId, workflow: {projectId}}`. | `WorkflowService.ts:25-1368` |
| Events & Analytics | `Events.track` verifies `contactId` & `emailId` belong to `auth.projectId`; `AnalyticsService` `emailScope`/`unsubscribeScope`/`clickScope` filter by `projectId`. | `Events.ts:28-46`, `AnalyticsService.ts:638-671`, `ActivityService.ts:174-248` |
| Background Workers & Queue Status | `getImportJobStatus`/`getBulkActionJobStatus` check `job.data.projectId !== projectId`; per-project jobs check `project.disabled`; `snooze-sweep` groups woken rows `byProject`. | `QueueService.ts:574, 656`, `email-processor.ts:98-192`, `scheduled-processor.ts:24-59`, `ContactService.ts:796-810` |

## Redis Authentication & Authorization Caching

| Cache Key (`keys.ts`) | Value | TTL | Invalidation & Failure Behavior |
| :--- | :--- | :--- | :--- |
| `account:id:<id>` | Full `User` JSON | `3600s` (login/signup) / `60s` (`wrapRedis`) | Deleted on verify/reset/password-change/delete (`Auth.ts:214, 342`, `Users.ts:128, 182`). |
| `account:<email>` | Full `User` JSON | `60s` | Deleted on `changePassword`/`deleteAccount` (`Users.ts:129, 183`); **omitted on `resetPassword` and `verifyEmail`**. |
| `membership:{access,admin,full}:<uId>:<pId>` | `boolean` / `Membership` | `60s` | Deleted in `MembershipService.invalidateCache()` (`addMember`, `updateRole`, `removeMember`). |
| `membership:owner:<pId>` | `{userId, email}` | `300s` | Deleted in `MembershipService.invalidateCache()`. |
| `project:{id,secret,public}:<val>` | Full `Project` JSON | `60s` | **Never invalidated anywhere in `apps/api/src`.** |
| Redis Unavailable | N/A | N/A | `wrapRedis` (`redis.ts:16-29`) has no `try/catch` DB fallback -> auth fails closed with HTTP `500`. |

## Verified Gaps & Risks

1. **Intra-project privilege escalation via `GET /users/@me/projects`:** `UserService.projects()` (`UserService.ts:106-114`) includes `project: true` without stripping `project.secret`, leaking the plaintext `sk_*` key to `MEMBER` users (who can then call admin-bypassed `sk_*` routes like `POST/DELETE /domains`).
2. **Stale Redis auth state (`60s` window):** Missing `Keys.Project.*` invalidations allow rotated keys and newly disabled projects to continue authenticating/writing for up to `60s`; missing `Keys.User.email` deletion on `Auth.resetPassword` keeps old password hashes alive for `60s` in `AuthService.verifyCredentials`.
3. **`Projects.ts` middleware mismatch:** `Projects.ts:18-264` uses `requireAuth` (allowing `sk_*` with `userId = undefined` and reading `X-Project-Id` instead of `req.params.id`) while calling `MembershipService.requireAccess(auth.userId!, id)`. Calling with `Bearer sk_*` crashes on `userId = undefined`, and passing an active `X-Project-Id` bypasses `requireAuth`'s disabled-project check on `:id`.
4. **`EmailService` private helper trust boundary (needs verification for future callers):** `EmailService.sendTransactionalEmail` (`EmailService.ts:57-66`) looks up `templateId` and `contactId` by primary key without `projectId`, relying on callers (`Actions.send`) to have validated ownership beforehand.

## How to Reproduce

Inspected in `apps/api/src/middleware/auth.ts`, `apps/api/src/services/{MembershipService,ProjectService,UserService,ContactService,DomainService,CampaignService,WorkflowService,SegmentService,TemplateService,EmailService,EventService,ActivityService,AnalyticsService,QueueService,SecurityService}.ts`, `apps/api/src/services/keys.ts`, `apps/api/src/database/redis.ts`, `apps/api/src/controllers/{Projects,Domains,Users,Contacts,Events,Unsubscribe,Webhooks}.ts`, and `apps/api/src/jobs/*.ts`.
