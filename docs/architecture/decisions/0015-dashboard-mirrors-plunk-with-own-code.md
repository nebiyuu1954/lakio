- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# ADR-0015: The Logged-In Dashboard Mirrors Plunk, Written With Our Own Code

- **Status:** Accepted (extends [ADR-0012](0012-frontend-stack-and-structure.md))
- **Date:** 2026-12-06

## Context

The owner wants every screen after login, for every role, to stay very close to Plunk's dashboard: same sidebar, screen layouts, tables, cards, dialogs, empty states, and flows, adapted to Lakio's workspaces, five roles, and ETB billing. Public pages (landing, login, register) stay Lakio's own design.

Plunk's code is licensed under the **GNU AGPL-3.0** (`plunk/LICENSE`). Under the usual reading of that license, copying its code into Lakio would require releasing all of Lakio's source under AGPL to every user of the hosted service. Keeping Lakio private while copying the code would break Plunk's license. A layout or design idea is generally not protected by copyright; the code that implements it is. (This is the common reading, not legal advice.)

Plunk's UI building blocks (`packages/ui`) are largely based on shadcn/ui, which is MIT-licensed. Lakio already uses shadcn/ui on the same Radix base.

## Decision

1. **Mirror the experience, not the code.** Logged-in screens copy Plunk's look and behavior closely: layout, spacing, typography, component choice, wording style, empty and loading states, and flows. Differences come only from Lakio's own needs (workspaces in the URL, roles, workspace states, ETB billing, the Sandbox Inbox).
2. **Never copy Plunk source code** (TypeScript, JSX, CSS, class lists copied as text, or assets) into Lakio. Study a Plunk screen, then write Lakio's version from scratch on shadcn/ui (MIT) and Lakio's own `core/` components.
3. **Plunk is the reference for every new screen.** Each Lakio screen names the Plunk screen it mirrors in [`plunk-screen-map.md`](../frontend/plunk-screen-map.md), so reviewers can compare them side by side.
4. **Where Plunk and Lakio disagree on rules** (security, tenancy, roles), Lakio's rules win; the screen still keeps Plunk's visual pattern.

## Consequences

- The dashboard feels like Plunk while Lakio remains closed-source and free of AGPL obligations.
- Building a screen takes a little longer than pasting: it means reading Plunk's screen and rewriting it.
- Visual details (sizes, weights, spacing) follow Plunk's choices, recorded in [`technology-and-ui.md`](../frontend/technology-and-ui.md).

## Rejected alternatives

| Option | Why not |
| :--- | :--- |
| Copy Plunk's components and keep Lakio private | Breaks Plunk's AGPL license; legal risk for a paid business |
| Copy the code and release Lakio under AGPL | Anyone, including competitors, could legally run Lakio; the owner chose to keep it private |
| Ask Plunk for a commercial license | Slower and uncertain; not needed when the look can be rebuilt |
| Design a different dashboard | The owner wants Plunk's proven, familiar experience |
