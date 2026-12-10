# A Q4 2026 revenue estimate, published before BGC reports, from the segment model plus CME's
# October and November volumes and FRED's VIX/OVX through early December. December is assumed
# to look like October-November on average. Run segment_model.py first.
import os, csv, math, runpy, io, contextlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
with contextlib.redirect_stdout(io.StringIO()):
    M = runpy.run_path(os.path.join(HERE, "segment_model.py"))
models, Q, OTC_EST = M["models"], M["Q"], M["OTC_EST"]
mon = list(csv.DictReader(open(os.path.join(D, "cme_monthly_2026q4.csv"))))
days = {"2026-10": 22, "2026-11": 20}   # US trading days (Thanksgiving in November)
wavg = lambda col: sum(float(m[col]) * days[m["month"]] for m in mon) / sum(days.values())
V = {r["quarter"]: r for r in csv.DictReader(open(os.path.join(D, "vol_quarterly.csv")))}
drv = {"cme_rates_adv_k": wavg("cme_rates_adv_k"), "cme_energy_adv_k": wavg("cme_energy_adv_k"),
       "cme_fx_adv_k": wavg("cme_fx_adv_k"), "vix_avg": float(V["4Q2026"]["vix_avg"]), "ovx_avg": float(V["4Q2026"]["ovx_avg"])}
print("Q4 2026 drivers so far: " + ", ".join(f"{k} {v:,.1f}" for k, v in drv.items()))
t = len(Q)  # 4Q2026
tot = 0; var = 0
for seg, (dv, b, se) in models.items():
    row = [1.0, t] + [math.log(drv[c]) for _, c in dv]
    v = math.exp(np.dot(row, b) + se ** 2 / 2); tot += v; var += (v * se) ** 2
    print(f"  {seg}: ${v:,.1f}m")
other = 28.8
raw = tot + OTC_EST + other
beat_q3 = 21.2 - (-0.9)   # Q3 2026 beat ex currency, from segment_model.py
adj = raw * (1 + beat_q3 / 787.8)
print(f"model Q4 2026 revenue: brokerage+data ${tot:,.1f}m + OTC ${OTC_EST:.0f}m (assumed) + other ${other}m = ${raw:,.0f}m")
# The segments' errors move together, so the band comes from the total-revenue error that
# model_backtest.py measures directly (run it first), not from adding segment errors as if independent.
sd_tot = float(open(os.path.join(HERE, "..", "results", "model_error.txt")).read())
print(f"band from the measured total error ({sd_tot:.1%} of brokerage + data revenue): +/- ${sd_tot * tot:,.0f}m (the segment-by-segment band, wrongly assuming independence, would be +/- ${math.sqrt(var):,.0f}m)")
print(f"with Q3's ex-currency beat carried forward (+{beat_q3/787.8:.1%}): ${adj:,.0f}m")
print("BGC guidance: $805m-$865m (midpoint $835m)")
a0, a1 = [float(x) for x in open(os.path.join(HERE, "..", "results", "operating_leverage.txt")).read().split()]
for lab, r in [("model", raw), ("model + Q3 beat", adj)]:
    print(f"  pre-tax AE at {lab} revenue: ${a0 + a1*r:,.0f}m (guidance $178m-$196m)")
