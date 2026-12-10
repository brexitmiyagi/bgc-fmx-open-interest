# How often does BGC's lead carry into the next year? This sets the share-gain weights in
# history_distribution.py instead of my judgement.
# Two comparisons:
#  1. BGC against TP ICAP, product by product, 2022 to H1 2026 (TP ICAP publishes comparable lines).
#  2. BGC against CME futures volume in the same product, 2012 to 2025, a longer if rougher yardstick.
# A "lead" is BGC's growth minus the comparator's. Years distorted by deals are left out: 2013-2015 (eSpeed
# sold mid-2013, GFI bought 2015), equities in 2017 and 2020 (basis changes), energy before 2016.
import os, csv, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
B = {int(r["year"]): r for r in csv.DictReader(open(os.path.join(D, "bgc_product_revenue_annual.csv")))}
T = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "tp_icap_growth_history.csv")))}
A = {int(r["year"]): r for r in csv.DictReader(open(os.path.join(D, "activity_history_annual.csv")))}
TR = list(csv.DictReader(open(os.path.join(R, "relative_growth_tracker.csv"))))
LINES = ["rates", "fx", "credit", "equities", "energy"]
g = lambda y, l: float(B[y][l]) / float(B[y - 1][l]) - 1 if B.get(y) and B.get(y - 1) and B[y][l] and B[y - 1][l] else None

# Were the energy leads bought? BGC doesn't disclose acquired revenue for Trident, Open Energy Group (2023) or
# Sage (Q4 2024). I assume each deal brought revenue equal to its consideration (OTC Global was bought for about
# 0.7x its revenue, so this is cautious) and phase it in by closing date: 75% of the 2023 deals in 2023, the rest
# in 2024; 25% of Sage in 2024, the rest in 2025. AMCOM (closed 31 Dec 2025) sits inside H1 2026 with no size given.
ACQ = {r["deal"]: r for r in csv.DictReader(open(os.path.join(D, "energy_acquisitions.csv")))}
a23 = float(ACQ["2023 deals (Trident; Open Energy Group; ContiCap)"]["consideration_m"]); sage = float(ACQ["Sage Energy Partners"]["consideration_m"])
RPD = float(os.environ.get("BGC_ACQ_REV_PER_DOLLAR", "1.0"))   # acquired revenue per $ of consideration; robustness_energy.py varies it
bought = {2023: 0.75 * a23 * RPD, 2024: (0.25 * a23 + 0.25 * sage) * RPD, 2025: 0.75 * sage * RPD}
ADJUST = os.environ.get("BGC_ENERGY_RAW") is None
def g_energy(y):
    raw = g(y, "energy")
    if raw is None or not ADJUST or y not in bought: return raw
    return raw - bought[y] / float(B[y - 1]["energy"])
for y in (2023, 2024, 2025):
    print(f"energy {y}: reported growth {g(y, 'energy'):+.1%}, less about ${bought[y]:.0f}m bought -> organic about {g_energy(y):+.1%}")
DROP = os.environ.get("BGC_DROP_LINE")

def persistence(pairs, label):
    up = [b > 0 for a, b in pairs if a > 0]; dn = [b > 0 for a, b in pairs if a <= 0]
    big = [b >= a for a, b in pairs if a > 0]
    print(f"{label}: {len(pairs)} year-pairs. After a lead, led again {sum(up)}/{len(up)} ({np.mean(up):.0%}); "
          f"lead as big or bigger {sum(big)}/{len(big)} ({np.mean(big):.0%}). After lagging, led next year {sum(dn)}/{len(dn)}"
          + (f" ({np.mean(dn):.0%})" if dn else ""))
    return up, big, dn

# 1. against TP ICAP
h1 = {r["line"]: float(r["bgc_growth_pct"]) for r in TR if r["period"] == "H1 2026"}
key = {"Rates": "rates", "FX & Money Markets": "fx", "Credit": "credit", "Equities": "equities", "Energy & Commodities": "energy"}
bgc_h1 = {key[k]: v / 100 for k, v in h1.items() if k in key}
lead_tp = {}
for p in ["2022", "2023", "2024", "2025", "H1 2026"]:
    for l in LINES:
        bg = bgc_h1[l] if p == "H1 2026" else (g_energy(int(p)) if l == "energy" else g(int(p), l))
        lead_tp[(p, l)] = bg - float(T[p][l]) / 100
print("BGC growth minus TP ICAP growth (points):")
for l in LINES:
    print(f"  {l:9s} " + "  ".join(f"{p}: {100 * lead_tp[(p, l)]:+5.1f}" for p in ["2022", "2023", "2024", "2025", "H1 2026"]))
P = ["2022", "2023", "2024", "2025", "H1 2026"]
pairs_tp = [(lead_tp[(a, l)], lead_tp[(b, l)]) for l in LINES if l != DROP for a, b in zip(P, P[1:])]
up1, big1, dn1 = persistence(pairs_tp, "vs TP ICAP, by product")

# 2. against CME volume
cme = {"rates": "cme_rates_adv_k", "fx": "cme_fx_adv_k", "energy": "cme_energy_adv_k", "equities": "cme_equity_adv_k"}
skip = lambda y, l: y in (2013, 2014, 2015) or (l == "equities" and y in (2017, 2020)) or (l == "energy" and y < 2016)
lead_cme = {}
for l, c in cme.items():
    for y in range(2012, 2026):
        if skip(y, l) or g(y, l) is None: continue
        lead_cme[(y, l)] = (g_energy(y) if l == "energy" else g(y, l)) - (float(A[y][c]) / float(A[y - 1][c]) - 1)
pairs_cme = [(lead_cme[(y, l)], lead_cme[(y + 1, l)]) for (y, l) in lead_cme if (y + 1, l) in lead_cme and l != DROP]
up2, big2, dn2 = persistence(pairs_cme, "vs CME volume, by product, 2012-2025")

# 3. all of BGC's brokerage lines together vs CME activity (revenue-weighted), and the link with volatility
agg = {}
for y in range(2012, 2026):
    ls = [l for l in cme if (y, l) in lead_cme]
    if len(ls) < 3: continue
    w = [float(B[y - 1][l]) for l in ls]
    agg[y] = sum(wi * lead_cme[(y, l)] for wi, l in zip(w, ls)) / sum(w)
ys = sorted(agg)
print("BGC brokerage (CME-matched lines) growth minus CME volume growth, revenue-weighted: " + ", ".join(f"{y} {100 * agg[y]:+.0f}" for y in ys))
pairs_agg = [(agg[a], agg[b]) for a, b in zip(ys, ys[1:]) if b == a + 1]
up3, big3, dn3 = persistence(pairs_agg, "all lines together, consecutive years")
vix = [float(A[y]["vix_avg"]) / float(A[y - 1]["vix_avg"]) - 1 for y in ys]
rho = float(np.corrcoef([agg[y] for y in ys], vix)[0, 1])
print(f"correlation of BGC's lead over CME with the change in the VIX, {len(ys)} years: {rho:+.2f}")

# 4. does the segment model's miss persist? quarterly residuals, in sample
F = list(csv.DictReader(open(os.path.join(R, "segment_fit_quarterly.csv"))))
e = np.array([math.log(float(r["actual_m"]) / float(r["fitted_m"])) for r in F])
ac1 = float(np.corrcoef(e[:-1], e[1:])[0, 1]); ac4 = float(np.corrcoef(e[:-4], e[4:])[0, 1])
print(f"segment model in-sample quarterly misses: autocorrelation lag 1 {ac1:+.2f}, lag 4 {ac4:+.2f} (n={len(e)}); out of sample: too low in 2025 and again in 2026")

# weights for history_distribution.py: pool the two product-level tests (each year-pair is one observation)
up = up1 + up2; big = big1 + big2
p_persist = float(np.mean(up)); p_full = float(np.mean([b for b, u in zip(big, up) if u])) if any(up) else 0.0
W = {"stop": 1 - p_persist, "continue": p_persist * p_full, "half": p_persist * (1 - p_full)}
print(f"\npooled: after a lead BGC led again in {sum(up)}/{len(up)} year-pairs ({p_persist:.0%}); of those, the lead was as big or bigger in {p_full:.0%}")
print(f"share-gain weights from the data: stop {W['stop']:.0%}, half {W['half']:.0%}, continue {W['continue']:.0%} (was 25/50/25 by judgement)")
if DROP or not ADJUST or os.environ.get("BGC_NO_WRITE"):
    raise SystemExit   # sensitivity runs don't overwrite the weights
with open(os.path.join(R, "share_gain_weights.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["path", "weight"]); [w.writerow([k, round(v, 4)]) for k, v in W.items()]
with open(os.path.join(R, "vol_share_link.txt"), "w") as fh: fh.write(f"{rho}\n")

# leave one product line out at a time, and the unadjusted energy figures, to see how much any one desk matters
import subprocess, sys
print("\nrobustness (pooled weights stop / smaller / full):")
for env, lab in [({"BGC_ENERGY_RAW": "1"}, "energy as reported (acquisitions included)")] + [({"BGC_DROP_LINE": l}, f"without {l}") for l in LINES]:
    out_ = subprocess.run([sys.executable, __file__], env={**os.environ, **env}, capture_output=True, text=True).stdout
    line = [x for x in out_.splitlines() if x.startswith("share-gain weights from the data")]
    print(f"  {lab:45s} {line[0].split(': ')[1] if line else 'n/a'}")
