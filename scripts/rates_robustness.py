# The rates story rests on CME volume tracking Treasury debt. Both rise over time, so a raw
# correlation proves little. Three harder tests: year-on-year changes (which also strip out
# seasonality), quarter-on-quarter changes, and levels with a time trend taken out first.
import os, csv, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
rd = lambda n: {r["quarter"]: r for r in csv.DictReader(open(os.path.join(D, n)))}
C, V, T, B = rd("cme_adv.csv"), rd("vol_quarterly.csv"), rd("tff_treasury_quarterly.csv"), rd("bgc_segments_q.csv")
debt = {}
for r in csv.DictReader(open(os.path.join(D, "marketable_debt_monthly.csv"))):
    y, m = int(r["month_end"][:4]), int(r["month_end"][5:7])
    if m % 3 == 0: debt[f"{m//3}Q{y}"] = float(r["total_marketable_bn"])
Q = sorted([q for q in C if q in V and q in T and q in debt], key=lambda s: (s[2:], s[0]))
lg = lambda a: np.log(np.array(a, float))
adv = lg([C[q]["cme_rates_adv_k"] for q in Q])
ser = {"marketable debt": lg([debt[q] for q in Q]),
       "leveraged funds' shorts": lg([T[q]["lev_short_k"] for q in Q]),
       "2y yield swings": lg([V[q]["ust2y_daily_vol_bp"] for q in Q]),
       "10y yield swings": lg([V[q]["ust10y_daily_vol_bp"] for q in Q])}
n = len(Q); t = np.arange(n)
def detrend(x):
    X = np.c_[np.ones(n), t]; b, *_ = np.linalg.lstsq(X, x, rcond=None); return x - X @ b
print(f"{n} quarters {Q[0]}-{Q[-1]}; correlations of log CME rates ADV with each driver")
print(f"{'driver':26s} {'levels':>7s} {'detrended':>9s} {'q/q chg':>8s} {'y/y chg':>8s}")
res = {}
for k, x in ser.items():
    lv = np.corrcoef(adv, x)[0, 1]; dt = np.corrcoef(detrend(adv), detrend(x))[0, 1]
    qq = np.corrcoef(np.diff(adv), np.diff(x))[0, 1]; yy = np.corrcoef(adv[4:] - adv[:-4], x[4:] - x[:-4])[0, 1]
    res[k] = (lv, dt, qq, yy)
    print(f"{k:26s} {lv:+7.2f} {dt:+9.2f} {qq:+8.2f} {yy:+8.2f}")
# year-on-year growth regression: does debt growth still explain volume growth once shorts and 2y swings are in?
yy = lambda x: x[4:] - x[:-4]
X = np.c_[np.ones(n - 4), yy(ser["marketable debt"]), yy(ser["leveraged funds' shorts"]), yy(ser["2y yield swings"])]
b, *_ = np.linalg.lstsq(X, yy(adv), rcond=None)
fit = X @ b; r2 = 1 - ((yy(adv) - fit) ** 2).sum() / ((yy(adv) - yy(adv).mean()) ** 2).sum()
se = np.sqrt(np.diag(((yy(adv) - fit) ** 2).sum() / (len(fit) - 4) * np.linalg.inv(X.T @ X)))
print(f"y/y log growth of CME rates ADV on debt, shorts, 2y swings ({len(fit)} obs, overlapping, so t-stats flatter): R2 {r2:.2f}")
for nm, v, s in zip(["const", "debt", "lev shorts", "2y swings"], b, se):
    print(f"  {nm}: {v:+.2f} (t {v / s:+.1f})")
# annual turnover of the debt
print("CME rates ADV per $1tn of marketable debt, by year:")
for yr in ("2021", "2022", "2023", "2024", "2025", "2026"):
    qs = [q for q in Q if q[2:] == yr]
    print(f"  {yr}: {np.mean([float(C[q]['cme_rates_adv_k']) / debt[q] * 1000 for q in qs]):,.0f}k ({len(qs)} qtrs)")
