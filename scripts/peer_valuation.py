# The main valuation. BGC's broker business at what the listed interdealer brokers trade at on 2027
# consensus earnings, put on the same basis as BGC's comparable earnings (after all pay, cash and stock,
# with amortization of acquired intangibles added back after tax). FMX valued separately, as in
# forecast_and_scenarios.py. US-listed trading firms are shown as a bracket for the growth premium, not
# used in the target. CAPM is a cross-check.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
I = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "forecast_inputs.csv")))}
V = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "inputs.csv")))}
S = {r["case"]: r for r in csv.DictReader(open(os.path.join(R, "scenarios_2027.csv")))}
P = list(csv.DictReader(open(os.path.join(D, "peers_forward.csv"))))
Q = list(csv.DictReader(open(os.path.join(D, "bgc_quarterly.csv"))))[-4:]
price, sh, st = V["bgc_price"], I["shares_m"], I["statutory_tax"]
capm = V["ust10y"] / 100 + V["beta"] * V["erp"] / 100

print("2027 consensus P/E (price / consensus EPS, same currency)")
ids = []
for r in P:
    pe26, pe27 = float(r["price"]) / float(r["eps_2026e"]), float(r["price"]) / float(r["eps_2027e"])
    adj = float(r["basis_factor"]) if r["basis_factor"] else None
    extra = f"; on BGC's comparable basis {pe27 / adj:.1f}x" if adj else ""
    print(f"  {r['company']:32s} {r['group']:11s} 2026E {pe26:5.1f}x  2027E {pe27:5.1f}x{extra}")
    if r["group"] == "interdealer": ids.append(pe27 / adj)
lo, hi = sorted(ids); mid = sum(ids) / len(ids)
print(f"interdealer range {lo:.1f}x-{hi:.1f}x, midpoint {mid:.1f}x. Both trade with discounts of their own (TP ICAP's UK listing; Tradition is thinly traded and controlled by its parent)")

amort_ps = sum(float(q["amort_intangibles_m"]) for q in Q) * (1 - st) / sh
fmx = {k: float(S[k]["fmx_value"]) for k in S}
comp = {k: float(S[k]["owner_eps_ex_fmx"]) + amort_ps for k in S}
print(f"\nBGC 2027 comparable EPS (owner earnings ex FMX + ${amort_ps:.3f} after-tax amortization):")
vals = {}
for k in ("bear", "base", "bull"):
    vals[k] = {m: comp[k] * m + fmx[k] for m in (lo, mid, hi)}
    print(f"  {k}: revenue ${float(S[k]['revenue_2027_m']):,.0f}m, adjusted EPS ${float(S[k]['adj_eps_2027']):.2f}, comparable EPS ${comp[k]:.3f}; "
          f"at {lo:.1f}x ${vals[k][lo]:.2f}, {mid:.1f}x ${vals[k][mid]:.2f}, {hi:.1f}x ${vals[k][hi]:.2f} (FMX ${fmx[k]:.2f})")
W = {r["case"]: float(r["weight"]) for r in csv.DictReader(open(os.path.join(R, "scenario_weights.csv")))}
w = {k: W[k] for k in ("bear", "base", "bull")}
def tgt(m): return sum(w[k] * (comp[k] * m + fmx[k]) for k in w) * (1 + capm) - V["dividend_annual"]
target = tgt(mid)
print(f"weighted {w['bear']:.0%}/{w['base']:.0%}/{w['bull']:.0%} at {mid:.1f}x: value ${sum(w[k] * vals[k][mid] for k in w):.2f}; 12-month target ${target:.2f}; ")
print(f"  at the top of the peer range ({hi:.1f}x): target ${tgt(hi):.2f}")
ratio = float(open(os.path.join(R, "bear_multiple_ratio.txt")).read())
print(f"bear case at other multiples (scenario_history.py): BGC's own soft-year ratio {ratio:.2f} -> {mid * ratio:.1f}x ${comp['bear'] * mid * ratio + fmx['bear']:.2f}; "
      f"midpoint {mid:.1f}x ${vals['bear'][mid]:.2f} (used); a trough premium at the top of the range {hi:.1f}x ${vals['bear'][hi]:.2f}")
print(f"downside to bear / upside to bull from ${price:.2f}: {vals['bear'][mid] / price - 1:+.0%} / {vals['bull'][mid] / price - 1:+.0%}; "
      f"probability-weighted value {sum(w[k] * vals[k][mid] for k in w) / price - 1:+.0%}")
ev = sum(w[k] * vals[k][mid] for k in w) / price - 1
print(f"rating rule: BUY if the probability-weighted value is more than 10% above the price, SELL if more than 10% below")
print(f"price ${price:.2f}, weighted value {ev:+.1%} -> " + ("BUY" if ev > 0.1 else "SELL" if ev < -0.1 else "HOLD") + f" ({price / target - 1:+.0%} vs 12-month target)")
ev_hi = sum(w[k] * vals[k][hi] for k in w) / price - 1
print(f"  at the top of the peer range ({hi:.1f}x) for every case: weighted value {ev_hi:+.1%} -> " + ("BUY" if ev_hi > 0.1 else "SELL" if ev_hi < -0.1 else "HOLD"))
with open(os.path.join(R, "peer_target.txt"), "w") as fh: fh.write(f"{target}\n")

print("\nThe multiple matters most: base-case value at each multiple of 2027 comparable EPS")
grid = []
for m in range(9, 18):
    v = comp["base"] * m + fmx["base"]; grid.append([f"{m}x", round(v, 2)]); print(f"  {m}x: ${v:.2f}")
with open(os.path.join(R, "multiple_sensitivity.csv"), "w", newline="") as fh:
    csv.writer(fh).writerows([["multiple", "base_value"]] + grid)
print(f"  each 1x is worth ${comp['base']:.2f} a share")

print("\nWhat $11.77 implies")
for k in ("bear", "base", "bull"):
    m_imp = (price - fmx[k]) / comp[k]
    print(f"  {k}: {m_imp:.1f}x 2027 comparable EPS; at a {capm:.2%} cost of equity that's perpetual growth of {capm - 1 / m_imp:.1%}")
print(f"  interdealer peers at {mid:.1f}x: about {capm - 1 / mid:.1%} on the same formula")
print(f"Headline multiples: 2026E adjusted EPS $1.435 (Street) -> {price / 1.435:.1f}x; trailing comparable $0.598 -> {price / 0.598:.1f}x; 2027 base comparable ${comp['base']:.3f} -> {price / comp['base']:.1f}x")
