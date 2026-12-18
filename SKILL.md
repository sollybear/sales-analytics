---
name: sales-analytics
description: Turn sales data into analysis and a ranked action plan. Use for questions about revenue, orders, pipeline, win rate, deal size, customers, retention, segments, forecasts, anomalies or lead and account scoring from a CRM export, order file or spreadsheet, and for a full sales performance review. Not for explaining terms when no data is involved.
---

# Sales analytics → action

Every answer ends in an action: who does what, by when, and what it's worth. Analysis that doesn't change a decision is cut.

## 1. Route the question

| The question is about | Do | Reference |
|---|---|---|
| "How did we do?" or "why did X move?" | Decompose the KPI tree, then name drivers | `references/kpi-tree.md` |
| A full review or health check | All health checks, then a ranked action plan | `references/health-checks.md` |
| Who to focus on: customers or accounts | RFM or value-and-risk segmentation | `references/segmentation.md` |
| What happens next | A forecast with a backtest against a naive baseline | `references/forecasting.md` |
| "Is this number weird?" | Robust anomaly detection | `references/forecasting.md` §4 |
| Which leads or accounts to work | Score them, and evaluate by decile lift | `references/scoring.md` |

Always start with `references/data-intake.md`. Always finish with `references/action-plan.md`.

## 2. The engine

`scripts/sa.py` runs the calculations: KPI decomposition, RFM, robust anomalies, forecast backtests and decile lift. It needs Python 3.10+ and pandas. Run `python3 scripts/sa.py --help` for the commands, and use it rather than computing in your head. If a calculation the engine doesn't cover is needed, write it in code and state its definition.

## 3. Rules

1. **Data coverage comes first.** State the date range, row count, currency, revenue definition (booked, billed, net of refunds) and how many rows were excluded, and why. Put each coverage gap next to the claim it affects.
2. **Compare like with like.** Use equal-length windows and the same point in the period. Use per-day rates when months differ in length. Don't compare a partial period with a full one.
3. **Counts with totals.** Write "41 of 230 accounts", not "18%". Below 30 observations, say the result is directional.
4. **Drivers are contributions, not causes.** "Average deal size explained £1.2M of the £1.8M drop" is a measured fact. "Because of the pricing change" is a hypothesis, so label it as one and say what would confirm it.
5. **Benchmarks come from the user's own history.** Any outside rule of thumb is labelled unsourced unless cited.
6. **Downside next to upside.** Every projected gain gets its downside case and its cost.
7. **Never invent data**, and never pass assumptions about currency, dates or definitions into the engine to make a comparison work. Ask, or say the comparison is unavailable.
8. **Nothing changes a system of record** (CRM, ad account, email tool) without the user's yes.

## 4. Output

1. **The headline:** one sentence with the number and the first action.
2. **The evidence:** a KPI table or decomposition, with coverage notes.
3. **Findings:** at most 5, ranked by money at stake.
4. **The action plan** (`references/action-plan.md` format).
5. **Data notes:** exclusions, gaps, and what more data would settle.

Tables go to a spreadsheet if the user will work with them. A full review goes to a document. A quick question gets a reply in chat.
