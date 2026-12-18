# sales-analytics

A Claude skill that turns sales data into analysis and a ranked action plan, with every finding tied to an owner, a date and the money at stake.

Works with order exports, CRM opportunity exports, lead lists and spreadsheets.

## What it does

| Ask | You get |
|---|---|
| "Why did revenue drop last quarter?" | An exact KPI decomposition (customers × frequency × order value, or deals × win rate × deal size), drivers ranked by contribution, and hypotheses labelled as such |
| "Give me a sales health check" | 19 checks across revenue, customers, discounting and pipeline, with thresholds from your own history |
| "Who should we focus on?" | RFM segments (or B2B value × risk quadrants), each with its default action and value at risk |
| "What will next quarter look like?" | A backtested forecast that must beat naive baselines, measured by WAPE and bias, with a P10–P90 range |
| "Is this spike real?" | Robust anomaly flags with expected values |
| "Is our lead score any good?" | Decile lift, top-20% capture and a routing plan |

Every answer ends with an action table: finding, action, owner, date, expected impact, downside, and how you'll know.

## Install

**Claude Code**
```
git clone https://github.com/sollybear/sales-analytics.git ~/.claude/skills/sales-analytics
```

**Claude apps (where skill upload is available):** zip the folder with `SKILL.md` at the top level and upload it.

The engine needs Python 3.10+ and pandas (`pip install pandas`).

## Engine

```
python3 scripts/sa.py validate orders.csv
python3 scripts/sa.py decompose --before 1200,1.8,410 --now 1150,1.7,380 --names customers,orders_per_customer,aov
python3 scripts/sa.py rfm orders.csv --asof 2026-06-30
python3 scripts/sa.py anomalies orders.csv
python3 scripts/sa.py backtest orders.csv --freq M --horizon 3
python3 scripts/sa.py lift leads.csv --score score --outcome converted
```

`examples/make_examples.py` generates synthetic data for trying it out. It contains no real customers.

## Layout
```
SKILL.md            router, rules, output shape
references/         data-intake, kpi-tree, health-checks, segmentation,
                    forecasting, scoring, action-plan
scripts/sa.py       calculation engine
examples/           synthetic data generator
SOURCE-REVIEW.md    the 5 source repos, their weaknesses, and what was fixed
LICENSE-MATRIX.md   what was copied (nothing) vs rewritten vs ideas only
```

## Credits

Built with `/git-borg` from a review of five repositories. No files were copied; methods were rewritten. See `NOTICE` and `SOURCE-REVIEW.md`.

- [takechanman1228/claude-ecom](https://github.com/takechanman1228/claude-ecom) (MIT)
- [aasimansari1/Sales-Forecasting-System](https://github.com/aasimansari1/Sales-Forecasting-System) (MIT)
- [AmirhosseinHonardoust/Sales-Insights-SQL](https://github.com/AmirhosseinHonardoust/Sales-Insights-SQL) (MIT)
- [olivierzach/tricentis-lead-scoring](https://github.com/olivierzach/tricentis-lead-scoring) (no licence: ideas only)
- [Sven-Bo/streamlit-sales-dashboard](https://github.com/Sven-Bo/streamlit-sales-dashboard) (no licence: ideas only)

## Licence
MIT
