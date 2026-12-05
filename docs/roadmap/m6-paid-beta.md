- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# M6: Paid Beta & v1 Security Audit

## Goal

Real Ethiopian customers pay for and rely on Lakio, and v1 has passed a full security audit.

## Status

`not started`.

## In scope

| Item | What it means |
| :--- | :--- |
| Onboard beta users | 5–10 developers or offices sign up, top up with receipts, pass go-live review, and send live. |
| v1 security audit | Full audit with `security-audit-skill` against [`../development/security-guidelines.md`](../development/security-guidelines.md); every confirmed finding fixed. |
| Feedback into v2 | Beta feedback sets the order of v2 work. |

## Out of scope

Every v2 feature ([`v2.md`](v2.md)). No v2 work starts until this milestone is done.

## Questions to decide first

`SC-4` (two-factor login) and `SC-6` (landing page and docs site) in [`../product/open-questions-and-risks.md`](../product/open-questions-and-risks.md).

## Concepts to understand

How a security audit works (threat model, findings, severity, fixes); collecting and prioritizing user feedback.

## Risks

R1, R2, R3, R5 must be closed or accepted before onboarding; review the whole register.

## Exit demo

5–10 paying users, and the v1 security audit findings resolved.

## Checklist

- [ ] External track done (production access, AWS payment, registration and VAT, data protection)
- [ ] Decide `SC-4` and `SC-6`
- [ ] Run the v1 security audit
- [ ] Fix every confirmed finding, with tests
- [ ] Onboard 5–10 paying users
- [ ] Collect feedback and order v2
