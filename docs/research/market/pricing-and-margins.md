- **Status:** superseded
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** "Local Email Gateway Blueprint" research report, November 2026 (Revision 2)

> **Superseded on 2026-12-16** by [`pricing.md`](pricing.md), which re-checks every price, replaces the cost model below, and adds Postmark, Mailgun, SendGrid, Brevo, and useSend. Kept as history; do not build on it.

> **Research, not decisions.** Prices, exchange rates, tax rules, and AWS terms here were true when researched (November 2026) and change often. Check them again before building on them. What Lakio decided lives in [`docs/architecture/decisions/`](../../architecture/decisions/README.md) and [`docs/roadmap/`](../../roadmap/README.md). Numbers in square brackets point to [`sources.md`](sources.md).

# Pricing and Margins

What the five competitors charge, what sending really costs on Amazon SES once everything is counted, and the margins that leaves. Useful for setting Lakio's birr prices in [M4](../../roadmap/m4-money.md).

## Pricing Comparison and Margin Analysis: $0.10 AWS SES vs. Realistic Operating Margins

All five benchmark businesses are privately held and do not publish audited gross margin statements; therefore, the margins below are derived by comparing each company's published 2026 pricing against official 2026 AWS SES rates and an explicit variable-cost model.

### Published 2026 Pricing Across All Five Businesses

| Business | Pricing Model | Free Tier | Key Paid Tiers (2026 Published Rates) | Overage / Add-Ons |
| :---- | :---- | :---- | :---- | :---- |
| **Resend** [30] | Volume-tiered (Transactional) + Separate Contact-tiered (Marketing) | 3,000 emails/mo (100/day), 3 domains, 3 inboxes | **Transactional:** Pro 50k ($20), Pro 100k ($35), Scale 100k ($90), Scale 500k ($350), Scale 1M ($650), Scale 2.5M ($1,150). **Marketing (unlimited sends):** 5k contacts ($40), 10k ($80), 50k ($250), 100k ($450). | Overages: $0.90/1k (Pro/Scale 100k) down to $0.46/1k (Scale 2.5M). Dedicated IP $30/mo; +100 domains $20/mo; SSO $150/mo; extra inbox $1/mo; automations $0.0015/run after 10k. |
| **Plunk** [57] | Pay-As-You-Go (Cloud) or Free Open-Source Self-Host | 1,000 emails/mo, unlimited contacts, branding | **Cloud:** Flat $0.001 per email (**$1.00 / 1,000 emails**), unlimited contacts, all features included (50k = $50, 100k = $100, 1M = $1,000). | No feature tiers or add-ons; optional spend cap. Self-hosted = $0 (+ direct AWS SES fees). |
| **Loops** [90] | Subscribed Contact Brackets (Unlimited sends & seats) | 1,000 contacts, 4,000 sends / rolling 30 days | 1k–5k contacts ($49/mo), 5k–10k ($99), 15k–25k ($199), 25k–50k ($249), 50k–100k ($399), 100k–150k ($599), scaling up to 1.5M ($4,799/mo). | Unlimited marketing & transactional sends included; no per-send overages; no dedicated IP add-on [5]. |
| **EmailOctopus** [23] | Subscribed Contact Brackets (Managed = 10x send cap; Connect = BYO SES unlimited) | 2,500 subs, 10,000 emails/mo (Managed) or unlimited (Connect) | **Managed Pro (monthly; 10% off yearly):** 500 subs ($10), 2.5k ($20), 5k ($31.50), 10k ($44.50); higher tiers tracked by independent guides (Sept–Oct 2026): 50k ($178), 100k ($345), 500k ($1,478). **Connect BYO Pro:** starts at $8/mo yearly ($9 monthly at 500 subs; third-party trackers list $33.50 at 10k, $178 at 100k, $645 at 500k). | 20% lifetime nonprofit discount; automatic tier upgrades on list growth; dedicated IP historically offered at $29/mo [119]. |
| **MailBluster** [25] | Hybrid: BYO SES (Annual fee + $0.60/1k) OR Managed SMTP packs | BYO Starter: 3,000 one-time free. Managed: 14-day trial (100/day) | **BYO SES:** Pro $60/yr ($5/mo) + **$0.60/1k**; Executive $120/yr ($10/mo) + $0.60/1k (user pays AWS directly). **Managed SMTP (monthly; 10% off yearly):** 10k ($17), 20k ($29), 50k ($59), 100k ($110), 250k ($272), 500k ($539). | Managed overages: $1.96/1k (10k tier) down to $1.25/1k (250k tier) and $0.80/1k on highest tiers [25]. |

### Naive ($0.10 SES) vs. Modeled Contribution Margins

At face value, retail prices across these platforms span roughly **$0.35 to $2.00 per 1,000 emails**—a **3.5x to 20x markup** over raw $0.10 AWS SES sending, yielding naive gross margins of **75%–95%** across the nine representative tiers plotted below (and as low as **66%–71%** at maximum quota utilization on 1M–5M EmailOctopus plans) [30]. To estimate realistic operating economics before engineering, support, and sales overhead, our model adds realistic mature variable COGS of **~$0.255 per 1,000 emails** (comprising $0.10 base SES + $0.07 VDM + ~$0.01 outbound data + ~$0.005 SNS/SQS events + ~$0.03 amortized dedicated IP pools + ~$0.04 app/database/log hosting) plus **3% payment-card processing fees** [13]. The two-panel comparison below shows both effective revenue per 1,000 emails and the resulting margin compression.
![Effective revenue and margins per competitor tier](images/competitor-margins.png)

*What the chart shows:*

| Tier | Revenue per 1,000 emails | Naive margin (vs $0.10 SES) | Realistic margin |
| :--- | ---: | ---: | ---: |
| Loops (10k subs, 50k sends) | $1.98 | 94.9% | 84.1% |
| MailBluster Managed (50k) | $1.18 | 91.5% | 75.4% |
| EmailOctopus Pro (10k subs, 40k typical) | $1.11 | 91.0% | 74.1% |
| MailBluster Managed (100k) | $1.10 | 90.9% | 73.8% |
| Plunk Cloud (any volume) | $1.00 | 90.0% | 71.5% |
| Resend Scale (100k) | $0.90 | 88.9% | 68.7% |
| Resend Scale (1M) | $0.65 | 84.6% | 57.8% |
| EmailOctopus Pro (10k subs, 100k max) | $0.445 | 77.5% | 39.7% |
| Resend Pro (50k max) | $0.40 | 75.0% | 33.2% |

Reference lines: $0.10 SES à la carte, $0.16 SES Essentials, $0.255 mature variable cost. Bring-your-own-SES plans carry no AWS sending cost for the vendor.
Four commercial mechanics explain how these businesses sustain healthy profitability despite true costs exceeding $0.10 per 1,000 emails.
**Unused quota ("breakage") drives subscription profitability.** At 100% quota utilization, Resend Pro ($20 for 50,000 emails, or $0.40/1k) yields a modeled contribution margin of only **33.2%**, and EmailOctopus Pro at 10,000 subscribers sending all 100,000 monthly emails ($0.445/1k) sits at **39.7%** (dropping to ~23% on maxed-out 100k-subscriber / 1M-send tiers). In practice, many developers on Resend Pro send only 10,000 emails per month ($2.00/1k effective revenue; 95.0% naive margin), and typical newsletter operators email subscribers roughly 4 times per month rather than 10 ($1.113/1k effective revenue; **74.1%** modeled contribution margin). Offering monthly subscription packs alongside a higher-unit-price prepaid ETB top-up captures both predictable subscription breakage and budget-sensitive Ethiopian developers.
**EmailOctopus's own price spread reveals true managed SES economics.** Because EmailOctopus sells the exact same dashboard under both Managed Pro and Connect (BYO SES), subtracting Connect from Pro isolates what a decade-old SES operator charges for raw sending and reputation management [23]. Using third-party tier schedules (October 2026), that spread equals $11.00 at 10,000 subscribers / 100,000 max sends (**$0.110/1k**) and widens to $167.00 at 100,000 subscribers / 1,000,000 max sends (**$0.167/1k**) [151]—tracking AWS's 2026 Essentials price ($0.16/1k) almost identically [13]. By contrast, pure BYO tiers (MailBluster Pro at $60/year + $0.60/1k and EmailOctopus Connect) carry zero AWS sending COGS on the vendor's books because customers pay AWS directly [25].
**AWS's July 21, 2026 pricing overhaul actually makes Essentials cheaper than à la carte for multi-tenant gateways.** AWS retired its legacy 3,000-email/month SES free tier for new accounts (offering up to $200 in 6-month general AWS credits instead) and defaulted new accounts to **Essentials** ($0.16/1k up to 10M emails/month, $0.14 for 10M–100M, $0.11 above 100M) [13]. Although you can immediately downgrade a defaulted account back to $0.10/1k à la carte [13], check the bundled features first: as a multi-tenant reseller, you need **Virtual Deliverability Manager ($0.07/1k)** and **SES Tenant processing ($0.005/1k + $0.005/tenant/mo)**, which brings à la carte to **$0.175/1k** versus **$0.160/1k** all-inclusive on **Essentials** (which bundles VDM, Mail Manager processing, and 1,000 tenants per region at no fixed monthly fee) [13]. Under 10M emails/month, staying on **Essentials** saves money while giving you full per-tenant reputation telemetry.
**PDF attachments can more than double your AWS SES bill.** AWS bills **$0.12 per GB** for outbound attachment/message data on every plan, and MIME Base64 encoding expands binary files by roughly **33%** [13]. Sending 100,000 plain 30 KB OTP emails moves only 2.86 GB ($0.34 data fee, making à la carte SES **$0.103/1k**). If an Addis Ababa office sends 100,000 **1 MB PDF invoices or bank statements** (~1,400 KB after Base64 encoding), outbound data jumps to **133.51 GB ($16.02)**, pushing raw à la carte SES cost from **$0.10 to $0.26 per 1,000 emails** (and $0.32/1k on Essentials). You should cap default attachments at 5–10 MB or bill heavy attachment bandwidth separately from Day 1.
