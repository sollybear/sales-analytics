# Segmentation
<!-- source: RFM idea from aasimansari1/Sales-Forecasting-System analytics_service.py (rewritten: quintiles, named segments with actions, no fixed score cut-offs) -->

## RFM (customers with repeat purchases)
1. Per customer: **R** = days since last purchase, **F** = distinct purchase count, **M** = revenue. Use one analysis date, stated.
2. Score each from 1 to 5 by quintile, where 5 is best (R reversed). Use rank-based quintiles so ties don't break the bins.
3. Name segments from the R and F scores. Not the summed score: summing hides who is slipping.

| Segment | Rule | Default action |
|---|---|---|
| Champions | R ≥ 4, F ≥ 4 | Referral or case-study ask; early access |
| Loyal | R ≥ 3, F ≥ 4 | Cross-sell what their peers buy |
| Promising | R ≥ 4, F ≤ 2 | Second-purchase nudge within their usual gap |
| Needs attention | R = 3, F = 3 | A check-in from the account owner |
| At risk | R ≤ 2, F ≥ 3 | A personal win-back that acknowledges the gap; no discount first |
| Hibernating | R ≤ 2, F ≤ 2 | Low-cost reactivation, or let them go |

4. Report each segment's count, its share of revenue, and its value at risk (the M of at-risk customers).

`sa.py rfm FILE --asof YYYY-MM-DD` does steps 1–4.

## B2B accounts (few, large customers)
RFM is weak with under about 200 customers. Use a 2×2 instead:
- **Value:** current ARR, or the last 12 months' revenue.
- **Risk:** signals the user has, such as usage decline, a renewal within 120 days, support escalations, champion loss, or a missed QBR.

Quadrants: protect (high value, high risk) → grow (high value, low risk) → fix or automate (low value, high risk) → maintain.

Peer-group white space: group accounts by size, industry and use case, and list the products most peers own that this account doesn't.
