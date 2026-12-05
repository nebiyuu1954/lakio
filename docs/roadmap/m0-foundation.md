- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# M0: Foundation & Accounts

## Goal

A customer can sign up, create a workspace, invite a team with roles, and create API keys.

## Status

`done`, with one dashboard item still open (see the checklist).

## In scope

| Feature | Feature docs |
| :--- | :--- |
| Core building blocks: error format, request ids, base models | [`core/primitives.md`](../features/core/primitives.md) |
| Tenancy and permissions (shared rules) | [`../architecture/tenancy.md`](../architecture/tenancy.md); tables in the [system map](../architecture/system-map.md#accounts-tables) |
| Auth: register, verify email, log in/out, change and reset password | [`auth.md`](../features/accounts/auth.md) |
| Workspaces and their five states | [`workspaces.md`](../features/accounts/workspaces.md) |
| Invitations and roles | [`invitations.md`](../features/accounts/invitations.md) |
| Audit log | [`audit.md`](../features/accounts/audit.md) |
| API keys | [`api-keys.md`](../features/accounts/api-keys.md), [ADR-0013](../architecture/decisions/0013-api-key-lifecycle-scope-and-expiry.md) |
| Dashboard shell: login screens, workspace switcher, team page, API Keys tab, sidebar | [`../architecture/frontend/auth-and-routing.md`](../architecture/frontend/auth-and-routing.md) |
| Project skeleton and one-command checks (`python check.py`) | [`../development/local-setup.md`](../development/local-setup.md), [`../development/standards-and-testing.md`](../development/standards-and-testing.md) |


## Out of scope

Everything that sends email or touches money: M1 onward.

## Questions to decide first

None open. The decisions are ADR-0001 to ADR-0013.

## Concepts to understand

Sessions vs API keys (the two ways to log in), workspace scoping, hashing API keys with a pepper, role-based permissions, the workspace state machine. Explained in [`../development/concepts.md`](../development/concepts.md#foundations-m0).

## Risks

R9 (solo developer), from [`../product/open-questions-and-risks.md`](../product/open-questions-and-risks.md#risks).

## Exit demo

A user registers, creates a workspace, invites a `DEVELOPER`, and that developer creates an `lk_test_` key; another workspace's members can see none of it.

## Checklist

- [x] Plunk research snapshots (repository, system, auth, tenancy)
- [x] Foundational ADRs (0001–0013)
- [x] Project skeleton, Docker Compose, all quality gates in `python check.py`
- [x] Accounts models and migration
- [x] Auth endpoints and tests
- [x] Workspaces and lifecycle states, with tests
- [x] Invitations and roles, with tests
- [x] Audit log, with tests
- [x] API key management and API key authentication, with tests
- [x] API key cleanup per ADR-0013
- [x] Dashboard: auth screens, workspaces, team, API Keys tab
- [x] Dashboard: workspace sidebar navigation, with every screen restyled to match Plunk ([screen map](../architecture/frontend/plunk-screen-map.md))
- [ ] Optional manual browser pass for API keys ([manual check list](../features/accounts/api-keys.md#tests-that-prove-it)); not required for done
