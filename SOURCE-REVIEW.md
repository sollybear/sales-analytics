# Source review

Built with `/git-borg` on 18 Dec 2026.
- **Keyword:** "sales analytics".
- **Intent:** create sales analytics and turn the data into action.
- **Search:** 12 expanded terms, 178 unique repos. Kept: fit score of at least 2 out of 3, pushed within the last 12 months, not a fork or archived. Ranked by stars.

## Excluded before ranking
- **Likely malware or star-farmed lures.** Examples: `tropazio04-a11y/salesforce-sales-cloud-utility` (221 stars, 4 files, asks you to download a Windows app) and a cluster of "Power BI / Streamlit Dashboard 2026" repos with about 115 stars each, pushed the same day, with no licence and almost no files.
- **Higher-starred but off-intent:** web and product analytics (umami, talivia, openanalytics), billing (meteroid), app-store SDKs (qonversion), and marketing suites.

## Top 5

| Repo | Stars | Licence | Verdict |
|---|---|---|---|
| Sven-Bo/streamlit-sales-dashboard | 374 | none | Ideas only |
| aasimansari1/Sales-Forecasting-System | 82 | MIT | Rewrite |
| takechanman1228/claude-ecom | 56 | MIT | Rewrite (strongest source) |
| olivierzach/tricentis-lead-scoring | 49 | none | Ideas only |
| AmirhosseinHonardoust/Sales-Insights-SQL | 30 | MIT | Ideas only |

## Weaknesses and fixes

**streamlit-sales-dashboard.** One 80-line app for a single Excel file, from a tutorial. Descriptive only, with no action layer and no licence.
→ Kept the idea of filterable KPI tiles. The action plan module supplies the "so what".

**Sales-Forecasting-System**
- Its MAPE adds 1e-8 to the denominator, so it blows up on zero-sales periods. → WAPE plus bias.
- It has no naive baseline to beat. → Seasonal naive and moving-average baselines, plus a rule that a model must beat the best baseline by 10%.
- Its anomaly detection assumes 5% of points are anomalies (IsolationForest, contamination=0.05). → Robust z-score with a MAD threshold of 3.5.
- Its RFM uses fixed summed-score cut-offs, which hide who is slipping. → R×F quintile segments, each with an action.
- It's a full web app with auth and Docker, far more than an analyst needs. → A single-file engine.

**claude-ecom**
- Excellent discipline: coverage reporting, hypotheses labelled as hypotheses, and evals. But it's D2C e-commerce only. → Added a B2B pipeline KPI tree, pipeline health checks, and stage-weighted forecasting.
- Its thresholds live inside its engine. → Thresholds now come from the user's own history.
- It needs Shopify or order exports. → Also handles CRM opportunity and lead files.

**tricentis-lead-scoring**
- An academic capstone, evaluated mainly on ROC AUC. It has no licence. → Rewritten as a rules-first scoring method, evaluated by decile lift, precision at capacity and capture, with routing service levels.

**Sales-Insights-SQL**
- Basic aggregates on synthetic data. → Kept only the named, reorderable query pattern, as an idea.

## New (none of the sources had these)
- Exact log-based KPI decomposition, with a fallback.
- The B2B KPI tree, and coverage derived from win rate.
- An action plan format with an owner, date, expected value, downside, and check metric.
- Account value × risk quadrants, and peer-group white space.

## Notable repos left out
`Armando-VB/sales-intelligence-skills` (MIT, 1 star) and `himanshusaleria/gtm-engine` (MIT, 21 stars) are relevant skill packs that ranked below the top 5 on stars. Worth reviewing if this repo is extended.
