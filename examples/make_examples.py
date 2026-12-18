"""Generate synthetic example data (no real customers). Run: python3 make_examples.py"""
import numpy as np, pandas as pd
rng = np.random.default_rng(7)
days = pd.date_range("2024-01-01", "2026-06-30", freq="D")
rows = []
for d in days:
    season = 1 + 0.25 * np.sin(2 * np.pi * d.dayofyear / 365)
    n = rng.poisson(6 * season * (1 + 0.0004 * (d - days[0]).days))
    for _ in range(n):
        rows.append((d.date(), f"C{rng.integers(1, 400):04d}", round(float(rng.gamma(2, 60)), 2)))
rows.append((pd.Timestamp("2025-11-28").date(), "C0001", 25000.0))  # planted anomaly
pd.DataFrame(rows, columns=["order_date", "customer_id", "revenue"]).to_csv("orders.csv", index=False)
n = 5000
x1, x2 = rng.normal(size=n), rng.normal(size=n)
p = 1 / (1 + np.exp(-(-2.5 + 1.2 * x1 + 0.6 * x2)))
y = rng.binomial(1, p)
score = 1.2 * x1 + 0.6 * x2 + rng.normal(scale=0.8, size=n)
pd.DataFrame({"lead_id": range(n), "score": score.round(3), "converted": y}).to_csv("leads.csv", index=False)
