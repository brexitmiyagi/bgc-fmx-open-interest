# Three checks on how much weight the segment model and the Q4 estimate deserve.
# 1. Out of sample: fit the segment regressions on 1Q2021-4Q2024 only, then predict each 2025
#    quarter from that quarter's actual CME volumes and VIX/OVX. The model never saw 2025.
# 2. The error on total revenue, measured directly, so the segments' errors aren't assumed
#    to be independent (they aren't: a busy quarter is busy everywhere).
# 3. BGC's own quarterly revenue guidance against what it then reported, 1Q2023-3Q2026.
import os, csv, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
rd = lambda n: {r["quarter"]: r for r in csv.DictReader(open(os.path.join(D, n)))}
B, C, V = rd("bgc_segments_q.csv"), rd("cme_adv.csv"), rd("vol_quarterly.csv")
Q = sorted([q for q in B if q in C and q in V], key=lambda s: (s[2:], s[0]))
OTC_EST = 120.0
otc = {q: (float(B[q]["otc_revenue_disclosed"]) if B[q]["otc_revenue_disclosed"] else (OTC_EST if q in ("2Q2026", "3Q2026") else 0.0)) for q in Q}
SPEC = {"rates": [("C", "cme_rates_adv_k")], "ecs": [("C", "cme_energy_adv_k"), ("V", "ovx_avg")],
        "fx": [("C", "cme_fx_adv_k")], "equities": [("V", "vix_avg")], "credit": [], "data_network_posttrade": []}
row = lambda q, drv: [1.0, Q.index(q)] + [math.log(float((C if s == "C" else V)[q][c])) for s, c in drv]
def fit(train):
    m = {}
    for seg, drv in SPEC.items():
        qs = [q for q in train if B[q][seg] not in ("", "None")]
        y = np.array([math.log(float(B[q][seg]) - (otc[q] if seg == "ecs" else 0)) for q in qs])
        X = np.array([row(q, drv) for q in qs]); b, *_ = np.linalg.lstsq(X, y, rcond=None)
        m[seg] = (drv, b, qs)
    return m
def predict(m, q):
    tot = act = 0
    for seg, (drv, b, qs) in m.items():
        if B[q][seg] in ("", "None"): continue
        tot += math.exp(np.dot(row(q, drv), b)) + (otc[q] if seg == "ecs" else 0)
        act += float(B[q][seg])
    return tot, act

print("1. Out of sample: fitted on 1Q2021-4Q2024, predicting 2025")
m24 = fit([q for q in Q if q[2:] <= "2024"])
errs = []
for q in ["1Q2025", "2Q2025", "3Q2025", "4Q2025"]:
    p, a = predict(m24, q); errs.append(a / p - 1)
    print(f"  {q}: predicted ${p:,.1f}m, actual ${a:,.1f}m, actual vs model {a / p - 1:+.1%}")
pa = [predict(m24, q) for q in ["1Q2025", "2Q2025", "3Q2025", "4Q2025"]]
print(f"  full year 2025 brokerage + data: predicted ${sum(p for p, _ in pa):,.0f}m, actual ${sum(a for _, a in pa):,.0f}m ({sum(a for _, a in pa) / sum(p for p, _ in pa) - 1:+.1%}); mean absolute quarterly miss {np.mean(np.abs(errs)):.1%}")

print("   and fitted on 1Q2021-4Q2025, predicting 1Q-3Q 2026")
m25 = fit([q for q in Q if q[2:] <= "2025"])
p26 = [predict(m25, q) for q in ["1Q2026", "2Q2026", "3Q2026"]]
for q, (p, a) in zip(["1Q2026", "2Q2026", "3Q2026"], p26):
    print(f"  {q}: predicted ${p:,.1f}m, actual ${a:,.1f}m, actual vs model {a / p - 1:+.1%}")
print(f"  nine months 2026: predicted ${sum(p for p, _ in p26):,.0f}m, actual ${sum(a for _, a in p26):,.0f}m ({sum(a for _, a in p26) / sum(p for p, _ in p26) - 1:+.1%})")
errs += [a / p - 1 for p, a in p26]
print(f"  both out-of-sample years: the model was too low in all {len(errs)} quarters; mean miss {np.mean(errs):+.1%}")
# Part of the 2026 miss was currency: BGC books a lot of revenue in sterling and euros, and the dollar was
# weaker. BGC gives constant-currency growth by segment for 2026 (not for 2025), so the currency effect in
# a quarter is prior-year revenue x (reported growth - constant-currency growth). That won't repeat.
CC = list(csv.DictReader(open(os.path.join(D, "constant_currency_2026.csv"))))
fx = {q: sum(float(r["prior_year_revenue_m"]) * (float(r["reported_change_pct"]) - float(r["constant_currency_change_pct"])) / 100
             for r in CC if r["quarter"] == q) for q in ("1Q2026", "2Q2026", "3Q2026")}
ex = errs[:4] + [(a - fx[q]) / p - 1 for q, (p, a) in zip(["1Q2026", "2Q2026", "3Q2026"], p26)]
for q, (p, a) in zip(["1Q2026", "2Q2026", "3Q2026"], p26):
    print(f"  {q} ex currency: currency ${fx[q]:+.1f}m, actual less currency vs model {(a - fx[q]) / p - 1:+.1%}")
print(f"  ex currency (2025 left as reported, no constant-currency data): mean miss all 7 quarters {np.mean(ex):+.1%}; "
      f"last four {np.mean(ex[-4:]):+.1%}; last two {np.mean(ex[-2:]):+.1%}")
# The drift is fading (14-15% in the first quarter of each test, 8% in the latest) and BGC grew slower than
# TP ICAP in equities and credit in H1 2026. So the forecast carries the last two quarters ex currency,
# not the seven-quarter average. segment_model.py uses this for base and bull.
drift_used = float(np.mean(ex[-2:]))
print(f"  drift used for 2027: {drift_used:+.1%} (last two quarters ex currency) instead of {np.mean(errs):+.1%} (all seven, with currency)")
with open(os.path.join(HERE, "..", "results", "model_drift.txt"), "w") as fh: fh.write(f"{drift_used}\n")

print("2. Error on total brokerage + data revenue, all quarters, full-sample fit")
mall = fit(Q)
e = np.array([predict(mall, q)[1] / predict(mall, q)[0] - 1 for q in Q])
print(f"  in-sample: standard deviation of the quarterly total miss {e.std(ddof=1):.1%} (n={len(e)})")
sd_total = max(e.std(ddof=1), float(np.mean(np.abs(errs))))
print(f"  used for the Q4 band: {sd_total:.1%} of revenue (the larger of in-sample sd and the out-of-sample mean absolute miss)")
with open(os.path.join(HERE, "..", "results", "model_error.txt"), "w") as fh: fh.write(f"{sd_total}\n")

print("3. BGC's revenue guidance vs reported revenue")
G = list(csv.DictReader(open(os.path.join(D, "bgc_guidance.csv"))))
pos, above, below, aeabove = [], 0, 0, 0; n = 0
for g in G:
    q = g["quarter"]
    if q not in B: continue
    lo, hi, a = float(g["rev_low_m"]), float(g["rev_high_m"]), float(B[q]["total_revenue"])
    mid = (lo + hi) / 2; n += 1; pos.append(a / mid - 1)
    above += a > hi; n_mid = locals().get("n_mid", 0) + (a > mid); below += a < lo; aeabove += float(B[q]["pretax_ae"]) > float(g["pretax_ae_high_m"])
    print(f"  {q}: guided ${lo:.0f}-{hi:.0f}m, reported ${a:,.1f}m ({a / mid - 1:+.1%} vs midpoint)")
print(f"  above the midpoint in {n_mid} of {n}")
print(f"  {n} quarters: above the top of the range {above}, below the bottom {below}; average {np.mean(pos):+.1%} vs midpoint (median {np.median(pos):+.1%}); pre-tax AE above the top {aeabove}")
g4 = [g for g in G if g["quarter"] == "4Q2026"][0]
mid4 = (float(g4["rev_low_m"]) + float(g4["rev_high_m"])) / 2
print(f"  Q4 2026 guidance midpoint ${mid4:.0f}m; at the average past gap: ${mid4 * (1 + np.mean(pos)):,.0f}m")

print("4. BGC against the Street (Seeking Alpha consensus, usually 2 analysts)")
K = [r for r in csv.DictReader(open(os.path.join(D, "bgc_consensus_q.csv")))]
done = [r for r in K if r["rev_actual_m"]]
rb = [float(r["rev_actual_m"]) / float(r["rev_consensus_m"]) - 1 for r in done]
eb = [float(r["eps_actual"]) - float(r["eps_consensus"]) for r in done]
print(f"  {len(done)} quarters: revenue beat {sum(x > 0 for x in rb)}, average {np.mean(rb):+.1%}; EPS met or beat {sum(x >= -1e-9 for x in eb)}, beat by 1.5 cents or more {sum(x >= 0.015 - 1e-9 for x in eb)}")
q4 = [r for r in K if r["quarter"] == "4Q2026"][0]
print(f"  Q4 2026 Street: revenue ${float(q4['rev_consensus_m']):,.1f}m, EPS ${float(q4['eps_consensus']):.3f}; at the average past revenue beat ${float(q4['rev_consensus_m']) * (1 + np.mean(rb)):,.0f}m")
