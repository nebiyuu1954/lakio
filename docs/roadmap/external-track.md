- **Status:** accepted
- **Last reviewed:** 2026-12-11
- **Owner:** Nebiyu

# External Track

## Goal

Every business and admin dependency that code cannot solve is ready before the milestone that needs it.

## Status

`waiting`: a card problem is blocking the AWS account (and possibly the domain purchase). Coding continues against stand-ins (question `IN-8`); restart here as soon as the card works, beginning with the production access request, because AWS can take days to answer. It runs alongside M1–M6.

## In scope

| Item | Why it matters | Needed before |
| :--- | :--- | :--- |
| AWS account, SES sandbox, one verified test domain, one test send | Proves the account works; M1 is built against the sandbox. | M1 |
| Choose the SES region | Affects latency and which SES features exist. | M1 |
| AWS budget alerts | Catches runaway costs early. | M1 |
| Lakio's own sending domain and DNS | Lakio's own system emails and product domain. | M1 |
| Request SES production access | Without it, only verified addresses receive mail. | M1 exit demo to any Gmail address |
| A way to pay AWS in USD | AWS bills in dollars; revenue arrives in birr. | M4 pricing |
| Business registration, TIN, VAT | Needed to sell and issue VAT invoices. | M6 |
| Personal data protection check | Where recipient data may live and for how long. | M6 |

**Rule for every domain Lakio's own team uses in SES** (the test domain, Lakio's sending domain, any later one): add it to `MAIL_RESERVED_DOMAINS` in the server settings **before** verifying it in SES. Lakio replaces an SES identity that no workspace holds, so an unlisted Lakio domain could be added by a customer and wiped (`SEC-2`).

## Out of scope

Code. Anything here that turns into a feature moves to a milestone.

## Questions to decide first

`IN-2` (SES region), and the pricing input for `BZ-1`, in [`../product/open-questions-and-risks.md`](../product/open-questions-and-risks.md).

## Concepts to understand

What the SES sandbox is and what production access unlocks; SES sending limits (daily quota and per-second rate); why AWS cares about bounce and complaint rates.

## Risks

R1 (SES access), R2 (USD vs ETB), R3 (legal setup), R5 (data protection), R10 (AWS costs), from [`../product/open-questions-and-risks.md`](../product/open-questions-and-risks.md#risks).

## Exit demo

SES production access granted, AWS paid without a problem for one month, and the business can issue a VAT invoice.

## Checklist

- [ ] AWS account created, budget alerts set
- [ ] SES region chosen (`IN-2`)
- [ ] Test domain added to `MAIL_RESERVED_DOMAINS`, then verified in the SES sandbox; one test email sent
- [ ] Lakio sending domain registered, added to `MAIL_RESERVED_DOMAINS`, and DNS set up
- [ ] SES configuration set with an SNS event destination; SNS topic in `AWS_SNS_TOPIC_ARNS`; HTTPS subscription to `/webhooks/ses/` confirmed ([SES feedback](../features/mail/ses-feedback.md))
- [ ] SES production access requested (use case: bounce/complaint handling, opt-in policy, KYC, auto-pause)
- [ ] SES production access granted
- [ ] USD payment method for AWS working
- [ ] Business registration, TIN, and VAT requirements confirmed and done
- [ ] Data protection obligations confirmed and written down
