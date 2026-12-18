#!/usr/bin/env python3
"""sales-analytics engine. Needs Python 3.10+ and pandas.

Commands
  validate  FILE                                   propose column mapping + coverage
  decompose --before A,B,C --now A,B,C [--names n1,n2,n3]
                                                   split change in A*B*C into contributions
  rfm       FILE --asof YYYY-MM-DD [--date C --customer C --amount C]
  anomalies FILE [--date C --amount C --freq D]    robust z-score flags (|z| > 3.5)
  backtest  FILE [--date C --amount C --freq M --horizon 3 --folds 3]
                                                   naive baselines vs trend+season, WAPE
  lift      FILE --score C --outcome C             decile lift table

Source: new code (method ideas credited in references/*.md). MIT licence.
"""
import argparse, json, math, sys

try:
    import pandas as pd
    import numpy as np
except ImportError:
    sys.exit("pandas is required: pip install pandas")

DATE_HINTS = ["order_date", "close_date", "closedate", "date", "created_at", "created", "timestamp"]
AMOUNT_HINTS = ["revenue", "amount", "total", "sales", "value", "price", "arr", "acv"]
CUSTOMER_HINTS = ["customer_id", "customer", "account_id", "account", "client", "email"]


def read(path):
    if path.endswith((".xlsx", ".xls")):
        return pd.read_excel(path)
    if path.endswith(".parquet"):
        return pd.read_parquet(path)
    return pd.read_csv(path)


def guess(df, hints):
    cols = {c.lower(): c for c in df.columns}
    for h in hints:
        if h in cols:
            return cols[h]
    for h in hints:
        for lc, c in cols.items():
            if h in lc:
                return c
    return None


def cols(df, a):
    d = a.date or guess(df, DATE_HINTS)
    m = a.amount or guess(df, AMOUNT_HINTS)
    c = getattr(a, "customer", None) or guess(df, CUSTOMER_HINTS)
    if not d or not m:
        sys.exit(f"could not find date/amount columns in {list(df.columns)}; pass --date/--amount")
    return d, m, c


def out(obj):
    print(json.dumps(obj, indent=1, default=str))


# ---------- validate
def cmd_validate(a):
    df = read(a.file)
    d, m, c = guess(df, DATE_HINTS), guess(df, AMOUNT_HINTS), guess(df, CUSTOMER_HINTS)
    rep = {"rows": len(df), "columns": list(df.columns),
           "proposed": {"date": d, "amount": m, "customer": c}}
    if d:
        dt = pd.to_datetime(df[d], errors="coerce")
        rep["date_unparsed_rows"] = int(dt.isna().sum())
        rep["first_date"], rep["last_date"] = dt.min(), dt.max()
        rep["days_covered"] = int((dt.max() - dt.min()).days) + 1 if dt.notna().any() else 0
    if m:
        amt = pd.to_numeric(df[m], errors="coerce")
        rep["amount_null_rows"] = int(amt.isna().sum())
        rep["amount_negative_rows"] = int((amt < 0).sum())
        if c:
            rep["revenue_share_with_customer_id"] = round(
                float(amt[df[c].notna()].sum() / amt.sum()), 4) if amt.sum() else None
    rep["duplicate_rows"] = int(df.duplicated().sum())
    out(rep)


# ---------- decompose
def decompose(before, now):
    yb, yn = math.prod(before), math.prod(now)
    dy = yn - yb
    ok = all(x > 0 for x in before + now) and yb != yn
    if ok:
        shares = [math.log(n / b) / math.log(yn / yb) for b, n in zip(before, now)]
        return dy, [dy * s for s in shares], "log (order-independent)"
    contrib, cur = [], list(before)
    for i in range(len(before)):
        prev = math.prod(cur)
        cur[i] = now[i]
        contrib.append(math.prod(cur) - prev)
    return dy, contrib, "sequential substitution in the order given"


def cmd_decompose(a):
    b = [float(x) for x in a.before.split(",")]
    n = [float(x) for x in a.now.split(",")]
    names = a.names.split(",") if a.names else [f"f{i+1}" for i in range(len(b))]
    dy, c, method = decompose(b, n)
    out({"before": math.prod(b), "now": math.prod(n), "change": dy, "method": method,
         "contributions": {k: round(v, 2) for k, v in zip(names, c)},
         "check_sum": round(sum(c), 2)})


# ---------- rfm
SEGMENTS = [("Champions", lambda r, f: r >= 4 and f >= 4),
            ("Loyal", lambda r, f: r >= 3 and f >= 4),
            ("Promising", lambda r, f: r >= 4 and f <= 2),
            ("At risk", lambda r, f: r <= 2 and f >= 3),
            ("Hibernating", lambda r, f: r <= 2 and f <= 2),
            ("Needs attention", lambda r, f: True)]


def quint(s, reverse=False):
    q = pd.qcut(s.rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    return 6 - q if reverse else q


def cmd_rfm(a):
    df = read(a.file)
    d, m, c = cols(df, a)
    if not c:
        sys.exit("no customer column; pass --customer")
    df[d] = pd.to_datetime(df[d], errors="coerce")
    asof = pd.Timestamp(a.asof)
    df = df[df[d] <= asof]
    g = df.groupby(c).agg(last=(d, "max"), F=(d, lambda x: x.dt.date.nunique()), M=(m, "sum"))
    g["R_days"] = (asof - g["last"]).dt.days
    if len(g) < 5:
        sys.exit("fewer than 5 customers: RFM not meaningful")
    g["R"], g["Fs"], g["Ms"] = quint(g["R_days"], reverse=True), quint(g["F"]), quint(g["M"])
    g["segment"] = [next(n for n, f in SEGMENTS if f(r, fr)) for r, fr in zip(g["R"], g["Fs"])]
    tot = g["M"].sum()
    summ = g.groupby("segment").agg(customers=("M", "size"), revenue=("M", "sum"))
    summ["revenue_share"] = (summ["revenue"] / tot).round(4)
    out({"asof": asof.date(), "customers": len(g), "segments": summ.reset_index().to_dict("records"),
         "value_at_risk": round(float(g.loc[g.segment == "At risk", "M"].sum()), 2)})
    if a.save:
        g.reset_index().to_csv(a.save, index=False)


# ---------- series helpers
def series(a):
    df = read(a.file)
    d, m, _ = cols(df, a)
    df[d] = pd.to_datetime(df[d], errors="coerce")
    df[m] = pd.to_numeric(df[m], errors="coerce")
    x = df.dropna(subset=[d, m]).set_index(d)[m]
    f = a.freq.upper()
    for cand in ({"M": "ME", "Q": "QE", "Y": "YE"}.get(f, f), f):
        try:  # pandas >= 2.2 wants ME/QE/YE; older pandas wants M/Q/Y
            return x.resample(cand).sum()
        except ValueError:
            continue
    sys.exit(f"unsupported --freq {a.freq}")


def cmd_anomalies(a):
    s = series(a)
    if a.freq.upper().startswith("D"):
        grp = s.index.dayofweek
    else:
        grp = np.zeros(len(s), dtype=int)
    flags = []
    for k in np.unique(grp):
        sub = s[grp == k]
        med = sub.median()
        mad = (sub - med).abs().median()
        if mad == 0:
            continue
        z = 0.6745 * (sub - med) / mad
        for t, zv in z[z.abs() > 3.5].items():
            flags.append({"period": t.date(), "value": round(float(s[t]), 2),
                          "expected": round(float(med), 2), "robust_z": round(float(zv), 2)})
    out({"periods": len(s), "flags": sorted(flags, key=lambda x: str(x["period"]))})


def wape(act, fc):
    act, fc = np.asarray(act, float), np.asarray(fc, float)
    return float(np.abs(act - fc).sum() / act.sum()) if act.sum() else None


def season_len(freq):
    f = freq.upper()
    return 12 if f.startswith("M") else 52 if f.startswith("W") else 7 if f.startswith("D") else 4


def fc_trend_season(train, h, L):
    y = train.values.astype(float)
    t = np.arange(len(y))
    if len(y) >= 2 * L:
        idx = np.arange(len(y)) % L
        seas = np.array([y[idx == i].mean() for i in range(L)]) - y.mean()
    else:
        seas = np.zeros(L)
    yd = y - seas[t % L]
    b, c = np.polyfit(t, yd, 1)
    tf = np.arange(len(y), len(y) + h)
    return b * tf + c + seas[tf % L]


def cmd_backtest(a):
    s = series(a)
    L, h = season_len(a.freq), a.horizon
    need = L + h * a.folds
    if len(s) < need:
        sys.exit(f"need at least {need} periods for this backtest, have {len(s)}")
    res = {"seasonal_naive": [], "moving_avg_3": [], "trend_season": []}
    acts, fcs = [], {k: [] for k in res}
    for f in range(a.folds, 0, -1):
        cut = len(s) - f * h
        train, test = s.iloc[:cut], s.iloc[cut:cut + h]
        preds = {
            "seasonal_naive": train.iloc[-L:].values[:h] if len(train) >= L else np.repeat(train.iloc[-1], h),
            "moving_avg_3": np.repeat(train.iloc[-3:].mean(), h),
            "trend_season": fc_trend_season(train, h, L),
        }
        acts.extend(test.values)
        for k, p in preds.items():
            fcs[k].extend(p[:len(test)])
    summary = {}
    for k in res:
        act, fc = np.array(acts), np.array(fcs[k])
        summary[k] = {"WAPE": round(wape(act, fc), 4),
                      "bias": round(float((fc - act).sum() / act.sum()), 4)}
    base = min(summary["seasonal_naive"]["WAPE"], summary["moving_avg_3"]["WAPE"])
    best = min(summary, key=lambda k: summary[k]["WAPE"])
    use = best if best == "trend_season" and summary[best]["WAPE"] <= 0.9 * base else (
        "seasonal_naive" if summary["seasonal_naive"]["WAPE"] <= summary["moving_avg_3"]["WAPE"] else "moving_avg_3")
    nxt = fc_trend_season(s, h, L) if use == "trend_season" else (
        s.iloc[-L:].values[:h] if use == "seasonal_naive" else np.repeat(s.iloc[-3:].mean(), h))
    out({"periods": len(s), "freq": a.freq, "horizon": h, "folds": a.folds, "backtest": summary,
         "recommended": use, "rule": "trend_season only if WAPE beats best baseline by >=10% relative",
         "next_forecast": [round(float(x), 2) for x in nxt]})


# ---------- lift
def cmd_lift(a):
    df = read(a.file)
    y = pd.to_numeric(df[a.outcome], errors="coerce")
    sc = pd.to_numeric(df[a.score], errors="coerce")
    d = pd.DataFrame({"s": sc, "y": y}).dropna()
    if d["y"].sum() == 0:
        sys.exit("no positive outcomes")
    d["decile"] = 10 - pd.qcut(d["s"].rank(method="first"), 10, labels=False)
    base = d["y"].mean()
    t = d.groupby("decile").agg(n=("y", "size"), conversions=("y", "sum"), rate=("y", "mean"))
    t["lift"] = (t["rate"] / base).round(2)
    t["cum_capture"] = (t["conversions"].cumsum() / d["y"].sum()).round(3)
    out({"rows": len(d), "base_rate": round(float(base), 4),
         "top_decile_lift": float(t.loc[1, "lift"]),
         "capture_top20pct": float(t.loc[2, "cum_capture"]),
         "deciles": t.reset_index().round(4).to_dict("records")})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)
    v = sp.add_parser("validate"); v.add_argument("file")
    dc = sp.add_parser("decompose"); dc.add_argument("--before", required=True)
    dc.add_argument("--now", required=True); dc.add_argument("--names")
    for name in ("rfm", "anomalies", "backtest"):
        x = sp.add_parser(name); x.add_argument("file")
        x.add_argument("--date"); x.add_argument("--amount"); x.add_argument("--customer")
        if name == "rfm":
            x.add_argument("--asof", required=True); x.add_argument("--save")
        else:
            x.add_argument("--freq", default="D" if name == "anomalies" else "M")
        if name == "backtest":
            x.add_argument("--horizon", type=int, default=3); x.add_argument("--folds", type=int, default=3)
    lf = sp.add_parser("lift"); lf.add_argument("file")
    lf.add_argument("--score", required=True); lf.add_argument("--outcome", required=True)
    a = p.parse_args()
    {"validate": cmd_validate, "decompose": cmd_decompose, "rfm": cmd_rfm, "anomalies": cmd_anomalies,
     "backtest": cmd_backtest, "lift": cmd_lift}[a.cmd](a)


if __name__ == "__main__":
    main()
