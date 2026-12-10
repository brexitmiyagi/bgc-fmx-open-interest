# Segment model. Each brokerage line is regressed (in logs) on the market activity that drives it,
# plus a time trend for BGC's own share gains:
#   Rates    ~ CME interest rate futures ADV
#   ECS      ~ CME energy ADV and the OVX oil volatility index (OTC Global stripped out first)
#   FX       ~ CME FX ADV
#   Equities ~ VIX
#   Credit   ~ trend only (no clean free driver)
#   Data     ~ trend only
# 2027 cases combine a path for market activity with how much of the fitted share-gain trend
# carries on (see TREND below).
# Quarterly, 1Q2021 to 3Q2026, from BGC's earnings releases, CME's earnings releases and FRED.
import os, csv, math
import numpy as np
import json

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
rd = lambda n: {r["quarter"]: r for r in csv.DictReader(open(os.path.join(D, n)))}
B, C, V = rd("bgc_segments_q.csv"), rd("cme_adv.csv"), rd("vol_quarterly.csv")
Q = [q for q in B if q in C and q in V]
Q.sort(key=lambda s: (s[2:], s[0]))
OTC_EST = 120.0  # OTC revenue isn't disclosed after Q1 2026; average of the four disclosed quarters
otc = {q: (float(B[q]["otc_revenue_disclosed"]) if B[q]["otc_revenue_disclosed"] else (OTC_EST if q in ("2Q2026", "3Q2026") else 0.0)) for q in Q}

def X_of(q, drivers, t):
    row = [1.0, t]
    for d in drivers:
        src, col = d
        row.append(math.log(float((C if src == "C" else V)[q][col])))
    return row

SPEC = {
    "rates": [("C", "cme_rates_adv_k")],
    "ecs": [("C", "cme_energy_adv_k"), ("V", "ovx_avg")],
    "fx": [("C", "cme_fx_adv_k")],
    "equities": [("V", "vix_avg")],
    "credit": [],
    "data_network_posttrade": [],
}
models = {}
out = []
for seg, drv in SPEC.items():
    qs = [q for q in Q if B[q][seg] not in ("", "None")]
    y = np.array([math.log(float(B[q][seg]) - (otc[q] if seg == "ecs" else 0)) for q in qs])
    X = np.array([X_of(q, drv, Q.index(q)) for q in qs])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    fit = X @ b; ss = ((y - fit) ** 2).sum(); r2 = 1 - ss / ((y - y.mean()) ** 2).sum()
    se = math.sqrt(ss / (len(y) - X.shape[1]))
    models[seg] = (drv, b, se)
    names = ["const", "trend/qtr"] + [c for _, c in drv]
    line = f"{seg}: n={len(y)}, R2={r2:.2f}, resid sd={se:.3f} (log), " + ", ".join(f"{n}={v:+.3f}" for n, v in zip(names, b))
    print(line); out.append(line)

def driver_avg(qs, src, col):
    return sum(float((C if src == "C" else V)[q][col]) for q in qs) / len(qs)

Y26 = ["1Q2026", "2Q2026", "3Q2026"]
Y2325 = [q for q in Q if q[2:] in ("2023", "2024", "2025")]
# I tested whether CME rates volume scales with the stock of Treasury debt (rates_robustness.py).
# In levels the correlation is high, but both series trend up; in year-on-year and quarter-on-
# quarter changes the link mostly disappears and yield volatility does the work. So the debt
# path is printed below for reference only, and the 2027 rates driver uses the same activity
# paths as the other segments.
USE_DEBT_SCALING = False
months = sorted(csv.DictReader(open(os.path.join(D, "marketable_debt_monthly.csv"))), key=lambda r: r["month_end"])
debt_q = {}
for r in months:
    y, m = int(r["month_end"][:4]), int(r["month_end"][5:7])
    if m % 3 == 0: debt_q[f"{m//3}Q{y}"] = float(r["total_marketable_bn"]) / 1000
last, yr_ago = float(months[-1]["total_marketable_bn"]), float(months[-13]["total_marketable_bn"])
debt27 = last * (last / yr_ago) / 1000
turn = lambda qs: sum(float(C[q]["cme_rates_adv_k"]) / debt_q[q] for q in qs) / len(qs)
RATES_ADV = {"bear": turn(["1Q2022", "2Q2022", "3Q2022", "4Q2022"]) * debt27,
             "base": turn(["1Q2025", "2Q2025", "3Q2025", "4Q2025"]) * debt27,
             "bull": turn(Y26) * debt27}
print("for reference only, 2027 CME rates ADV scaled to debt: " + ", ".join(f"{k} {v:,.0f}k" for k, v in RATES_ADV.items()))
def mk(k, f):
    if not USE_DEBT_SCALING:
        return f
    return lambda s, c: RATES_ADV[k] if c == "cme_rates_adv_k" else f(s, c)
scen = {
    "bull": mk("bull", lambda s, c: driver_avg(Y26, s, c)),
    "base": mk("base", lambda s, c: math.sqrt(driver_avg(Y26, s, c) * driver_avg(Y2325, s, c))),
    "bear": mk("bear", lambda s, c: driver_avg(Y2325, s, c)),
}
t_full = [len(Q) + 1 + i for i in range(4)]  # 1Q2027..4Q2027 (4Q2026 is index len(Q))
t_last = len(Q) - 1                           # 3Q2026, the last quarter in the data
# saved so history_distribution.py can run the same model on other driver paths
with open(os.path.join(R, "segment_coefs.json"), "w") as fh:
    json.dump({"models": {k: {"drivers": [list(d) for d in drv], "b": list(map(float, b)), "se": se} for k, (drv, b, se) in models.items()},
               "t_full": t_full, "t_last": t_last, "otc_q": OTC_EST,
               "drivers_2026": {c: driver_avg(Y26, s_, c) for s_, c in [("C", "cme_rates_adv_k"), ("C", "cme_energy_adv_k"), ("C", "cme_fx_adv_k"), ("V", "vix_avg"), ("V", "ovx_avg")]}}, fh, indent=1)
# Share-gain trend: bull keeps the fitted trend, base gets half of it, bear none (BGC holds its
# 3Q2026 position). The ECS trend in particular includes earlier acquisitions, so I don't want
# the downside case to lean on it.
TREND = {"bull": 1.0, "base": 0.5, "bear": 0.0}
res = {}
for k, f in scen.items():
    tot = 0; parts = {}
    for seg, (drv, b, se) in models.items():
        s = 0
        for tf in t_full:
            t = t_last + TREND[k] * (tf - t_last)
            row = [1.0, t] + [math.log(f(src, col)) for src, col in drv]
            s += math.exp(np.dot(row, b) + se ** 2 / 2)
        parts[seg] = s
    parts["ecs"] += 4 * OTC_EST * (f("C", "cme_energy_adv_k") / driver_avg(Y26, "C", "cme_energy_adv_k")) ** 0.5
    res[k] = parts
    print(f"{k} 2027 brokerage+data revenue ${sum(parts.values()):,.0f}m: " + ", ".join(f"{s} {v:,.0f}" for s, v in parts.items()))
# 2026E for comparison: nine months actual + Q4 guidance midpoint
act9 = sum(float(B[q]["total_revenue"]) for q in Y26)
print(f"2026E total revenue ${act9 + 835:,.0f}m (nine months ${act9:,.1f}m + Q4 guidance midpoint $835m)")

# Operating leverage: quarterly pre-tax adjusted earnings vs revenue, 2022-2026 (2021 totals include Insurance)
qs = [q for q in Q if q[2:] >= "2022"]
x = np.array([float(B[q]["total_revenue"]) for q in qs]); yv = np.array([float(B[q]["pretax_ae"]) for q in qs])
A = np.vstack([np.ones_like(x), x]).T
(a0, a1), *_ = np.linalg.lstsq(A, yv, rcond=None)
print(f"pre-tax AE = {a0:.1f} + {a1:.3f} x revenue (quarterly, 2022-2026): incremental margin {a1:.1%}")
with open(os.path.join(R, "segment_forecast_2027.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["case"] + list(res["base"].keys()) + ["total"])
    for k, p in res.items(): w.writerow([k] + [round(v, 1) for v in p.values()] + [round(sum(p.values()), 1)])
with open(os.path.join(R, "operating_leverage.txt"), "w") as fh: fh.write(f"{a0}\n{a1}\n")

# In-sample check for 2026: fitted vs actual brokerage + data revenue, Q1-Q3
fit26 = act26 = 0
for q in Y26:
    for seg, (drv, b, se) in models.items():
        row = X_of(q, drv, Q.index(q))
        fit26 += math.exp(np.dot(row, b)) + (otc[q] if seg == "ecs" else 0)
        act26 += float(B[q][seg])
print(f"2026 Q1-Q3 brokerage + data revenue: fitted ${fit26:,.1f}m vs actual ${act26:,.1f}m ({fit26/act26-1:+.1%})")
# BGC did better in 2026 than its drivers and trend explain. Bull assumes that outperformance
# persists, base keeps half of it, bear none. The CSV the valuation reads includes this.
cal = act26 / fit26
# model_backtest.py: refit without the year being forecast, the model was too low in all 7 out-of-sample
# quarters, by about 11% on average. That out-of-sample drift is the honest correction for a forecast made
# the same way, so base and bull carry it; bear doesn't (a year in which share gains stop).
drift_f = os.path.join(R, "model_drift.txt")
drift = 1 + float(open(drift_f).read()) if os.path.exists(drift_f) else cal
if os.environ.get("BGC_DRIFT"): drift = 1 + float(os.environ["BGC_DRIFT"])   # drift_sensitivity.py sets this
print(f"in-sample 2026 calibration {cal:.3f} (not used); out-of-sample drift used {drift:.3f}")
CAL = {"bull": drift, "base": drift, "bear": 1.0}
with open(os.path.join(R, "segment_forecast_2027.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["case"] + list(res["base"].keys()) + ["calibration", "total"])
    for k, p in res.items():
        w.writerow([k] + [round(v, 1) for v in p.values()] + [round(CAL[k], 4), round(sum(p.values()) * CAL[k], 1)])
        print(f"{k}: model ${sum(p.values()):,.0f}m x {CAL[k]:.3f} = ${sum(p.values())*CAL[k]:,.0f}m")

# Base rate for the bear case: how often did BGC's brokerage revenue fall year on year?
segs = ["rates", "ecs", "fx", "credit", "equities"]
yr = {}
for q in Q:
    yr.setdefault(q[2:], []).append(sum(float(B[q][s]) for s in segs))
full = {y: sum(v) for y, v in yr.items() if len(v) == 4}
ys = sorted(full)
falls = 0
for a, b2 in zip(ys, ys[1:]):
    ch = full[b2] / full[a] - 1; falls += ch < 0
    print(f"brokerage revenue {b2}: ${full[b2]:,.1f}m ({ch:+.1%} vs {a})")
print(f"years with a fall: {falls} of {len(ys)-1}")

# Fitted vs actual brokerage + data revenue by quarter, for the chart
with open(os.path.join(R, "segment_fit_quarterly.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["quarter", "actual_m", "fitted_m"])
    for q in Q:
        if q[2:] < "2022": continue
        a = f = 0
        for seg, (drv, b, se) in models.items():
            if B[q][seg] in ("", "None"): continue
            a += float(B[q][seg]); f += math.exp(np.dot(X_of(q, drv, Q.index(q)), b)) + (otc[q] if seg == "ecs" else 0)
        w.writerow([q, round(a, 1), round(f, 1)])

# How much of 2026's growth was bought? Nine months 2026 vs nine months 2025.
n26 = ["1Q2026", "2Q2026", "3Q2026"]; n25 = ["1Q2025", "2Q2025", "3Q2025"]
tot = lambda qs: sum(float(B[q]["total_revenue"]) for q in qs)
o26 = sum(otc[q] for q in n26); o25 = sum(otc[q] for q in n25)
g_all = tot(n26) - tot(n25); g_otc = o26 - o25
print(f"\nnine months revenue: 2026 ${tot(n26):,.1f}m vs 2025 ${tot(n25):,.1f}m ({tot(n26)/tot(n25)-1:+.1%}); OTC ${o26:.1f}m vs ${o25:.1f}m (2026 Q2-Q3 estimated)")
print(f"excluding OTC: {(tot(n26)-o26)/(tot(n25)-o25)-1:+.1%}; OTC explains ${g_otc:.1f}m of the ${g_all:.1f}m increase ({g_otc/g_all:.0%})")
for s in ["rates", "ecs", "fx", "credit", "equities"]:
    a = sum(float(B[q][s]) for q in n26); b0 = sum(float(B[q][s]) for q in n25)
    extra = f" (ex-OTC {((a-o26)/(b0-o25)-1):+.1%})" if s == "ecs" else ""
    print(f"  {s}: ${a:,.1f}m vs ${b0:,.1f}m ({a/b0-1:+.1%}){extra}")

# Where did the 2026 beat come from? Segment residuals, less the currency effect BGC itself
# reports (reported growth minus constant-currency growth, times last year's revenue).
cc = {}
for r in csv.DictReader(open(os.path.join(D, "constant_currency_2026.csv"))):
    cc[(r["quarter"], r["segment"])] = (float(r["reported_change_pct"]) - float(r["constant_currency_change_pct"])) / 100 * float(r["prior_year_revenue_m"])
print("\n2026 Q1-Q3 beat versus the model, by segment (US$ m): actual - fitted = currency + rest")
tot_res = tot_fx = 0
with open(os.path.join(R, "beat_decomposition_2026.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["segment", "actual_m", "fitted_m", "beat_m", "currency_m", "beat_ex_currency_m"])
    for seg, (drv, b, se) in models.items():
        a = sum(float(B[q][seg]) for q in Y26)
        f = sum(math.exp(np.dot(X_of(q, drv, Q.index(q)), b)) + (otc[q] if seg == "ecs" else 0) for q in Y26)
        fx = sum(cc.get((q, seg), 0) for q in Y26)
        tot_res += a - f; tot_fx += fx
        w.writerow([seg, round(a, 1), round(f, 1), round(a - f, 1), round(fx, 1), round(a - f - fx, 1)])
        print(f"  {seg}: {a:,.1f} - {f:,.1f} = {a-f:+.1f} (currency {fx:+.1f}, rest {a-f-fx:+.1f})")
print(f"  total beat {tot_res:+.1f}m, of which currency {tot_fx:+.1f}m ({tot_fx/tot_res:.0%}); OTC assumed $120m a quarter in Q2-Q3: each $10m a quarter higher would move ${20:.0f}m of 'rest' into OTC")
for q in Y26:
    a = sum(float(B[q][s]) for s in models); f = sum(math.exp(np.dot(X_of(q, models[s][0], Q.index(q)), models[s][1])) + (otc[q] if s == "ecs" else 0) for s in models)
    fx = sum(cc.get((q, s), 0) for s in models)
    print(f"  {q}: beat {a-f:+.1f}m, currency {fx:+.1f}m")

# Energy: does oil volatility matter once traded volume is known?
qs = Q
y = np.array([math.log(float(B[q]["ecs"]) - otc[q]) for q in qs])
lv = np.array([math.log(float(C[q]["cme_energy_adv_k"])) for q in qs]); lo = np.array([math.log(float(V[q]["ovx_avg"])) for q in qs])
tt = np.arange(len(qs), dtype=float)
def r2(cols):
    X = np.column_stack([np.ones(len(qs))] + cols); b, *_ = np.linalg.lstsq(X, y, rcond=None)
    return 1 - ((y - X @ b) ** 2).sum() / ((y - y.mean()) ** 2).sum(), b
print("\nECS ex-OTC (log) explained by: trend only R2 {:.3f}; trend + CME energy ADV {:.3f}; trend + OVX {:.3f}; all three {:.3f}".format(r2([tt])[0], r2([tt, lv])[0], r2([tt, lo])[0], r2([tt, lv, lo])[0]))
print(f"corr(CME energy ADV, OVX) = {np.corrcoef(lv, lo)[0,1]:+.2f}")
e = lambda q: float(B[q]["ecs"]) - otc[q]
print(f"Q1 2026 vs Q4 2025: ECS ex-OTC {e('1Q2026'):.1f} vs {e('4Q2025'):.1f} ({e('1Q2026')/e('4Q2025')-1:+.0%}); CME energy ADV {C['1Q2026']['cme_energy_adv_k']} vs {C['4Q2025']['cme_energy_adv_k']} ({float(C['1Q2026']['cme_energy_adv_k'])/float(C['4Q2025']['cme_energy_adv_k'])-1:+.0%}); OVX {V['1Q2026']['ovx_avg']} vs {V['4Q2025']['ovx_avg']}")
print(f"Q3 2026: ECS ex-OTC {e('3Q2026'):.1f} (OTC assumed 120); CME energy ADV {C['3Q2026']['cme_energy_adv_k']}; OVX {V['3Q2026']['ovx_avg']}")
