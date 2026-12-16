- **Status:** snapshot
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu
- **Source:** Competitor pricing research, 16 December 2026 (live pricing pages, vendor price files, AWS Price List API); replaces the November 2026 pricing-and-margins snapshot

> **Research, not decisions.** Prices, exchange rates and AWS terms here were read on 16 December 2026 and change often. Check them again before building on them. What Lakio decides lives in [`docs/architecture/decisions/`](../../architecture/decisions/README.md) and [`docs/roadmap/`](../../roadmap/README.md). Exchange rates, payment fees, VAT and the sample birr tiers live in [`ethiopia-economics-and-compliance.md`](ethiopia-economics-and-compliance.md); which competitors run on Amazon SES is explained in [`competitors.md`](competitors.md).

# SES resellers turn a dime into dollars

Every Amazon SES-based competitor buys email at about **$0.10 per 1,000** and sells it for **$0.35 to $4.90 per 1,000**, which leaves **71% to 98% of the price** after paying Amazon, and still about **40% to 93%** after a realistic allowance for the other per-email costs (deliverability tools, dedicated IPs, tenants, card fees); only customers who use every email they pay for, or who send heavy attachments, push a competitor near break-even. The cheapest managed prices in the market cluster at **$0.35–$0.40 per 1,000** (Resend Pro at 100k, useSend Cloud, SendGrid Essentials), the middle sits at **$0.65–$1.20** (Resend Scale, Mailgun, Postmark at volume, Plunk's flat **€1.00**, MailBluster Managed), and contact-priced marketing tools (Loops, EmailOctopus) charge the most per email to light senders. For Lakio, the cost side is now firmer than in the November snapshot: a plain email costs Lakio about **$0.11 per 1,000** all-in on SES à la carte (about **20 birr** at a buffered 175 ETB/USD), but an email carrying a 1 MB PDF costs about **$0.27** (about 48 birr), because Amazon charges for data. That means the birr price question ([`BZ-1`](../../product/open-questions-and-risks.md#m4-money)) is less about whether a margin exists and more about three design choices: whether to sell monthly bundles (which earn money from unused quota) or a pure prepaid wallet, how to charge for attachments, and how much exchange-rate buffer to build in. One urgent fact falls out of the research: a brand-new AWS account is placed on SES's **Essentials** plan at **$0.16 per 1,000**, 60% more than à la carte, unless the owner switches it.

## Words used in this report

The report uses a handful of industry terms. They are defined once here so the tables read easily.

| Term | Plain meaning |
| :--- | :--- |
| **Per 1,000** | The price of sending one thousand emails. Every price in this report is converted to this unit so different plans can be compared. |
| **SES** | Amazon Simple Email Service, the sending engine that Lakio, Resend, useSend, Plunk, Loops, EmailOctopus and MailBluster sit on top of. |
| **À la carte** | SES's old pay-per-email price: $0.10 per 1,000, nothing else bundled. |
| **Essentials / Pro / Enterprise** | SES's bundled plans launched in July 2026. They cost more per email but include deliverability tools. |
| **Full use / partial use** | Bundled plans include a fixed number of emails. "Full use" means the customer sends all of them; "50% use" means half go unused, which doubles the real price per email. |
| **Overage** | The price for each email sent beyond what a plan includes. |
| **Breakage** | The money a seller keeps when customers pay for emails they never send. |
| **Contact-based pricing** | The price depends on how many people are on the customer's list, not on how many emails they send. |
| **Bring-your-own SES (BYO)** | The customer opens their own Amazon account and pays Amazon directly; the platform only charges for its software. |
| **Gross margin over SES** | (Price − Amazon's $0.10 sending fee) ÷ price. The share of the price left after paying Amazon's basic fee. |
| **Realistic margin** | The same, but subtracting a fuller per-email cost of $0.20 per 1,000 plus 3% of the price for card fees (explained in the next section). Servers, staff, support and free users are still not counted. |
| **VDM** | Virtual Deliverability Manager, Amazon's dashboard and advice on inbox placement. |
| **Dedicated IP** | A sending address used by only one customer, so other senders cannot damage its reputation. |
| **Tenant** | An SES feature that walls off each customer's sending inside one Amazon account, so one bad customer can be paused alone. |

## Amazon charges a reseller about $0.11 per 1,000 plain emails

### À la carte stays the cheapest way to send, at every volume

Amazon's pay-per-email price is a flat **$0.10 per 1,000 emails** with no volume discount at all: the AWS price file lists one price from zero to infinity, and it bills **per recipient**, so one message to three people counts as three ([AWS Price List, SES us-east-2](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSES/20261104174109/us-east-2/index.json)). On 21 July 2026 AWS added three bundled plans that cost more per email but include deliverability tools ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/07/amazon-ses-pricing-plans/)). The catch for Lakio is that **Essentials became the default for new accounts**, and for accounts with no SES activity since 1 June 2025; older active accounts stay on à la carte, upgrades apply immediately, and a first downgrade from a defaulted Essentials plan to à la carte also applies immediately ([AWS SES pricing](https://aws.amazon.com/ses/pricing/)). The plan is set per region, so one account can be on à la carte in one region and Essentials in another ([Classmethod, third party](https://dev.classmethod.jp/en/articles/ses-pricing-plans-price-list-api-sesv2-api/)). Because Lakio's AWS account is still being set up ([risk R2](../../product/open-questions-and-risks.md#risks)), it will almost certainly start on Essentials in us-east-2 and should be switched.

| SES price line (us-east-2, December 2026) | Price | What it means for a reseller |
| :--- | :--- | :--- |
| À la carte outbound | **$0.10 per 1,000**, flat at any volume | The cheapest sending price; the baseline for every margin in this report |
| Essentials plan | $0.16 / $0.14 / $0.11 per 1,000 (0–10M / 10–100M / over 100M), no monthly fee, VDM included | Default for new accounts; 60% dearer than à la carte below 10M |
| Pro plan | $105 a month + $0.22 / $0.17 / $0.12 per 1,000 | Adds managed dedicated IPs and 2,500 address checks a month |
| Enterprise plan | $500 a month + $0.23 / $0.18 / $0.13 per 1,000 | The only plan that includes tenants (first 1,000 free) |
| Message data | **$0.12 per GB** of the whole message, on every plan | Small for plain mail, large for attachments |
| Standard dedicated IP | $24.95 per IP per month, 45-day automatic warm-up | The raw input behind competitors' "dedicated IP" add-ons |
| Managed dedicated IPs | $15 a month + $0.08 / $0.04 / $0.02 per 1,000 (0–10M / 10–50M / 50–100M) | Almost doubles the per-email cost at 1M a month |
| VDM (à la carte) | $0.07 / $0.05 / $0.02 per 1,000 | Free inside every plan |
| Tenants (à la carte) | $0.005 per tenant per month + $0.005 per 1,000 emails | Per-customer isolation and automatic pausing |
| Inbound (classic receiving) | $0.10 per 1,000 + $0.09 per 1,000 chunks of 256 KB | Relevant only if Lakio ever receives mail |
| Mail Manager | $0.15 per 1,000 ($0.16 on Essentials) + $50 a month per open ingress endpoint | Not needed for sending |
| New-account free offer | Up to $200 of general AWS credits, usable within 12 months | Replaced the old 3,000 free SES emails a month |

Sources for the table: [AWS SES pricing](https://aws.amazon.com/ses/pricing/) and the [AWS Price List for SES](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSES/20261104174109/us-east-2/index.json). The Price List shows the tenant free allowance only on Enterprise, so Essentials and Pro customers pay the à la carte tenant rates. The date the old 3,000-email free tier ended is reported differently by third parties: EmailOctopus says accounts created after 15 July 2025 get credits instead ([EmailOctopus help](https://help.emailoctopus.com/article/114-aws-costs)), while Classmethod ties the end to 21 July 2026 ([Classmethod](https://dev.classmethod.jp/en/articles/ses-pricing-plans-price-list-api-sesv2-api/)). Either way, a new Lakio account gets credits, not free emails.

Essentials only beats à la carte if Lakio wants VDM: à la carte plus VDM is $0.17 per 1,000 against Essentials' $0.16 ([Classmethod](https://dev.classmethod.jp/en/articles/ses-pricing-plans-price-list-api-sesv2-api/)). AWS's claim that bundles save "up to 22%" is measured against buying the same features separately, not against plain à la carte sending ([dev.to, third party](https://dev.to/mr_manushukla/amazon-ses-pricing-plans-in-2026-essentials-vs-pro-vs-enterprise-and-when-a-la-carte-still-wins-1ohg)). Region does not matter for price: all 65 SES price lines are identical in us-east-2 (Ohio), eu-central-1 (Frankfurt) and af-south-1 (Cape Town) ([us-east-2](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSES/20261104174109/us-east-2/index.json), [eu-central-1](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSES/20261104174109/eu-central-1/index.json), [af-south-1](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSES/20261104174109/af-south-1/index.json)). Scale does not buy a discount either: a competitor sending 100 million emails a month on à la carte pays the same $0.10 per 1,000 as Lakio, so big players' advantage comes from spreading fixed costs, not from cheaper Amazon prices. Private enterprise discounts exist in principle but are not published.

### Attachments, not volume, change the cost

Amazon's data charge applies to the whole message, measured in decimal gigabytes, as AWS's own worked examples show (250,000 emails of 32 KB produce exactly $0.96 of data) ([AWS SES pricing](https://aws.amazon.com/ses/pricing/)). Attachments are sent in Base64 encoding, which turns every 3 bytes into 4 characters and adds line breaks every 76 characters, so a file grows by about **37%** on the wire ([RFC 2045 §6.8](https://www.rfc-editor.org/rfc/rfc2045#section-6.8); the 1.37 factor is calculated from those rules). The result is that a plain 30 KB email adds only **$0.0036 per 1,000** of data, while an email carrying a 1 MB PDF travels as about 1.4 MB and adds **$0.168 per 1,000**, taking the total to about **$0.27 per 1,000**, 2.6 times a plain email (about $0.33 on Essentials).

Events cost almost nothing. Amazon reports each delivery, bounce or complaint through its notification service (SNS), which charges $0.50 per million messages after a free million, and $0.60 per million deliveries to a web address after a free 100,000 ([AWS Price List, SNS us-east-2](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSNS/current/us-east-2/index.json)); the first 100 GB a month of data leaving AWS is free ([AWS EC2 pricing](https://aws.amazon.com/ec2/pricing/on-demand/)), and after that it costs about $0.09 per GB ([CloudZero, third party](https://www.cloudzero.com/blog/aws-egress-costs)). At three events per email this adds about $0.003–$0.004 per 1,000, and nothing at all below roughly 33,000 emails a month. Tenants are equally cheap: 500 workspaces sending 1M emails cost about $7.50 a month in tenant fees ([AWS SES pricing](https://aws.amazon.com/ses/pricing/)), which buys per-workspace reputation isolation and automatic pausing ([SES Developer Guide: Tenants](https://docs.aws.amazon.com/ses/latest/dg/tenants.html)).

The all-in Amazon bill for Lakio's own setup (à la carte, us-east-2, events sent to a server outside AWS) at the five volumes used throughout this report is below. The 10k, 100k and 1M figures come from the cost research; the 50k and 500k figures apply the same unit prices. Assumptions: a plain email is 30 KB, a PDF email carries a 1 MB file, three events per email, free allowances applied, no tenants, IPs or VDM.

| Monthly volume | SES sending fee | Plain 30 KB email, all-in | Per 1,000 | With a 1 MB PDF, all-in | Per 1,000 | Essentials sending fee instead |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10,000 | $1.00 | $1.04 | $0.104 | $2.68 | $0.268 | $1.60 |
| 50,000 | $5.00 | $5.21 | $0.104 | $13.43 | $0.269 | $8.00 |
| 100,000 | $10.00 | $10.48 | $0.105 | $26.92 | $0.269 | $16.00 |
| 500,000 | $50.00 | $52.89 | $0.106 | $135.09 | $0.270 | $80.00 |
| 1,000,000 | $100.00 | $106.34 | $0.106 | $270.74 | $0.271 | $160.00 |

### Three cost lines replace the November "mature cost" of $0.255

The November 2026 snapshot used a single "mature variable cost" of about **$0.255 per 1,000**, built from $0.10 SES, $0.07 VDM, about $0.01 data, about $0.005 events, about $0.03 dedicated IPs and about $0.04 of app, database and log hosting. The new cost research changes four of those six pieces. Data for a plain 30 KB email is $0.0036, not $0.01. Events are $0.003–$0.004. One standard dedicated IP spread over 1M emails is $0.025, but spread over only 100,000 it would be $0.25, and AWS itself recommends shared IPs unless volume is large and regular ([SES Developer Guide: Dedicated IPs](https://docs.aws.amazon.com/ses/latest/dg/dedicated-ip.html)). And the $0.04 of hosting is a fixed monthly bill, not a per-email cost, and had no published source, so it is removed from per-email margins and handled separately in the Lakio section. The snapshot also said Essentials bundles 1,000 tenants and Mail Manager processing; the Price List shows tenants are free only on Enterprise and Essentials' Mail Manager price is $0.16 per 1,000, so neither is bundled ([AWS Price List](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSES/20261104174109/us-east-2/index.json)). This report therefore uses three cost lines.

| Cost line | Per 1,000 | What is inside | Used for |
| :--- | ---: | :--- | :--- |
| **SES sending fee** | $0.10 | À la carte sending only | "Gross margin over SES" |
| **Lean all-in** | ≈ $0.11 | $0.10 sending + $0.0036 data + ≈ $0.003 events + ≈ $0.0075 tenants | Lakio at launch (shared IPs, no VDM) |
| **Full-featured** | ≈ $0.20, plus 3% of the price for card fees | Essentials $0.16 with VDM (or à la carte + VDM, $0.17) + data + events + one standard IP spread over 1M ($0.025) + tenants | "Realistic margin" for established competitors |
| **Attachment-heavy** | ≈ $0.27 (à la carte), ≈ $0.33 (Essentials) | Same as lean, with a 1 MB PDF in every email | Showing the attachment risk |

The 3% card fee is a modelling assumption typical of card processors, not a researched figure; for Lakio the sourced figure is Chapa's 2.875% including VAT ([`ethiopia-economics-and-compliance.md`](ethiopia-economics-and-compliance.md)). None of the lines includes servers, staff, support, fraud losses or the cost of free-plan users, so real operating margins are lower than any figure here, by an amount competitors do not publish.

## Send-priced resellers charge $0.35 to €1.00 per 1,000

Three competitors price by the email: Resend sells monthly bundles with overage, useSend sells a $10 minimum then a flat rate, and Plunk sells a flat rate with no minimum. All three relay through Amazon SES ([`competitors.md`](competitors.md); useSend says so on its own page, [useSend](https://usesend.com/)).

### Resend: nine volume steps, priced on features as much as volume

Resend's transactional slider has nine steps from 3,000 to 3,000,000+ emails, and its own machine-readable price list gives the price, included volume and overage at each ([resend.com/pricing.md](https://resend.com/pricing.md); [Resend pricing, live](https://resend.com/pricing)). Billing is **monthly only, in US dollars, by major credit card**; there is no annual discount, no free trial beyond the free plan, and registered nonprofits can apply for **50% off**. Overage is charged in blocks of 1,000 only if the customer switches on pay-as-you-go; otherwise Resend asks them to upgrade. Inbound emails count against the same quota as outbound. The SES cost and margins in the right-hand columns are this report's calculations.

| Plan step | Price / month | Emails | Per 1,000 at full use | at 50% use | at 25% use | Overage per 1,000 | SES fee underneath | Gross over SES | Realistic margin |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Free | $0 | 3,000 (100/day) | – | – | – | none, hard stop | $0.30 | – | – |
| Pro | $20 | 50,000 | $0.40 | $0.80 | $1.60 | $0.90 | $5 | 75.0% | 47.0% |
| Pro | $35 | 100,000 | $0.35 | $0.70 | $1.40 | $0.90 | $10 | 71.4% | 39.9% |
| Scale | $90 | 100,000 | $0.90 | $1.80 | $3.60 | $0.90 | $10 | 88.9% | 74.8% |
| Scale | $160 | 200,000 | $0.80 | $1.60 | $3.20 | $0.80 | $20 | 87.5% | 72.0% |
| Scale | $350 | 500,000 | $0.70 | $1.40 | $2.80 | $0.70 | $50 | 85.7% | 68.4% |
| Scale | $650 | 1,000,000 | $0.65 | $1.30 | $2.60 | $0.65 | $100 | 84.6% | 66.2% |
| Scale | $825 | 1,500,000 | $0.55 | $1.10 | $2.20 | $0.52 | $150 | 81.8% | 60.6% |
| Scale | $1,150 | 2,500,000 | $0.46 | $0.92 | $1.84 | $0.46 | $250 | 78.3% | 53.5% |
| Enterprise | Custom | 3M+ | – | – | – | Custom | – | – | – |

The table exposes Resend's pricing logic. **Pro at 100k ($0.35) is the cheapest email Resend sells**, and also its thinnest margin (about 40% on the realistic cost line), while **Scale at the same 100k costs $90**, 2.6 times as much per email. The $55 gap buys features, not volume: 1,000 domains instead of 10, a dedicated Slack channel, 10 webhook endpoints, and access to the dedicated IP and single sign-on add-ons ([resend.com/pricing.md](https://resend.com/pricing.md)). Resend's add-ons are a **dedicated IP at $30 a month** (Scale only, for senders above 3,000 emails a day), **single sign-on at $150 a month**, **100 extra domains for $20 a month**, extra inboxes at $1 a month after 3 free, and automation runs at $1.50 per 1,000 after 10,000 free ([Resend pricing, live](https://resend.com/pricing)). If Resend's dedicated IP is an SES standard IP, it earns $5.05 a month (17%) on it; if it is an SES managed IP, Resend loses money on it above roughly 190,000 emails a month. Which one Resend uses is not published.

Resend also sells a separate **marketing product priced by contacts, with unlimited sends**: free for 1,000 contacts, then $40 for 5,000, $80 for 10,000, $120 for 15,000, $180 for 25,000, $250 for 50,000, $450 for 100,000 and $650 for 150,000, with no published overage ([resend.com/pricing.md](https://resend.com/pricing.md)). That is $8.00 per 1,000 contacts at the bottom falling to $4.33 at 150,000. If each contact gets four emails a month, the price per 1,000 emails runs from **$2.00 down to $1.08**, about 10 to 20 times Amazon's fee, for a realistic margin of roughly 79–87%. Third-party trackers date the $40 tier to 29 November 2026 and report 30-day log retention on every plan since March 2026 ([PricingSaaS](https://pricingsaas.com/companies/resend); [Costbench](https://costbench.com/changelog/resend-plan-added-2026-11/)); Resend's headline prices are unchanged from the November snapshot.

### useSend: a $10 floor, then a flat $0.40

useSend's hosted service costs **$10 a month, then pay as you go**: the $10 covers 25,000 transactional or 10,000 marketing emails (or any mix, as the page's calculator shows: 12,500 transactional plus 5,000 marketing equals $10), and every email beyond is **$0.40 per 1,000 transactional and $1.00 per 1,000 marketing**, with unlimited domains, contact books and team members ([useSend, live](https://usesend.com/)). Self-hosting is free (open source), and the user pays Amazon directly, "about $0.10 per 1,000 emails". There is no separate pricing page, no annual plan, no published add-ons and no stated currency other than US-dollar prices "before taxes". Its open-source code also defines a free cloud plan of 3,000 emails a month at 100 a day ([useSend plans.ts](https://raw.githubusercontent.com/usesend/useSend/main/apps/web/src/lib/constants/plans.ts)), which the public page does not advertise.

| useSend Cloud | Transactional per 1,000 | Marketing per 1,000 | Gross over SES (tx / mkt) | Realistic margin (tx / mkt) |
| :--- | ---: | ---: | ---: | ---: |
| Full use of the $10 (25k tx or 10k mkt) | $0.40 | $1.00 | 75% / 90% | 47% / 77% |
| 50% use (12.5k tx or 5k mkt) | $0.80 | $2.00 | 88% / 95% | 72% / 87% |
| 25% use (6.25k tx or 2.5k mkt) | $1.60 | $4.00 | 94% / 98% | 85% / 92% |
| Any volume above the minimum | $0.40 | $1.00 | 75% / 90% | 47% / 77% |

Because the rate is flat, useSend becomes the cheapest managed option at high volume: 1M transactional emails cost **$400** against Resend's $650.

### Plunk: now priced in euros, with attachments counted twice

Plunk's hosted plan is **free for 1,000 emails a month** (with Plunk branding), then **€0.001 per email, or €1.00 per 1,000**, with no monthly fee, unlimited contacts, every feature on every plan and optional monthly spending caps ([Plunk pricing, live](https://www.useplunk.com/pricing)). The November snapshot listed this as **$0.001**; the live page served only euro prices to a US-English browser on 16 December 2026, and no announcement of the switch was found. Plunk's billing rules matter as much as the rate ([Plunk docs: Billing](https://docs.useplunk.com/concepts/billing)). Every recipient of a transactional email, campaign or workflow step counts as one credit, **every received (inbound) email counts as one credit**, and **any email with an attachment counts as two**. Billing is monthly through Stripe by card; activation takes a 2.00 verification charge in the customer's billing currency, refunded as credit; **prepaid cards are not accepted** and some virtual cards are refused; unpaid invoices pause sending, and 30 days paused cancels the account. Spending caps can be set separately for transactional, campaign, workflow and inbound mail, and when one is hit, sends fail with an error. Self-hosting is free under the AGPL-3.0 licence.

The exchange rate was not checked, so margins here assume a euro is worth at least a dollar, which makes them a floor. At €1.00 per 1,000, Plunk's gross margin over SES is **at least 90%** and the realistic margin **at least 77%**, at any volume, because there is no bundle to under-use. Its attachment rule is shrewd: an attachment email is billed at €2.00 per 1,000 while a 1 MB PDF costs about $0.27 per 1,000 to send, so Plunk keeps roughly 87% even on heavy attachments, where flat-priced rivals lose a large share of their margin. Inbound mail, which costs Amazon $0.10 per 1,000 plus $0.09 per 256 KB chunk, is billed at the same €1.00, leaving roughly 80%.

## Contact-priced and bring-your-own products hide the per-email price

Loops, EmailOctopus and MailBluster are marketing-first tools; standard EmailOctopus and MailBluster do not offer a transactional API at all ([`competitors.md`](competitors.md)), so they are price references for newsletters rather than direct rivals for Lakio's developer API. Their per-email price depends on how often the customer emails each contact, so this report shows them at **four emails per contact per month** (a typical newsletter rhythm) and, where it applies, at the maximum allowed sending.

### Loops: 18 contact brackets, unlimited sends

Loops charges a flat monthly US-dollar price per bracket of **subscribed contacts**, with **unlimited marketing and transactional sends**, unlimited team seats, and a rate limit of 1,000 emails per second ([Loops pricing.md](https://loops.so/pricing.md); [Loops pricing](https://loops.so/pricing)). The bracket is set by the number of subscribed contacts at renewal; billing is a monthly subscription paid in advance; no yearly plan is listed; unsubscribed and deleted contacts do not count; and transactional recipients count only if they are also subscribed contacts ([Loops Billing docs](https://loops.so/docs/account/billing)). Group billing lets several teams share one bracket ([Loops group billing](https://loops.so/docs/account/group-billing)). The free plan allows up to 4,000 emails in any rolling 30 days to the first 1,000 contacts, with Loops branding. Loops sends through SES: its domain setup uses an MX record on `feedback-smtp.us-east-1.amazonses.com` ([Loops sending-domain docs](https://loops.so/docs/sending-domain)). It has dedicated sending IPs in its API, with no published price ([Loops API](https://loops.so/docs/api-reference/dedicated-sending-ips)).

| Subscribed contacts | Price / month | Per 1,000 emails at 4 sends per contact (top of bracket) | Gross over SES | Realistic margin |
| :--- | ---: | ---: | ---: | ---: |
| 0–1,000 (Free) | $0 | – | – | – |
| 1,001–5,000 | $49 | $2.45 | 95.9% | 88.8% |
| 5,001–10,000 | $99 | $2.48 | 96.0% | 88.9% |
| 10,001–15,000 | $149 | $2.48 | 96.0% | 88.9% |
| 15,001–25,000 | $199 | $1.99 | 95.0% | 87.0% |
| 25,001–50,000 | $249 | $1.25 | 92.0% | 81.0% |
| 50,001–100,000 | $399 | $1.00 | 90.0% | 77.0% |
| 100,001–150,000 | $599 | $1.00 | 90.0% | 77.0% |
| 150,001–200,000 | $799 | $1.00 | 90.0% | 77.0% |
| 200,001–300,000 | $1,199 | $1.00 | 90.0% | 77.0% |
| 300,001–400,000 | $1,599 | $1.00 | 90.0% | 77.0% |
| 400,001–500,000 | $1,999 | $1.00 | 90.0% | 77.0% |
| 500,001–600,000 | $2,399 | $1.00 | 90.0% | 77.0% |
| 600,001–700,000 | $2,799 | $1.00 | 90.0% | 77.0% |
| 700,001–800,000 | $3,199 | $1.00 | 90.0% | 77.0% |
| 800,001–900,000 | $3,599 | $1.00 | 90.0% | 77.0% |
| 900,001–1,000,000 | $3,999 | $1.00 | 90.0% | 77.0% |
| 1,000,001–1,250,000 | $4,399 | $0.88 | 88.6% | 74.3% |
| 1,250,001–1,500,000 | $4,799 | $0.80 | 87.5% | 72.0% |
| 1,500,001+ (Enterprise) | Custom | – | – | – |

Above 50,000 contacts Loops is effectively **$4 per 1,000 contacts per month**. The real risk in "unlimited sends" shows up with heavy senders: a customer with 100,000 contacts who emails daily (30 sends) pays only **$0.13 per 1,000 emails**, which is 25% over Amazon's fee and **below the $0.20 full-featured cost line**, so Loops loses money on that customer while earning 98% on a light sender with 2,500 contacts ([Loops pricing.md](https://loops.so/pricing.md); arithmetic in this report). Loops' brackets are unchanged since at least January 2026, apart from two new top brackets above 1M contacts ([Wayback, 17 Jan 2026](http://web.archive.org/web/20260117032452/https://loops.so/pricing)).

### EmailOctopus: 44 subscriber tiers, two products, five currencies

EmailOctopus sells two products, each with a free Starter plan and a paid Pro plan priced by **subscribers**: standard EmailOctopus, where each tier also carries a **monthly email allowance**, and **EmailOctopus Connect**, where the customer sends **unlimited** email through their own Amazon account and pays Amazon directly ([EmailOctopus pricing.md](https://emailoctopus.com/pricing.md)). Prices come in **US dollars, pounds, euros, Canadian and Australian dollars**; yearly billing is paid up front and saves about 10%; payment is by card or PayPal through Stripe; nonprofits get a 20% lifetime discount; and lists above 500,000 subscribers get a custom quote ([EmailOctopus pricing](https://emailoctopus.com/pricing)). Subscribers are counted per list, so a person on two lists counts twice; unsubscribed, bounced and complained contacts do not count; tiers rise automatically as lists grow, and there is **no overage**: a customer who wants to send more than the allowance must buy a bigger tier ([How EmailOctopus pricing works](https://help.emailoctopus.com/article/9-how-does-emailoctopus-pricing-work)). The allowance is ten times the tier's top subscriber count (twenty times on the smallest tier). The free Starter plans cover 2,500 subscribers, with 10,000 emails a month on standard and unlimited on Connect, with branding, one user, one landing page and one form ([EmailOctopus pricing.md](https://emailoctopus.com/pricing.md)). Tier prices have been byte-for-byte identical from January to December 2026 ([Wayback, 20 Jan 2026](http://web.archive.org/web/20260120183209/https://emailoctopus.com/pricing)).

Every US-dollar tier is below, from EmailOctopus's own price file. The last column subtracts the Connect price from the standard price and divides by the email allowance: it is what EmailOctopus effectively charges for **supplying the sending itself**.

| Subscribers | Email allowance | Standard monthly | Standard yearly (per month) | Standard per 1,000 at allowance | Connect monthly | Connect yearly (per month) | Sending charge implied (per 1,000) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Up to 500 | 10,000 | $10.00 | $9 | $1.000 | $9.00 | $8 | $0.100 |
| 501–1,000 | 10,000 | $13.50 | $12 | $1.350 | $11.50 | $10 | $0.200 |
| 1,001–2,500 | 25,000 | $20.00 | $18 | $0.800 | $17.00 | $15 | $0.120 |
| 2,501–5,000 | 50,000 | $31.50 | $28 | $0.630 | $26.00 | $23 | $0.110 |
| 5,001–7,500 | 75,000 | $38.00 | $34 | $0.507 | $31.50 | $28 | $0.087 |
| 7,501–10,000 | 100,000 | $44.50 | $40 | $0.445 | $33.50 | $30 | $0.110 |
| 10,001–15,000 | 150,000 | $60.00 | $54 | $0.400 | $42.50 | $38 | $0.117 |
| 15,001–20,000 | 200,000 | $78.00 | $70 | $0.390 | $50.00 | $45 | $0.140 |
| 20,001–25,000 | 250,000 | $94.50 | $85 | $0.378 | $56.00 | $50 | $0.154 |
| 25,001–30,000 | 300,000 | $112.00 | $100 | $0.373 | $67.00 | $60 | $0.150 |
| 30,001–35,000 | 350,000 | $128.00 | $115 | $0.366 | $72.50 | $65 | $0.159 |
| 35,001–40,000 | 400,000 | $145.00 | $130 | $0.362 | $83.50 | $75 | $0.154 |
| 40,001–45,000 | 450,000 | $162.00 | $145 | $0.360 | $89.00 | $80 | $0.162 |
| 45,001–50,000 | 500,000 | $178.00 | $160 | $0.356 | $100.00 | $90 | $0.156 |
| 50,001–55,000 | 550,000 | $195.00 | $175 | $0.355 | $106.00 | $95 | $0.162 |
| 55,001–60,000 | 600,000 | $212.00 | $190 | $0.353 | $117.00 | $105 | $0.158 |
| 60,001–65,000 | 650,000 | $228.00 | $205 | $0.351 | $123.00 | $110 | $0.162 |
| 65,001–70,000 | 700,000 | $245.00 | $220 | $0.350 | $128.00 | $115 | $0.167 |
| 70,001–75,000 | 750,000 | $262.00 | $235 | $0.349 | $139.00 | $125 | $0.164 |
| 75,001–80,000 | 800,000 | $278.00 | $250 | $0.347 | $145.00 | $130 | $0.166 |
| 80,001–85,000 | 850,000 | $295.00 | $265 | $0.347 | $156.00 | $140 | $0.164 |
| 85,001–90,000 | 900,000 | $312.00 | $280 | $0.347 | $162.00 | $145 | $0.167 |
| 90,001–95,000 | 950,000 | $328.00 | $295 | $0.345 | $173.00 | $155 | $0.163 |
| 95,001–100,000 | 1,000,000 | $345.00 | $310 | $0.345 | $178.00 | $160 | $0.167 |
| 100,001–120,000 | 1,200,000 | $400.00 | $360 | $0.333 | $200.00 | $180 | $0.167 |
| 120,001–140,000 | 1,400,000 | $456.00 | $410 | $0.326 | $223.00 | $200 | $0.166 |
| 140,001–160,000 | 1,600,000 | $512.00 | $460 | $0.320 | $245.00 | $220 | $0.167 |
| 160,001–180,000 | 1,800,000 | $567.00 | $510 | $0.315 | $267.00 | $240 | $0.167 |
| 180,001–200,000 | 2,000,000 | $623.00 | $560 | $0.311 | $300.00 | $270 | $0.162 |
| 200,001–220,000 | 2,200,000 | $689.00 | $620 | $0.313 | $323.00 | $290 | $0.166 |
| 220,001–240,000 | 2,400,000 | $745.00 | $670 | $0.310 | $345.00 | $310 | $0.167 |
| 240,001–260,000 | 2,600,000 | $800.00 | $720 | $0.308 | $367.00 | $330 | $0.167 |
| 260,001–280,000 | 2,800,000 | $856.00 | $770 | $0.306 | $389.00 | $350 | $0.167 |
| 280,001–300,000 | 3,000,000 | $912.00 | $820 | $0.304 | $412.00 | $370 | $0.167 |
| 300,001–320,000 | 3,200,000 | $967.00 | $870 | $0.302 | $434.00 | $390 | $0.167 |
| 320,001–340,000 | 3,400,000 | $1,023.00 | $920 | $0.301 | $456.00 | $410 | $0.167 |
| 340,001–360,000 | 3,600,000 | $1,078.00 | $970 | $0.299 | $478.00 | $430 | $0.167 |
| 360,001–380,000 | 3,800,000 | $1,134.00 | $1,020 | $0.298 | $500.00 | $450 | $0.167 |
| 380,001–400,000 | 4,000,000 | $1,189.00 | $1,070 | $0.297 | $534.00 | $480 | $0.164 |
| 400,001–420,000 | 4,200,000 | $1,256.00 | $1,130 | $0.299 | $556.00 | $500 | $0.167 |
| 420,001–440,000 | 4,400,000 | $1,312.00 | $1,180 | $0.298 | $578.00 | $520 | $0.167 |
| 440,001–460,000 | 4,600,000 | $1,367.00 | $1,230 | $0.297 | $600.00 | $540 | $0.167 |
| 460,001–480,000 | 4,800,000 | $1,423.00 | $1,280 | $0.296 | $623.00 | $560 | $0.167 |
| 480,001–500,000 | 5,000,000 | $1,478.00 | $1,330 | $0.296 | $645.00 | $580 | $0.167 |

Other currencies are set separately, not converted at a live rate. A sample of monthly prices ([EmailOctopus pricing.md](https://emailoctopus.com/pricing.md); the full 44-tier lists for each currency are in that file):

| Subscribers | Standard: GBP / EUR / CAD / AUD | Connect: GBP / EUR / CAD / AUD |
| :--- | :--- | :--- |
| Up to 500 | £9 / €10 / CA$13.50 / A$16 | £8 / €9 / CA$12.50 / A$13.50 |
| 2,501–5,000 | £24.50 / €29 / CA$42.50 / A$47 | £20 / €23.50 / CA$34.50 / A$39 |
| 7,501–10,000 | £36 / €40 / CA$60 / A$69 | £27 / €31.50 / CA$46 / A$51.50 |
| 45,001–50,000 | £143 / €165 / CA$240 / A$272 | £80 / €92.50 / CA$136 / A$154 |
| 95,001–100,000 | £276 / €318 / CA$465 / A$527 | £143 / €164 / CA$240 / A$273 |
| 480,001–500,000 | £1,183 / €1,360 / CA$1,996 / A$2,260 | £516 / €594 / CA$870 / A$986 |

The spread between the two products is the most useful number in the whole market. From about 65,000 subscribers upward, EmailOctopus charges almost exactly **$0.167 per 1,000** for supplying the sending, which is **1.67 times SES à la carte** (a 40% margin on the sending piece) and almost exactly **SES Essentials' $0.16**. A decade-old SES operator with its own engineers therefore values "we send it for you, and we manage reputation" at about one-sixth of a dollar per 1,000, a useful anchor for what Lakio's sending layer alone is worth in a competitive market. Whether standard EmailOctopus still sends only through SES today is not confirmed by a 2025–2026 primary source; AWS hosts a guest post on how EmailOctopus was built on SES ([AWS Messaging blog](https://aws.amazon.com/blogs/messaging-and-targeting/guest-post-how-emailoctopus-built-an-email-marketing-platform-using-amazon-ses/)), and a reviewer says it now also runs its own managed sending ([EmailTooltester](https://www.emailtooltester.com/en/reviews/emailoctopus/pricing/)). Margins below assume SES.

At four sends per subscriber, standard EmailOctopus earns a realistic **72–87%**. A customer who sends their full allowance (ten emails per subscriber) pays as little as **$0.345 per 1,000** at 1M emails, where the realistic margin falls to **about 39%**; most customers send far less, which is where the money is made.

### MailBluster: a per-email software fee on your own SES, or managed packs

MailBluster has two ways to send ([MailBluster pricing](https://mailbluster.com/pricing)). With **bring-your-own** sending (Amazon SES, Postmark, Mailgun or SMTP2GO), the customer pays their provider separately and MailBluster charges a small subscription plus **$0.60 per 1,000 emails**: **Pro** costs $7 a month billed monthly or $5 a month billed yearly ($60 a year), and **Executive** costs $14 monthly or $10 a month yearly ($120 a year), adding one-to-one setup, three years of data retention and a "5% yearly reward on email sending" whose mechanics are not explained. The subscription is charged **per brand**. The free Starter plan allows **3,000 emails in total, ever**, with branding. With **Managed SMTP**, launched on 30 August 2026, MailBluster supplies the sending and sells 14 monthly packs with overage ([MailBluster launch post](https://mailbluster.com/blog/?p=13072)); it needs an application reviewed in 3–5 business days and offers a 14-day trial at 100 emails a day. MailBluster does not charge cards automatically (it asks permission before each payment), charges no VAT, shows prices only in "$", offers a 30% lifetime nonprofit discount on both the Pro fee and the per-email rate, and gives a 100% refund guarantee ([MailBluster billing help](https://mailbluster.com/help/billing); [MailBluster FAQ](https://mailbluster.com/faq/does-your-pricing-include-amazon-fees); [charity discounts](https://mailbluster.com/helps/charity-and-non-profit-discounts)).

Every Managed SMTP pack, from the page's pricing script ([pricing_9087376e.js](https://mailbluster.com/wp-content/themes/mailbluster/dist/scripts/pricing_9087376e.js)), with this report's margin arithmetic. The provider behind Managed SMTP is not confirmed (an FAQ line beginning "MailBluster exclusively uses Amazon…" was cut off), so the SES margins are an assumption.

| Pack (emails / month) | Price / month | Per 1,000 at full use | at 50% use | Overage per 1,000 | Gross over SES | Realistic margin |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10,000 | $17 | $1.70 | $3.40 | $1.96 | 94.1% | 85.2% |
| 15,000 | $23 | $1.53 | $3.07 | $1.76 | 93.5% | 84.0% |
| 20,000 | $29 | $1.45 | $2.90 | $1.67 | 93.1% | 83.2% |
| 30,000 | $39 | $1.30 | $2.60 | $1.50 | 92.3% | 81.6% |
| 40,000 | $49 | $1.23 | $2.45 | $1.41 | 91.8% | 80.7% |
| 50,000 | $59 | $1.18 | $2.36 | $1.36 | 91.5% | 80.1% |
| 60,000 | $69 | $1.15 | $2.30 | $1.32 | 91.3% | 79.6% |
| 80,000 | $89 | $1.11 | $2.23 | $1.28 | 91.0% | 79.0% |
| 100,000 | $110 | $1.10 | $2.20 | $1.27 | 90.9% | 78.8% |
| 150,000 | $165 | $1.10 | $2.20 | $1.27 | 90.9% | 78.8% |
| 250,000 | $272 | $1.09 | $2.18 | $1.25 | 90.8% | 78.6% |
| 350,000 | $378 | $1.08 | $2.16 | $1.24 | 90.7% | 78.5% |
| 500,000 | $539 | $1.08 | $2.16 | $1.24 | 90.7% | 78.4% |
| 1,000,000 | $1,073 | $1.07 | $2.15 | $1.23 | 90.7% | 78.4% |

MailBluster's own pages contradict themselves on three points, so treat these as the vendor's list, not settled terms. The pricing card and script apply **28.57% off** for yearly billing, while the FAQ and launch post say **10%**; the static calculator text shows an overage of **$0.80 per 1,000**, while the FAQ and script say **$1.96** for the 10k pack; and the FAQ says self-serve plans stop at 250,000 while the dropdown runs to 1,000,000 ([MailBluster pricing](https://mailbluster.com/pricing); [launch post](https://mailbluster.com/blog/?p=13072)). The November snapshot's "$0.80 on the highest tiers" came from that placeholder and is wrong. MailBluster also sells prepaid **bundles** of bring-your-own email credits with five years of Pro access and no expiry: 250,000 credits for $139 (list $450), 500,000 for $179 ($600), 1M for $249 ($900) and 2M for $349 ($1,500) ([MailBluster deals](https://mailbluster.com/deals)). The list prices reconcile exactly as five years of Pro at $60 plus credits at $0.60 per 1,000, so the bundles discount the platform fee by 72–96%; Amazon is still paid separately.

On the bring-your-own side, MailBluster's $0.60 fee is **six times what Amazon charges** for the same email ($0.10), and it is pure software revenue: MailBluster pays nothing to Amazon. One telling detail: MailBluster's current FAQ says 100,000 emails cost "$16.00" at Amazon, which is the Essentials price, while its calculator still uses $0.10 ([MailBluster pricing](https://mailbluster.com/pricing)); earlier versions said $10.00 ([Wayback, 2 Mar 2026](http://web.archive.org/web/20260302142652/https://mailbluster.com/)). New bring-your-own customers are now landing on Essentials.

## Non-SES APIs anchor the market at $0.35 to $1.50

Postmark, Mailgun, SendGrid and Brevo run their own sending infrastructure; SendGrid describes a "purpose-built mail transfer agent" and Mailgun its US and EU regions ([SendGrid pricing PDF](https://www.twilio.com/content/dam/twilio-com/global/en/pricing/all-pricing/twi121--sendgrid-pricing-pdf-st1.pdf); [Mailgun pricing](https://www.mailgun.com/pricing/)). None publishes its cost per email, so **no margin is calculated for them**; they are here as price anchors that Ethiopian developers can compare Lakio against.

### Postmark: three feature tiers at a fixed 10% and 20% premium

Postmark's tiers all start at 10,000 emails and differ by features: **Basic** (5 domains, 4 users, 45-day retention), **Pro** (10 domains, 6 users, retention up to 365 days, inbound processing) and **Platform** (unlimited domains, users and servers) ([Postmark pricing, live](https://postmarkapp.com/pricing)). Pro is always exactly 1.10 times Basic and Platform exactly 1.20 times. Billing is **monthly only, in US dollars, by card**; unused emails do not roll over; overage is added to the next bill. The free plan sends 100 emails a month forever, and bootstrapped companies can ask for a $75 credit. Add-ons are a **dedicated IP at $50 a month** (needs 300,000+ emails a month and Pro or higher), custom retention from $5 a month, and DMARC monitoring from $14 per domain a month. In August 2025 Postmark cut Pro and Platform at 10k from $60.50 and $138 to $16.50 and $18 ([Postmark blog](https://postmarkapp.com/blog/new-we-made-pro-and-platform-tier-features-accessible-to-lower-volume-email-plans)).

| Volume / month | Basic | per 1,000 | Pro | per 1,000 | Platform | per 1,000 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10,000 | $15.00 | $1.50 | $16.50 | $1.65 | $18.00 | $1.80 |
| 50,000 | $55.00 | $1.10 | $60.50 | $1.21 | $66.00 | $1.32 |
| 125,000 | $115.00 | $0.92 | $126.50 | $1.01 | $138.00 | $1.10 |
| 300,000 | $245.00 | $0.82 | $269.50 | $0.90 | $294.00 | $0.98 |
| 700,000 | $455.00 | $0.65 | $500.50 | $0.72 | $546.00 | $0.78 |
| 1,500,000 | $775.00 | $0.52 | $852.50 | $0.57 | $930.00 | $0.62 |
| Overage per 1,000 | $1.80 (10k–125k), $1.70 (300k+) | | $1.30 → $1.25 → $1.20 | | $1.20 → $1.15 | |
| Above 1.5M | Contact sales | | | | | |

### Mailgun: volume tiers in three currencies

Mailgun's Send product has **Free** (3,000 a month, 100 a day, one domain, one user), **Basic** ($15 for 10,000), **Foundation** ($35 for 50,000 or $75 for 100,000, first month free, 1,000 domains) and **Scale** (from $90 for 100,000, first month free, adding single sign-on, 5,000 address validations, dedicated IP pools, phone support and 30-day logs), then Enterprise by quote ([Mailgun pricing, live](https://www.mailgun.com/pricing/)). Prices are set separately in **US dollars, euros and pounds**. One dedicated IP is included from Foundation 100k; extra IPs cost **$59 a month**; validations cost $1.20 per 100 ($0.80 on Scale). Overage is published only as "from" rates: **$1.80** (Basic), **$1.30** (Foundation), **$1.10** (Scale) per 1,000. The first month is prorated; after that the plan fee and last month's overage are billed at the start of each month. Mailgun's pay-as-you-go Flex plan reportedly doubled from $1.00 to $2.00 per 1,000 on 1 December 2025 and no longer appears on the page ([Ghost forum, third party](https://forum.ghost.org/t/mailgun-is-raising-prices-for-their-flex-plan-on-dec-1st-2025/60698)).

| Plan and volume | USD | per 1,000 | EUR | GBP |
| :--- | ---: | ---: | ---: | ---: |
| Basic 10,000 | $15 | $1.50 | €14 | £12 |
| Foundation 50,000 | $35 | $0.70 | €32 | £28 |
| Foundation 100,000 | $75 | $0.75 | €69 | £60 |
| Scale 100,000 | $90 | $0.90 | €82 | £72 |
| Scale 250,000 | $215 | $0.86 | €196 | £172 |
| Scale 500,000 | $400 | $0.80 | €363 | £320 |
| Scale 750,000 | $550 | $0.73 | €500 | £440 |
| Scale 1,000,000 | $700 | $0.70 | €636 | £560 |
| Scale 2,500,000 | $1,250 | $0.50 | €1,135 | £999 |

### SendGrid: no free plan, the lowest published overage

Twilio SendGrid retired its free plans from 27 May 2025 and now offers only a **60-day trial** at 100 emails a day ([Twilio changelog](https://www.twilio.com/en-us/changelog/sendgrid-free-plan)). **Essentials** (one teammate, three days of activity history, shared IPs) and **Pro** (one dedicated IP, 2,500 validations, single sign-on, 1,000 teammates, phone support) are priced in US dollars; Premier above 2.5M is by quote ([SendGrid pricing, live](https://www.twilio.com/en-us/products/email-api/pricing)). The web pages now say only that "overage charges may apply"; the exact rates appear in SendGrid's own downloadable price sheet ([SendGrid pricing PDF](https://www.twilio.com/content/dam/twilio-com/global/en/pricing/all-pricing/twi121--sendgrid-pricing-pdf-st1.pdf)), and overage is billed on the next month's invoice ([Twilio support](https://support.twilio.com/hc/en-us/articles/47303955374363-Twilio-SendGrid-Overage-Rates)). No current price for extra dedicated IPs is published.

| Plan step | Price / month | per 1,000 at full use | Overage per 1,000 |
| :--- | ---: | ---: | ---: |
| Essentials 50k | $19.95 | $0.40 | $1.33 |
| Essentials 100k | $34.95 | $0.35 | $0.88 |
| Pro 100k | $89.95 | $0.90 | $1.10 |
| Pro 300k | $249.00 | $0.83 | $0.91 |
| Pro 700k | $499.00 | $0.71 | $0.78 |
| Pro 1.5M | $799.00 | $0.53 | $0.59 |
| Pro 2.5M | $1,099.00 | $0.44 | $0.47 |
| Premier 2.5M+ | Contact sales | – | Contact sales |

SendGrid's marketing product is sold separately by contacts plus emails: Basic from $15 (5,000 contacts, 15,000 emails) to $200 (100,000 contacts, 300,000 emails), and Advanced from $60 (10,000 contacts, 50,000 emails) to $900 (200,000 contacts, 1M emails), with overage of $0.0023–$0.0075 per extra email or contact ([SendGrid Marketing Campaigns pricing](https://www.twilio.com/en-us/products/marketing-campaigns/pricing)).

### Brevo: a marketing suite with 17 currencies and never-expiring credits

Brevo's plans combine a base fee with an email-allowance tier that covers **campaigns and transactional email together**, and yearly billing saves 10% ([Brevo pricing, live](https://www.brevo.com/pricing/); [Brevo pricing API](https://pricing-backend.brevo.com/public/pricing/api/plans/all)). The free plan allows **300 emails a day** and 100,000 contacts. Prices are set separately in **17 currencies** (Starter is $9 but €7), none of them African except the Moroccan dirham. A dedicated IP costs **$251 a year** on Professional and is included in Enterprise ([Brevo pay-as-you-go](https://www.brevo.com/pricing/pay-as-you-go/?selected=email)). Monthly totals, from Brevo's pricing API:

| Volume / month | Starter ($9 base) | Standard ($18 base) | Professional ($350 base) |
| :--- | :--- | :--- | :--- |
| 5,000 | $9 ($1.80) | $18 ($3.60) | – |
| 10,000 | $17 ($1.70) | $35 ($3.50) | – |
| 20,000 | $32 ($1.60) | $69 ($3.45) | – |
| 50,000 | $56 ($1.12) | $97 ($1.94) | – |
| 100,000 | $82 ($0.82) | $139 ($1.39) | – |
| 150,000 | – | $179 ($1.19) | $499 ($3.33) |
| 250,000 | – | $249 ($1.00) | $599 ($2.40) |
| 500,000 | – | $429 ($0.86) | $699 ($1.40) |
| 1,000,000 | – | – | $999 ($1.00) |
| 2,000,000 | – | – | $1,479 ($0.74) |
| 5,000,000 | – | – | $2,447 ($0.49) |
| 10,000,000 | – | – | $4,543 ($0.45) |

Starter's intermediate steps are 15k $25, 30k $39, 40k $46, 60k $65 and 80k $74; Standard's are 15k $49, 30k $79, 40k $89, 60k $104, 80k $119 and 350k $309; Professional's are 3M $1,863, 4M $2,170, 6M $2,866, 7M $3,285 and 8M $3,705. Brevo's own summary file lists $2,866 at 5M, which matches the API's 6M total, so that summary is off by one row. Brevo also sells **one-off pay-as-you-go credits that never expire**: 5,000 for $32, 10,000 for $59, 20,000 for $95, 50,000 for $165, 100,000 for $275, 500,000 for $940 and 1M for $1,600, which is **$6.40 down to $1.60 per 1,000** ([Brevo pay-as-you-go](https://www.brevo.com/pricing/pay-as-you-go/?selected=email)). That is the closest existing model to a prepaid wallet, and it is priced at 1.6 to 3.5 times Brevo's own subscription rate for the same volume.

## Side by side at five volumes, SES competitors keep 71–98%

The first table shows what a customer pays each month for the cheapest qualifying plan, with the price per 1,000 in brackets, at US-dollar list prices with monthly billing. Contact-priced products assume four sends per contact. Bring-your-own products include an Amazon bill at $0.10 per 1,000.

| Product (how it sends) | 10,000 | 50,000 | 100,000 | 500,000 | 1,000,000 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Resend** (SES, managed) | $20 ($2.00) | $20 ($0.40) | $35 ($0.35) | $350 ($0.70) | $650 ($0.65) |
| **useSend Cloud**, transactional (SES) | $10 ($1.00) | $20 ($0.40) | $40 ($0.40) | $200 ($0.40) | $400 ($0.40) |
| **useSend Cloud**, marketing (SES) | $10 ($1.00) | $50 ($1.00) | $100 ($1.00) | $500 ($1.00) | $1,000 ($1.00) |
| **Plunk** (SES) | €10 (€1.00) | €50 (€1.00) | €100 (€1.00) | €500 (€1.00) | €1,000 (€1.00) |
| **Loops**, 4 sends per contact (SES) | $49 ($4.90) | $149 ($2.98) | $199 ($1.99) | $599 ($1.20) | $1,199 ($1.20) |
| **EmailOctopus standard**, 4 sends (SES assumed) | $20 ($2.00) | $60 ($1.20) | $94.50 ($0.95) | $456 ($0.91) | $800 ($0.80) |
| **EmailOctopus standard**, small list at allowance | $10 ($1.00) | $31.50 ($0.63) | $44.50 ($0.45) | $178 ($0.36) | $345 ($0.35) |
| **EmailOctopus Connect** + own SES, 4 sends | $18 ($1.80) | $47.50 ($0.95) | $66 ($0.66) | $273 ($0.55) | $467 ($0.47) |
| **MailBluster Pro** + own SES | $14 ($1.40) | $42 ($0.84) | $77 ($0.77) | $357 ($0.71) | $707 ($0.71) |
| **MailBluster Managed** (provider unconfirmed) | $17 ($1.70) | $59 ($1.18) | $110 ($1.10) | $539 ($1.08) | $1,073 ($1.07) |
| **Postmark** Basic (own MTA) | $15 ($1.50) | $55 ($1.10) | $115 ($1.15) | $455 ($0.91) | $775 ($0.78) |
| **Mailgun** (own MTA) | $15 ($1.50) | $35 ($0.70) | $75 ($0.75) | $400 ($0.80) | $700 ($0.70) |
| **SendGrid** (own MTA) | $19.95 ($2.00) | $19.95 ($0.40) | $34.95 ($0.35) | $431 ($0.86) | $733 ($0.73) |
| **Brevo** plan (own MTA) | $17 ($1.70) | $56 ($1.12) | $82 ($0.82) | $429 ($0.86) | $999 ($1.00) |
| *Amazon SES à la carte, sending fee* | *$1.00* | *$5.00* | *$10.00* | *$50.00* | *$100.00* |
| *Lakio's all-in SES cost, plain mail* | *$1.04* | *$5.21* | *$10.48* | *$52.89* | *$106.34* |

Notes: Postmark at 100k is its 125k tier; SendGrid at 500k is Pro 300k plus 200,000 overage at $0.91 and at 1M is Pro 700k plus 300,000 at $0.78; Brevo at 500k is Standard and at 1M Professional; Loops at 500k is the 100,001–150,000 bracket. Sources are the provider sections above.

The second table turns the SES-based managed products into margins: the first figure is **gross over the SES fee**, the second is the **realistic margin** after the $0.20 full-featured cost line and 3% card fees. Bring-your-own products show instead the vendor's share of the customer's total bill, because the vendor pays Amazon nothing.

| Product | 10,000 | 50,000 | 100,000 | 500,000 | 1,000,000 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Resend | 95% / 87% | 75% / 47% | 71% / 40% | 86% / 68% | 85% / 66% |
| useSend transactional | 90% / 77% | 75% / 47% | 75% / 47% | 75% / 47% | 75% / 47% |
| useSend marketing | 90% / 77% | 90% / 77% | 90% / 77% | 90% / 77% | 90% / 77% |
| Plunk (if €1 ≥ $1) | ≥90% / ≥77% | ≥90% / ≥77% | ≥90% / ≥77% | ≥90% / ≥77% | ≥90% / ≥77% |
| Loops, 4 sends | 98% / 93% | 97% / 90% | 95% / 87% | 92% / 80% | 92% / 80% |
| EmailOctopus standard, 4 sends | 95% / 87% | 92% / 80% | 89% / 76% | 89% / 75% | 88% / 72% |
| EmailOctopus standard, at allowance | 90% / 77% | 84% / 65% | 78% / 52% | 72% / 41% | 71% / 39% |
| MailBluster Managed (if SES) | 94% / 85% | 92% / 80% | 91% / 79% | 91% / 78% | 91% / 78% |
| EmailOctopus Connect: vendor share of bill | 94% | 89% | 85% | 82% | 79% |
| MailBluster Pro BYO: vendor share of bill | 93% | 88% | 87% | 86% | 86% |

If every one of these customers sent a 1 MB PDF in each email, the cost line would rise from $0.20 to about $0.36 (Essentials plus data), and the thinnest cases (Resend Pro at 100k, useSend at $0.40, EmailOctopus at its allowance) would fall to about break-even or a small loss on the realistic cost line, while Plunk, which bills attachments double, would stay near 80%.

Partial use is the hidden half of the story. The table below shows the real price per 1,000 when a customer sends all, half or a quarter of what their plan includes. Plunk has no bundle (flat €1.00 at any use), and Loops' price depends on sends per contact rather than an allowance.

| Plan | Full use | 50% use | 25% use |
| :--- | ---: | ---: | ---: |
| Resend Pro $20 / 50k | $0.40 | $0.80 | $1.60 |
| Resend Scale $650 / 1M | $0.65 | $1.30 | $2.60 |
| useSend $10 minimum / 25k | $0.40 | $0.80 | $1.60 |
| EmailOctopus $44.50 / 100k allowance | $0.45 | $0.89 | $1.78 |
| MailBluster Managed $59 / 50k | $1.18 | $2.36 | $4.72 |
| Postmark Basic $15 / 10k | $1.50 | $3.00 | $6.00 |
| Mailgun Foundation $35 / 50k | $0.70 | $1.40 | $2.80 |
| SendGrid Essentials $19.95 / 50k | $0.40 | $0.80 | $1.60 |
| Brevo Starter $82 / 100k | $0.82 | $1.64 | $3.28 |
| Loops 100k contacts ($399) at 4 / 10 / 30 sends per contact | $1.00 | $0.40 | $0.13 |

## Four mechanics decide who actually makes money

**Unused quota ("breakage") is where bundles earn their margin.** A Resend Pro customer who sends all 50,000 emails leaves Resend about 47% on the realistic cost line; the same customer sending 12,500 pays the same $20, and Resend keeps about **85%**. EmailOctopus is the starkest case: at its allowance a large tier earns about 39%, but at four sends per subscriber it earns 72–76%. Every bundle seller in this market (Resend, Postmark, Mailgun, SendGrid, Brevo, MailBluster Managed, EmailOctopus) prices the bundle so that a fully used plan is thin but acceptable, then profits from the typical customer who buys headroom. Brevo and MailBluster show the mirror image: their prepaid credits **never expire** ([Brevo pricing FAQ](https://www.brevo.com/pricing/); [MailBluster deals](https://mailbluster.com/deals)), so they earn no breakage and instead charge a higher unit price (Brevo's credits cost 1.6 to 3.5 times its subscription rate at the same volume).

**Contact-based pricing charges light senders the most.** Loops and EmailOctopus charge for the list, not the mail, so the same $399 Loops plan costs $1.00 per 1,000 emails for a weekly newsletter and $0.13 for a daily one. That suits marketing teams whose list size tracks their business size, and it gives the vendor predictable revenue, but it fits developers sending password resets and receipts badly: their "contacts" are every user of their app, and the email count is driven by user activity, not a list. That is why the developer-facing products (Resend's transactional side, useSend, Plunk, Postmark, Mailgun, SendGrid) all price by the email.

**Bring-your-own SES sells software, not sending.** EmailOctopus Connect, MailBluster's bring-your-own plans, and self-hosted useSend and Plunk let the customer pay Amazon directly, so the vendor's revenue is almost pure software margin: MailBluster's $0.60 per 1,000 is six times Amazon's fee, and EmailOctopus Connect at 100,000 subscribers is $178 a month against an Amazon bill of about $40. The model shifts the hardest work onto the customer: opening an AWS account, getting out of the SES sandbox, and paying AWS in US dollars. New AWS customers now also land on Essentials at $0.16, which MailBluster's own FAQ has quietly started quoting. For an Ethiopian developer, that hardest step (a working dollar card for AWS) is exactly the problem Lakio exists to remove ([risk R2](../../product/open-questions-and-risks.md#risks)), so bring-your-own is not a model Lakio should copy, but it is a useful ceiling: a technically capable Ethiopian customer who can pay AWS directly can always fall back to self-hosting useSend or Plunk at about $0.10 per 1,000 plus their own server.

**Attachments are a cost most competitors absorb silently.** Amazon's $0.12 per GB data charge makes a 1 MB PDF email cost 2.6 times a plain one. Only Plunk prices this, by counting any email with an attachment as two ([Plunk docs: Billing](https://docs.useplunk.com/concepts/billing)); the rest charge a flat per-email price and lose margin on invoice and statement senders. Two smaller billing details follow the same logic: Amazon bills per recipient, so every competitor that counts emails counts recipients (Plunk says so explicitly), and inbound mail costs Amazon money too, so Resend and Plunk both count received emails against the customer's quota.

### Billing terms and currencies at a glance

| Provider | Billing period | Annual discount | Currencies | Payment | Free tier |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Resend | Monthly only | None (annual commitments via sales) | USD | Major credit cards | 3,000 / month, 100 / day |
| useSend Cloud | Monthly, $10 minimum | None | USD | Not stated | Not advertised (3,000 in code) |
| Plunk | Monthly, pay per use, spend caps | None | EUR | Cards via Stripe, no prepaid cards | 1,000 / month |
| Loops | Monthly, in advance | None listed | USD | Not stated | 1,000 contacts, 4,000 sends / 30 days |
| EmailOctopus (both) | Monthly or yearly up front | About 10% | USD, GBP, EUR, CAD, AUD | Card or PayPal via Stripe | 2,500 subscribers (10,000 emails on standard) |
| MailBluster | Monthly or yearly, plus monthly usage | 28.6% on BYO plans; 10% or 28.6% on Managed (sources disagree) | "$" only | Manual invoice payment, no VAT | 3,000 emails total, once |
| Postmark | Monthly only | None | USD | Cards only | 100 / month |
| Mailgun | Monthly, first month prorated | None listed | USD, EUR, GBP | Card | 3,000 / month, 100 / day |
| SendGrid | Monthly, overage next month | None listed | USD | Card | 60-day trial only |
| Brevo | Monthly or yearly; credits one-off | 10% | 17 currencies | Card | 300 / day |

Sources are the provider sections above. **None of the ten sells in birr or any East African currency.**

### What changed since the November 2026 snapshot

| Item | November snapshot said | December research found |
| :--- | :--- | :--- |
| Plunk price | $0.001 per email | **€0.001 per email**; attachment emails count double; inbound billed; prepaid cards refused |
| Plunk free tier | 1,000 a month | Same; a tracker says it was cut from 3,000 in April 2026 ([AgentDeals](https://agentdeals.dev/vendor/plunk), unverified) |
| EmailOctopus upper tiers | From third-party trackers | Confirmed from EmailOctopus's own price file; same figures; 44 tiers per product |
| EmailOctopus dedicated IP | "Historically $29 a month" | Not on any current page; dropped |
| MailBluster Managed overage | $0.80 per 1,000 at top tiers | **$1.23–$1.96**; the $0.80 was placeholder text; packs now reach 1M ($1,073) |
| MailBluster BYO plans | $60 a year + $0.60 per 1,000 | Also $7 monthly; new Executive plan $14 / $10 |
| Loops dedicated IP | None offered | Exists in Loops' API; no published price |
| SES Essentials | Bundles VDM, Mail Manager and 1,000 tenants | Bundles **VDM only**; tenants free only on Enterprise |
| À la carte + VDM + tenants vs Essentials | $0.175 vs $0.160 | $0.175 vs about $0.165 (Essentials pays tenant fees too); à la carte without VDM about $0.105 |
| Base64 growth and plain-mail data | 33%; $0.34 for 100,000 plain emails | About **37%**; $0.36 (AWS uses decimal GB) |
| 1 MB PDF cost | $0.26 per 1,000 | **$0.27** per 1,000 |
| "Mature" variable cost | $0.255 per 1,000 | **$0.20** full-featured, **$0.11** lean; hosting moved to fixed costs |
| Realistic margins | Resend Pro at full use 33%; EmailOctopus 10k at allowance 40% | 47% and 52% under the new cost line |
| Resend, Loops, Postmark, Mailgun, SendGrid, Brevo headline prices | – | Unchanged |

## What this means for Lakio's birr pricing

### Lakio's cost floor is about 20 birr per 1,000, and 48 with PDFs

At a buffered internal rate of 175 ETB per dollar (the buffer and the bank rates are in [`ethiopia-economics-and-compliance.md`](ethiopia-economics-and-compliance.md)), Lakio's lean all-in cost of about $0.114 per 1,000 is about **20 birr per 1,000 plain emails**. If Lakio's account is left on Essentials, it becomes about **30 birr**; with a 1 MB PDF in every email it becomes about **48 birr** on à la carte. Competitor prices converted at the same 175 rate show where Lakio sits:

| Reference price | Per 1,000 in USD | Per 1,000 in birr at 175 |
| :--- | ---: | ---: |
| Lakio's own cost, plain mail (lean, à la carte) | $0.114 | ≈ 20 |
| Lakio's own cost, 1 MB PDF | $0.276 | ≈ 48 |
| Cheapest managed rates (Resend Pro 100k, SendGrid Essentials 100k) | $0.35 | ≈ 61 |
| useSend Cloud, Resend Pro 50k at full use | $0.40 | ≈ 70 |
| Resend Scale 1M, Mailgun 50k–1M | $0.65–$0.80 | ≈ 114–140 |
| Plunk (if €1 = $1, a floor) | $1.00+ | ≈ 175+ |
| Postmark Basic 10k, Mailgun Basic 10k | $1.50 | ≈ 263 |
| Resend Pro at 10k (a $20 plan used for 10,000 emails) | $2.00 | ≈ 350 |

The smallest customers are where global providers are most expensive, because of monthly minimums: an Ethiopian developer sending 10,000 emails a month pays $10–$20 (about 1,750–3,500 birr) to any of them, plus the cost of getting dollars onto a card that the provider will accept. A prepaid birr wallet with no monthly fee undercuts all of them at that size even at a high per-email rate.

### The November sample tiers still work, with more room than first modelled

The sample tiers in [`ethiopia-economics-and-compliance.md`](ethiopia-economics-and-compliance.md) run from 140 birr per 1,000 (pay-as-you-go) down to 60 birr per 1,000 (500,000 emails), and were costed at $0.18 per 1,000. Re-costed at the new lean line ($0.114, 20 birr at 175) with Chapa's 2.875% fee, and still excluding servers and staff, the margins rise:

| Sample tier (net of VAT) | Price per 1,000 | Margin, plain mail | Margin if every email carries a 1 MB PDF |
| :--- | ---: | ---: | ---: |
| Pay-as-you-go | 140 birr | ≈ 83% | ≈ 63% |
| Starter (2,500 birr for 25,000) | 100 birr | ≈ 77% | ≈ 49% |
| Growth (7,500 birr for 100,000) | 75 birr | ≈ 70% | ≈ 33% |
| Enterprise (30,000 birr for 500,000) | 60 birr | ≈ 64% | ≈ 17% |

Two conclusions follow. First, plain transactional mail is comfortable at every sample tier, and the 60-birr top tier sits right at the cheapest global managed price (about 61 birr), so Lakio does not need to go lower to be competitive. Second, the risk is concentrated in attachment-heavy customers (invoices, bank statements, payslips), which are likely to be common among Addis Ababa businesses; at the large tiers they could take most of the margin. Plunk's "an email with an attachment counts as two" rule would restore those margins to roughly the plain-mail level, and it is simple to explain.

### Fixed costs, not per-email costs, decide when Lakio breaks even

Because every competitor's per-email margin is large, the real question for Lakio is volume against fixed costs (servers, database, monitoring, the owner's time), which no competitor publishes and which this research did not measure. As an illustration only: at the Growth tier each 1,000 plain emails contributes about 53 birr after Amazon and Chapa, so if fixed infrastructure cost $100 a month (an illustrative figure, not a researched one; about 17,500 birr at 175), Lakio would need roughly 330,000 billed emails a month to cover it. Pricing higher at the small end, where Lakio is still far cheaper than any foreign option, reaches that point sooner.

### Options for BZ-1, and what the competitors' choices suggest

The plan shape is the owner's decision in [M4](../../roadmap/m4-money.md) ([`BZ-1`](../../product/open-questions-and-risks.md#m4-money)). The research points to three shapes:

| Option | Who does this | What it earns | Fit for Lakio |
| :--- | :--- | :--- | :--- |
| **A. Prepaid birr wallet, priced per 1,000, cheaper per email for bigger top-ups** (recommended) | Plunk and useSend (per email, no bundle), Brevo and MailBluster credits (prepaid, no expiry) | Full per-email margin on every email; no breakage; revenue arrives before Amazon is paid | Matches the existing wallet design, the developer audience and the cash-flow need behind [R2](../../product/open-questions-and-risks.md#risks); simplest to explain |
| B. Monthly bundles with an allowance and overage | Resend, Postmark, Mailgun, SendGrid, MailBluster Managed | Breakage on unused quota (often the larger share of profit) | Needs recurring payment collection, which manual Chapa and bank top-ups make awkward; can be layered on later |
| C. Contact-based plans | Loops, EmailOctopus | Predictable revenue from list size | Poor fit for transactional developer mail; heavy senders can become loss-making |

Whichever shape is chosen, the competitor evidence supports five rules: bill **per recipient**, as Amazon does; count **emails with attachments as more than one** (Plunk's double count is the market precedent); confirm the AWS account is **switched from Essentials to à la carte** in us-east-2 before sending at scale, since a new account defaults to the dearer plan; keep the **exchange-rate buffer** and review prices when the birr moves, since wallet balances are held in birr while Amazon bills in dollars; and consider whether wallet credits should **expire** (for example after 12 months), which both limits exposure to a weakening birr and creates a small amount of breakage, against the goodwill that Brevo and MailBluster buy with credits that never expire.

## Conclusion

The market's prices are not set by Amazon's cost, which is identical for every SES reseller at every volume, but by what each audience will pay for convenience: about $0.35–$0.40 per 1,000 for price-sensitive developers at volume, about $1 for small senders and marketers, and several dollars for light senders on contact plans. The one honest market price for the sending layer itself is EmailOctopus's implied $0.167 per 1,000, roughly 1.7 times Amazon's fee; everything above that is payment for software, convenience, support, and above all for unused quota. Lakio's edge is therefore not a lower cost (it buys from Amazon at the same price as everyone) but access: a birr wallet with no monthly minimum removes the dollar-card barrier and the $10–$20 floor that every foreign provider imposes on small Ethiopian senders.

That changes what matters in BZ-1. Margin per plain email is safe across the whole range of sensible birr prices, so the decisions with real money at stake are the ones that protect against the two costs competitors manage badly or not at all: attachments, which can turn a 64% tier into a 17% tier, and currency drift between a birr top-up and a dollar Amazon bill. Pricing attachment emails as more than one, keeping the account on à la carte, and setting a review rhythm for the exchange-rate buffer matter more to Lakio's profit than whether the top tier is 60 or 75 birr per 1,000.
