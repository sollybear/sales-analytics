# Forecasting and anomalies
<!-- source: model menu and metrics from aasimansari1/Sales-Forecasting-System ml_service.py (rewritten). Fixes: time-ordered backtest, naive baseline, WAPE instead of MAPE, robust anomaly rule instead of fixed contamination -->

## 1. Start simple
A forecast must beat the naive baselines before anything fancier is used:
- **Seasonal naive:** same period last year (or last week for daily data).
- **Moving average:** the mean of the last k periods.

## 2. Backtest properly
- Split by time, never randomly: train on the past, test on the next h periods, and roll the origin forward at least 3 times.
- **Metrics:** WAPE = Σ|actual − forecast| ÷ Σ actual (robust to zero days), MAE, and bias = Σ(forecast − actual) ÷ Σ actual. Avoid MAPE: it blows up near zero.
- Report each model's WAPE against the baseline's. If nothing beats the baseline by at least 10% relative, use the baseline and say so.

`sa.py backtest FILE --freq M --horizon 3` runs both baselines and a linear-trend-plus-seasonality model.

## 3. B2B bookings forecast
For pipeline businesses, a stage-weighted forecast from snapshot data usually beats time series:
```
expected = Σ open_deal_amount × historical_win_rate(stage, age band, segment)
```
Calibrate the win rates on deals open at the same point in past periods. Give a range: P10 and P90 from the variation in past quarters' outcomes.

## 4. Anomalies
- Robust z-score: z = 0.6745 × (x − median) ÷ MAD, computed per weekday or season bucket where there is seasonality.
- Flag |z| > 3.5 (a standard cut-off). Don't assume a fixed share of points is anomalous.
- For each flag, give the date, the value, the expected value, and a first explanation to check (a promo, a data load, a big deal, a holiday).

`sa.py anomalies FILE` runs this.

## 5. Always report
The horizon, the method, the backtest WAPE against the baseline, a P10–P90 range, and what would break the forecast (a known launch, a price change, lost capacity).
