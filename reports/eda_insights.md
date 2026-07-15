# Phase 2 — EDA Business Insights

Dataset: 8,469 customer support tickets (cleaned). Charts in `reports/figures/`.

1. **Ticket categories are evenly split** across 5 types (Refund 1752, Technical 1747,
   Cancellation 1695, Product inquiry 1641, Billing 1634). No dominant issue type →
   balanced support staffing, not specialization.
2. **67.3% of tickets are unresolved** (34.0% Pending + 33.3% Open); only 32.7% Closed.
   Major operational backlog.
3. **Average customer satisfaction is 2.99/5** — below midpoint across every category →
   systemic dissatisfaction.
4. **Refund requests score lowest (2.93)**; Billing & Cancellation highest (3.03).
   Refund handling is the weakest experience.
5. **~25% of tickets are Critical in every category** — priority appears inflated /
   mis-triaged; the Priority field is unreliable as-is.
6. **Complaints spread thinly across 42 products**; the top product (Canon EOS, 240) is
   only ~2.8% of volume → no single problem product.
7. **Electronics / smart-home devices dominate the top 5** (Canon EOS, GoPro Hero, Nest
   Thermostat, Philips Hue, Amazon Echo) → hardware/IoT setup issues drive volume.
8. **~353 tickets/month**, roughly flat across 2020–2021 → predictable capacity planning.
9. **Near-zero correlation** between age, satisfaction, and resolution time → demographics
   don't predict outcomes; issue *content* matters (motivates NLP + ML in Phases 3–4).
10. **Median age 44 (18–70), even gender split** → broad mainstream customer base.

## Data-quality observations
- Timestamp columns (`First Response Time`, `Time to Resolution`) are randomly generated
  (resolution durations come out negative/centered on zero) → resolution-time is not a
  reliable target; we predict **Ticket Type** instead.
- Several distributions are near-uniform because the dataset is largely synthetic (Kaggle).
