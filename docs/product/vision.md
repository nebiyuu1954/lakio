- **Status:** accepted
- **Last reviewed:** 2026-12-16
- **Owner:** Nebiyu

# Vision

> **Email delivery, made simple.** Email infrastructure for developers and businesses.

## What Lakio is

A reliable, multi-tenant email sending platform built on Amazon SES for **Ethiopian and regional developers and businesses**, priced in **Ethiopian birr** with local payment methods (CBE and Telebirr transfers first, Chapa later).

## Who it is for

| Who | What they need |
| :--- | :--- |
| Startups and fintechs | OTPs, receipts, and notifications sent reliably from their own code. |
| Developers before launch | A safe way to test without real sends or cost (the Sandbox Inbox). |
| Finance staff | To pay and get VAT invoices without touching API keys. |
| Later (v2): SMEs and marketing teams | SMTP for WordPress/Odoo, templates, contacts, and campaigns. |

## Why it can win

- **Local payment.** International providers need a foreign card and charge in dollars; Lakio takes birr through transfers Ethiopian businesses already use.
- **Simple and correct.** A small API that never double-sends, keeps each customer's data separate, and explains every failure.
- **Safe shared sending.** Vetting, per-customer reputation tracking, and automatic pausing protect every customer's deliverability.

## How it is built

A Django modular monolith (`accounts`, `mail`, `billing`) on one PostgreSQL database, with Celery workers and Amazon SES ([ADR-0001](../architecture/decisions/0001-modular-monolith.md), [ADR-0009](../architecture/decisions/0009-p0-delivery-core-scope.md)). Plunk, an open-source email platform, is the reference we study, not a design we copy ([`../research/plunk/`](../research/plunk/README.md)).

## The learning goal

Lakio is also how its owner learns Django, PostgreSQL, Celery, and backend architecture. Two rules follow from that:

1. **Understand every decision before it is built.** Hard questions get researched options and a recorded decision; concepts are explained in plain language.
2. **One vertical feature at a time,** each with tests, finished before the next starts.

## Where to go next

- What ships in each version: [`versions.md`](versions.md)
- The public website, page by page: [`website.md`](website.md)
- Where we are now: [`../../PLAN.md`](../../PLAN.md)
- Words and their meaning: [`domain-glossary.md`](domain-glossary.md)
- The market research behind this: competitors, pricing, and Ethiopian rules: [`../research/market/`](../research/market/README.md)
