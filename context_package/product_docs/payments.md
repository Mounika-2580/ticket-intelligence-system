# Product Documentation — Payments

Area: Payments | Product: CloudDesk Platform

## Features
- Subscription plans: Free, Pro ($12/user/mo), Enterprise (custom).
- Payment methods: credit/debit card and ACH bank transfer.
- Auto-renewal with email reminders 7 days before each charge.
- Downloadable invoices under Billing → Invoices.

## FAQs
- **How do I update my card?** Billing → Payment Methods → Edit. Changes apply to
  the next billing cycle.
- **Can I get a refund?** Refunds are reviewed case-by-case by a billing
  specialist per the refund policy; support cannot authorize refunds directly.
- **Why was I charged twice?** Usually an authorization hold that clears in 3–5
  business days; if a real double charge persists, a specialist will investigate.
- **How do I cancel auto-renewal?** Billing → Subscription → Turn off auto-renew.

## Known Issues
- Invoices occasionally show the previous plan name for 24h after an upgrade
  (cosmetic; the amount charged is correct).
- ACH payments can take 3–5 business days to reflect as "Paid".

## Error Codes
- **PAY-402:** Payment declined by the bank — update the card or contact the bank.
- **PAY-409:** Duplicate charge detected — an auto-reversal is issued in 3–5 days.
- **PAY-423:** Subscription past due — service limited until payment succeeds.
- **PAY-500:** Payment gateway timeout — no charge made; retry shortly.
