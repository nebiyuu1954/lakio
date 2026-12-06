- **Status:** accepted
- **Last reviewed:** 2026-12-06
- **Owner:** Nebiyu

# M4: Money

## Goal

Workspaces prepay in birr, every send is paid for exactly once, and finance staff get VAT invoices.

## Status

`not started`.

## In scope

| Feature | What the user gets | App | Feature file |
| :--- | :--- | :--- | :--- |
| ETB wallet and ledger | A prepaid balance with a permanent history of every credit and charge. | `billing` | `features/billing/wallet.md` |
| Pricing | ETB price per 1,000 emails, stored so old invoices never change. | `billing` | `features/billing/pricing.md` |
| Receipt top-ups | `ACCOUNTANT` or `ADMIN` uploads a CBE/Telebirr receipt; platform staff approve it in Django Admin; the wallet is credited exactly once. | `billing` | `features/billing/receipt-top-ups.md` |
| Quota reserve / commit / release | Each send reserves credit, is charged when SES accepts it, and is refunded if it fails. Replaces the M1 stub. | `billing`, `mail` | `features/billing/quota.md` |
| VAT invoices | Sequential invoices with the customer's TIN and VAT details. | `billing` | `features/billing/invoices.md` |
| Dashboard: Billing page | Balance, top-up form and history, invoices. | frontend | in the billing files |

## Out of scope

| Item | Where it went |
| :--- | :--- |
| Chapa automatic top-ups | v2 |
| Direct Telebirr API | v3 |
| Staff notification of new top-ups | Scope question `SC-5` |

## Questions to decide first

`EM-2`, `BL-1`, `BL-2`, `BL-3`, `BL-4`, `BL-5`, `BZ-1`.

## Concepts to understand

A ledger (why balances are calculated from entries, never edited); locking a database row so two sends cannot spend the same birr; reservations; why invoices copy prices instead of pointing to them; private file storage and signed links.

## Risks

R2 (USD vs ETB), R6 (fake receipts). Background: [pricing and margins](../research/market/pricing-and-margins.md) and [Ethiopian payments, VAT, and withholding](../research/market/ethiopia-economics-and-compliance.md).

## Exit demo

A receipt top-up is approved, sends consume balance, and a failed send releases it.

## Checklist

- [ ] Decide the questions above (`BZ-1` needs the External track's AWS payment answer)
- [ ] Write the feature files listed above
- [ ] Wallet and ledger, with tests
- [ ] Pricing stored with history
- [ ] Receipt upload (private storage) and staff approval, credited once, with tests
- [ ] Quota reserve / commit / release replacing the stub, with tests including crashed workers
- [ ] Zero-balance behavior, with tests
- [ ] VAT invoices, with tests
- [ ] Dashboard: Billing page
- [ ] Exit demo works
- [ ] Security checklist reviewed for billing changes
