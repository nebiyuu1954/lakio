- **Status:** snapshot
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** "Local Email Gateway Blueprint" research report, November 2026 (Revision 2)

> **Research, not decisions.** This folder keeps the market, pricing, and Ethiopia research that came before Lakio's design. Prices, exchange rates, tax rules, and AWS terms change often: check them again before building on them. What Lakio decided lives in [`docs/architecture/decisions/`](../../architecture/decisions/README.md) and [`docs/roadmap/`](../../roadmap/README.md).

# Market Research

The research behind Lakio: who else resells Amazon SES, what they charge, what sending really costs, and the Ethiopian money, tax, and legal facts that shape the business. It was first written as one long report, the "Local Email Gateway Blueprint" (November 2026). Its research parts are kept here, split by topic; its build plan has since been replaced by the rest of the docs (see below).

## Which file to read

| File | What is in it | Read it when |
| :--- | :--- | :--- |
| [`competitors.md`](competitors.md) | What Resend, Plunk, Loops, EmailOctopus, and MailBluster offer; features they all share; 12 unusual features worth knowing; a coverage chart | Planning v2 or v3, or checking what customers will expect |
| [`website-structure/`](website-structure/README.md) | How ten competitors' public websites are built: homepage sections, header and footer links, and every page (researched December 2026) | Planning Lakio's public website |
| [`feature-difficulty.md`](feature-difficulty.md) | 20 features ranked by build difficulty and importance in Addis Ababa, and where each lands in Lakio's roadmap | Scoping a milestone or a scope question |
| [`pricing.md`](pricing.md) | Every competitor's plans and price steps, what Amazon SES costs underneath, and each competitor's margin (researched December 2026) | Setting birr prices in [M4](../../roadmap/m4-money.md), or `BZ-1` |
| [`ethiopia-economics-and-compliance.md`](ethiopia-economics-and-compliance.md) | Exchange rates, payment rails (Chapa, CBE, Telebirr), VAT, withholding, e-invoicing, protecting the AWS account, data protection law, sample birr tiers | [M4](../../roadmap/m4-money.md) (money and invoices) and [M5](../../roadmap/m5-ops-and-abuse.md) (abuse and reputation) |
| [`sources.md`](sources.md) | The 180+ works cited; numbers match the `[n]` markers | Checking a fact before relying on it |
| [`pricing-and-margins.md`](pricing-and-margins.md) | Superseded November 2026 pricing snapshot, kept as history | Only to see what changed |

## Main takeaways

- **The model is proven.** Five companies run profitable businesses reselling SES. Locally, Lakio solves two problems foreign vendors do not: mail from shared local hosting lands in spam, and paying in dollars is hard for Ethiopian businesses.
- **Sending costs Lakio about $0.11 per 1,000, and about $0.27 with a 1 MB PDF.** Amazon charges $0.10 per 1,000 plus a fee for data, so attachments, not volume, change the cost. Servers and staff are fixed monthly costs on top ([pricing](pricing.md)).
- **Birr pricing still leaves room.** SES-based competitors keep 71% to 98% of their price after paying Amazon. The sample tiers from 140 ETB down to 60 ETB per 1,000 earn more than first modelled on plain mail, but much less if every email carries a PDF ([pricing](pricing.md)).
- **The AWS account is the biggest risk.** AWS reviews an account at 5% bounces or 0.1% complaints and can pause it at 10% or 0.5%. One careless customer can stop sending for everyone, so per-customer limits and vetting are essential ([risk R4](../../product/open-questions-and-risks.md)).
- **Tax and data rules need storing, not hard-coding.** 15% VAT, 3% withholding above ETB 10,000, e-invoicing for large taxpayers, and cross-border data transfer rules. Confirm each with a local accountant or lawyer.

## Where the research and Lakio's decisions differ

The report made suggestions that Lakio later decided differently. The decision wins:

| The report suggested | Lakio decided | Where |
| :--- | :--- | :--- |
| Chapa first for payments | Bank and Telebirr receipt top-ups first (M4); Chapa in v2; direct Telebirr API in v3 | [M4](../../roadmap/m4-money.md), [vision](../../product/vision.md) |
| SMTP relay, templates, and scheduled sends in the first release | SMTP relay and templates in v2; scheduled sends proposed for v2 | [versions](../../product/versions.md), [v2](../../roadmap/v2.md) |
| Roles Admin, Developer, Accountant, Viewer | Adds an Owner role, exactly one per workspace | [ADR-0008](../../architecture/decisions/0008-workspace-ownership-and-lifecycle.md) |
| `eg_live_` key prefix | `lk_live_` and `lk_test_` | [ADR-0010](../../architecture/decisions/0010-lakio-naming-and-key-prefixes.md) |
| Idempotency keys in Redis | A PostgreSQL table, so retries survive restarts | [CLAUDE.md](../../../CLAUDE.md) architecture rule 3, [M2](../../roadmap/m2-reliable-delivery.md) |
| Django REST Framework or Django Ninja | Django REST Framework | [ADR-0004](../../architecture/decisions/0004-api-framework.md) |
| Reuse Plunk's dashboard | Our own code that mirrors Plunk's look | [ADR-0015](../../architecture/decisions/0015-dashboard-mirrors-plunk-with-own-code.md) |
| Phase 1/2/3, then P0/P1/P2 | Milestones M0 to M6, then v2 and v3 | [roadmap](../../roadmap/README.md) |
| One SES tenant per workspace | Still open; evaluated in M5 | [open questions](../../product/open-questions-and-risks.md) |

## What happened to the build plan

The report's "Build Plan (Revision 2)" was the starting point for the docs that now own each part, so it is not copied here:

| Build plan section | Now lives in |
| :--- | :--- |
| Decisions locked, the three Django apps, build rules | [ADR-0001](../../architecture/decisions/0001-modular-monolith.md) and the other ADRs; [backend structure](../../architecture/backend/application-structure.md) |
| Foundation documents | `docs/architecture/`, [`docs/development/`](../../development/standards-and-testing.md), and the ADR log |
| Stack | [backend technology](../../architecture/backend/technology.md) |
| Roadmap, launch sequence, non-goals | [`docs/roadmap/`](../../roadmap/README.md) and [versions](../../product/versions.md); milestones have no dates |
| Weekly routine and rules for working with Claude | [CLAUDE.md](../../../CLAUDE.md) sections 1 and 2, the [session routine](../../roadmap/README.md#how-a-working-session-runs), and the explain-back rule in [CONTRIBUTING.md](../../../CONTRIBUTING.md) |
| The nine rules that shape the architecture | [CLAUDE.md](../../../CLAUDE.md) section 5 |
| What to take from Plunk | [`docs/research/plunk/`](../plunk/README.md) |
| Risks | [open questions and risks](../../product/open-questions-and-risks.md) |

One part has no other home, so it is kept here. The report's effort estimates, for a solo developer working with Claude Code (learning included):

| Scope | Hours | At 30 hours a week |
| :--- | :--- | :--- |
| Sellable first release (accounts, sending, feedback, domains, money, SMTP, ops) | 570–960 | 6–9 months |
| Plus templates, contacts, campaigns, webhooks ("Resend-like") | 900–1,450 total | 9–14 months |
| Plus workflows, inbound, SDKs ("Plunk parity") | 1,500–2,500 total | 11–18 months |

The report advised planning on 30 hours a week rather than 40, and treated Claude Code as a 1.2–1.4x speed-up, not 3x.

The report's first version (Revision 1) proposed seven Django apps, separate database schemas, JWT keys for a future .NET auth service, and an API gateway. All of these were rejected; [ADR-0001](../../architecture/decisions/0001-modular-monolith.md) records why.
