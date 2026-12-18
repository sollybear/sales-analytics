# Lead and account scoring
<!-- source: ideas from olivierzach/tricentis-lead-scoring (no licence: ideas only, rewritten). Decile-lift evaluation and rules-first approach are new -->

## 1. Rules first, model second
Under about 1,000 labelled outcomes, a transparent points model beats machine learning:
- Pick 4 to 8 attributes with a clear story: fit (size, industry, role), intent (pricing-page visits, demo requested) and timing (trigger events).
- Points for each attribute = the conversion rate in that bucket minus the overall rate. Calibrate this on historical leads.
- Write the weights down. The sales team should be able to recite them.

With more data, a logistic regression or gradient boosting model is fine. Keep a holdout set split by time, and leave out anything that is only known after conversion (leakage: "meeting held", "opportunity created").

## 2. Evaluate the way it's used
Sales works the top of the list, so judge the score at the top:
- **Decile lift:** conversion rate in each score decile ÷ the overall rate. A useful score has top-decile lift of 2x or more.
- **Precision at capacity:** of the N leads the team can work this week, how many convert?
- **Capture:** the share of all conversions that land in the top 20% of scores.

ROC AUC alone is not enough: it rewards ordering at the bottom too.

`sa.py lift FILE --score COL --outcome COL` gives the decile table.

## 3. Turn it into action
- **Routing:** the top decile goes to an AE within 24 hours, the next 2 deciles to SDR sequences, the rest to nurture.
- Agree service levels per band with an owner. Re-check lift monthly; if top-decile lift drops below the agreed level, re-calibrate.
