# A distribution of 2027 values from history, instead of three hand-built cases.
# For each year 2009-2025 I take the year-on-year change in every driver the segment model uses
# (CME rates, energy and FX volume, the VIX, the OVX) and apply it to the 2026 level. That gives 17
# activity paths for 2027, good years and bad, at the frequency they actually happened.
# Each path is crossed with three share-gain paths:
#   stop     - BGC holds its 3Q2026 position (no trend), no out-of-sample drift
#   half     - half the fitted trend, plus the drift
#   continue - the full trend, plus the drift
# Share-gain weights 25/50/25 are my judgement (the model was too low in 7 of 7 out-of-sample quarters,
# but BGC lagged TP ICAP in equities and credit in H1 2026). The script also shows other weights.
# Each outcome goes through the same earnings bridge and the same 11.3x peer multiple as peer_valuation.py.
import os, csv, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
M = json.load(open(os.path.join(R, "segment_coefs.json")))
I = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "forecast_inputs.csv")))}
V = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "inputs.csv")))}
S = {r["case"]: r for r in csv.DictReader(open(os.path.join(R, "scenarios_2027.csv")))}
P = list(csv.DictReader(open(os.path.join(D, "peers_forward.csv"))))
H = list(csv.DictReader(open(os.path.join(D, "activity_history_annual.csv"))))
a0, a1 = [float(x) for x in open(os.path.join(R, "operating_leverage.txt")).read().split()]
drift = float(open(os.path.join(R, "model_drift.txt")).read())
if os.environ.get("BGC_DRIFT"): drift = float(os.environ["BGC_DRIFT"])
t_ae, t_st, sh, price = I["ae_tax_rate"], I["statutory_tax"], I["shares_m"], V["bgc_price"]
capm = V["ust10y"] / 100 + V["beta"] * V["erp"] / 100
mults = [float(r["price"]) / float(r["eps_2027e"]) / float(r["basis_factor"]) for r in P if r["group"] == "interdealer"]
mid = sum(mults) / len(mults)
amort = 0.065   # after-tax acquired amortization per share, peer_valuation.py
D26 = M["drivers_2026"]

def revenue(drv, tau, cal):
    tot = 0
    for seg, m in M["models"].items():
        for tf in M["t_full"]:
            t = M["t_last"] + tau * (tf - M["t_last"])
            row = [1.0, t] + [math.log(drv[c]) for _, c in m["drivers"]]
            tot += math.exp(float(np.dot(row, m["b"])) + m["se"] ** 2 / 2)
    tot += 4 * M["otc_q"] * (drv["cme_energy_adv_k"] / D26["cme_energy_adv_k"]) ** 0.5
    return tot * cal + 4 * I["other_revenue_q_avg_m"]

FMX = {  # same three FMX treatments as forecast_and_scenarios.py, tied to the share-gain path
    "stop": dict(g=0.10, fees=0.0, case="bear"), "half": dict(g=0.25, fees=0.0, case="base"), "continue": dict(g=0.40, fees=10.0, case="bull")}
PATH = {"stop": (0.0, 1.0), "half": (0.5, 1 + drift), "continue": (1.0, 1 + drift)}
A1_FIT = a1
R26 = I["rev_9m_2026_m"] + (I["q4_2026_rev_guide_low_m"] + I["q4_2026_rev_guide_high_m"]) / 2
DIL_F = os.path.join(R, "dilution_factor.txt")
DIL = float(open(DIL_F).read()) if os.path.exists(DIL_F) and not os.environ.get("BGC_NO_DILUTION") else 1.0   # dilution_adjustment.py
print(f"value per share adjusted for already-expensed awards outside the share count: x {DIL:.3f}")
def value(rev, path, m=None):
    f = FMX[path]; rev = rev + f["fees"]
    pt = 4 * a0 + A1_FIT * R26 + a1 * (rev - f["fees"] - R26) + 0.6 * f["fees"]   # margin pivots on 2026E revenue
    fmx_rev26 = I["fmx_rev_q3_2026_m"] * 4
    fmx_pt = I["fmx_ae_loss_m"] + 0.6 * (fmx_rev26 * (1 + f["g"]) + f["fees"] - fmx_rev26)
    post = (pt - 0.2575 * fmx_pt) * (1 - t_ae)
    oe = post - I["stock_pay_2027_m"] - I["loan_forgiveness_avg_m"] - (I["charity_m"] + I["restructuring_avg_m"]) * (1 - t_st)
    comp = (oe - 0.7425 * fmx_pt * (1 - t_ae)) / sh + amort
    return post / sh, comp, (comp * (m or mid) + float(S[f["case"]]["fmx_value"])) * DIL

# check: no activity change and the continue path should reproduce the bull case
r0 = revenue(D26, 1.0, 1 + drift)
print(f"check: 2026 activity held, full trend and drift -> revenue ${r0:,.0f}m vs bull case ${float(S['bull']['revenue_2027_m']):,.0f}m")

cols = ["cme_rates_adv_k", "cme_energy_adv_k", "cme_fx_adv_k", "vix_avg", "ovx_avg"]
out = []
for prev, cur in zip(H, H[1:]):
    drv = {c: D26[c] * float(cur[c]) / float(prev[c]) for c in cols}
    for path, (tau, cal) in PATH.items():
        rev = revenue(drv, tau, cal); eps, comp, v = value(rev, path)
        out.append(dict(year=int(cur["year"]), path=path, rates_chg=float(cur["cme_rates_adv_k"]) / float(prev["cme_rates_adv_k"]) - 1,
                        revenue=rev, adj_eps=eps, comp_eps=comp, value=v))
with open(os.path.join(R, "history_distribution.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["activity_year", "share_path", "cme_rates_change", "revenue_2027_m", "adj_eps_2027", "comparable_eps_2027", "value"])
    for o in out: w.writerow([o["year"], o["path"], round(o["rates_chg"], 4), round(o["revenue"], 1), round(o["adj_eps"], 3), round(o["comp_eps"], 3), round(o["value"], 2)])

def summary(wp, years=None, label=""):
    rows = [(o, wp[o["path"]]) for o in out if years is None or o["year"] in years]
    n = len({o["year"] for o, _ in rows})
    vs = np.array([o["value"] for o, _ in rows]); ws = np.array([w / n for _, w in rows])
    ev = float((vs * ws).sum()); order = np.argsort(vs); cw = np.cumsum(ws[order])
    pct = lambda q: float(vs[order][np.searchsorted(cw, q)])
    above = float(ws[vs > price].sum())
    print(f"{label}: expected value ${ev:.2f} ({ev / price - 1:+.1%}); median ${pct(0.5):.2f}; 10th pct ${pct(0.1):.2f}, 90th ${pct(0.9):.2f}; "
          f"P(value above ${price:.2f}) {above:.0%}")
    return ev, pct(0.1), pct(0.5), pct(0.9), above

print(f"\n17 activity years x 3 share-gain paths, drift {drift:.1%}, broker at {mid:.1f}x")
for o in sorted(out, key=lambda o: (o["year"], o["path"])):
    if o["path"] == "half":
        st = next(x for x in out if x["year"] == o["year"] and x["path"] == "stop")["value"]
        co = next(x for x in out if x["year"] == o["year"] and x["path"] == "continue")["value"]
        print(f"  {o['year']} activity (CME rates {o['rates_chg']:+.0%}): revenue ${o['revenue']:,.0f}m; value stop ${st:.2f} / half ${o['value']:.2f} / continue ${co:.2f}")
SW = {r["path"]: float(r["weight"]) for r in csv.DictReader(open(os.path.join(R, "share_gain_weights.csv")))}
W0 = {k: SW[k] for k in ("stop", "half", "continue")}   # share_gain_persistence.py
ev, p10, p50, p90, above = summary(W0, label=f"share-gain weights from the data {W0['stop']:.0%}/{W0['half']:.0%}/{W0['continue']:.0%} (used)")
summary({"stop": 0.25, "half": 0.5, "continue": 0.25}, label="my old judgement 25/50/25")
summary({"stop": 1 / 3, "half": 1 / 3, "continue": 1 / 3}, label="equal share-gain weights")
summary({"stop": 0.5, "half": 0.5, "continue": 0.0}, label="pessimistic 50/50/0")
summary({"stop": 0.0, "half": 0.5, "continue": 0.5}, label="optimistic 0/50/50")
after = [int(c["year"]) for pp, p, c in zip(H, H[1:], H[2:]) if float(p["cme_rates_adv_k"]) / float(pp["cme_rates_adv_k"]) - 1 >= 0.10]
summary(W0, years=set(after), label=f"only years after a 10%+ rates rise ({len(after)}, like 2026)")

# The honest version: (a) the multiple moves with the outcome, TP ICAP's if gains stop, the midpoint if they
# slow, Tradition's if they continue; (b) the segment model's own error, by drawing a 4-quarter block of its
# in-sample misses (results/segment_fit_quarterly.csv) and applying the block's average to 2027 revenue.
MULT = {"stop": min(mults), "half": mid, "continue": max(mults)}
F = list(csv.DictReader(open(os.path.join(R, "segment_fit_quarterly.csv"))))
res = [math.log(float(r["actual_m"]) / float(r["fitted_m"])) for r in F]
blocks = [sum(res[i:i + 4]) / 4 for i in range(len(res) - 3)]
blocks = [b - sum(blocks) / len(blocks) for b in blocks]   # centred: the drift already handles the bias
print(f"\nmodel error: {len(blocks)} four-quarter blocks of in-sample misses, sd {np.std(blocks, ddof=1):.1%} of revenue, range {min(blocks):+.1%} to {max(blocks):+.1%}")
full = []
for o in out:
    for b in blocks:
        rev_ = o["revenue"] * math.exp(b)
        full.append((value(rev_, o["path"], MULT[o["path"]])[2], W0[o["path"]] / 17 / len(blocks)))
vs = np.array([v for v, _ in full]); ws = np.array([w for _, w in full]); order = np.argsort(vs); cw = np.cumsum(ws[order])
pct = lambda q: float(vs[order][np.searchsorted(cw, q)])
ev_h = float((vs * ws).sum()); above_h = float(ws[vs > price].sum())
ev_nolink = sum(W0[o["path"]] / 17 * value(o["revenue"], o["path"], MULT[o["path"]])[2] for o in out)
print(f"multiple tied to the outcome, without the model error: expected value ${ev_nolink:.2f} (the Excel Distribution sheet)")
print(f"with the multiple tied to the outcome ({MULT['stop']:.1f}x / {MULT['half']:.1f}x / {MULT['continue']:.1f}x) and the model's error: expected value ${ev_h:.2f} "
      f"({ev_h / price - 1:+.1%}); median ${pct(0.5):.2f}; 10th pct ${pct(0.1):.2f}, 90th ${pct(0.9):.2f}; 5th ${pct(0.05):.2f}, 95th ${pct(0.95):.2f}; "
      f"P(value above ${price:.2f}) {above_h:.0%} across {len(full)} outcomes")
bins_h = {}
for v, w_ in full:
    b = math.floor(v); bins_h[b] = bins_h.get(b, 0) + w_
with open(os.path.join(R, "distribution_buckets.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["value_bucket", "probability_pct"]); [w.writerow([f"${b}-{b + 1}", round(100 * p, 1)]) for b, p in sorted(bins_h.items())]
print("probability by value bucket (honest version): " + ", ".join(f"${b}-{b + 1}: {p:.0%}" for b, p in sorted(bins_h.items())))
rho = float(open(os.path.join(R, "vol_share_link.txt")).read())
print(f"volatility and share gains: share_gain_persistence.py finds a correlation of {rho:+.2f} between BGC's lead and the VIX change, so the paths stay independent")
ev, p10, p50, p90, above = ev_h, pct(0.1), pct(0.5), pct(0.9), above_h
buy_below, sell_above = pct(0.35), pct(0.65)
print(f"the rule turns BUY below ${buy_below:.2f} (65% of outcomes above the price) and SELL above ${sell_above:.2f} (35% above)")
# Probability against price: the share of outcomes worth more than each price from $8 to $14.
tot_w = sum(w_ for _, w_ in full)
curve = [(p_, sum(w_ for v, w_ in full if v > p_) / tot_w) for p_ in [8 + 0.25 * i for i in range(25)]]
with open(os.path.join(R, "probability_vs_price.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["price", "p_value_above"]); [w.writerow([f"{p_:.2f}", round(100 * q, 1)]) for p_, q in curve]
print("probability the stock is worth more than the price: " + ", ".join(f"${p_:.0f} {q:.0%}" for p_, q in curve if p_ == int(p_)))

bear_joint = sum(1 for o in out if o["path"] == "stop" and o["rates_chg"] <= -0.163) / 17 * W0["stop"]
print(f"\nthe old bear case (activity down ~16% AND gains stop): {bear_joint:.1%} of outcomes, not the 20% I had")
med = float(np.median([o["rates_chg"] for o in out if o["path"] == "half"]))
drv_bull = {c: D26[c] * (1 + med) if c.startswith("cme") else D26[c] for c in cols}
rb = revenue(drv_bull, 1.0, 1 + drift); eb, cb, vb = value(rb, "continue")
print(f"a real bull case: CME volumes up the historical median ({med:+.0%}), full trend and drift -> revenue ${rb:,.0f}m, adjusted EPS ${eb:.2f}, value ${vb:.2f} ({vb / price - 1:+.0%})")
exp_rev = sum(W0[o["path"]] / 17 * o["revenue"] for o in out)
exp_eps = sum(W0[o["path"]] / 17 * o["adj_eps"] for o in out)
exp_comp = sum(W0[o["path"]] / 17 * o["comp_eps"] for o in out)
print(f"\nprobability-weighted 2027: revenue ${exp_rev:,.0f}m, adjusted EPS ${exp_eps:.2f}, comparable EPS ${exp_comp:.3f} (Street ${I['consensus_rev_2027_m']:,.0f}m, ${I['consensus_eps_2027']:.2f})")
exp_fmx = sum(W0[k] * float(S[FMX[k]["case"]]["fmx_value"]) for k in W0)
print(f"probability-weighted FMX value ${exp_fmx:.2f}; the price is {(price - exp_fmx) / exp_comp:.1f}x probability-weighted comparable EPS ex FMX; each 1x is ${exp_comp:.2f}")
open(os.path.join(R, "comparable_eps_exfmx.txt"), "w").write(f"{price} {exp_comp} {exp_fmx}")
target = ev * (1 + capm) - V["dividend_annual"]
print(f"\nexpected value ${ev:.2f}; 12-month target (plus a year at {capm:.2%} cost of equity, less ${V['dividend_annual']:.2f} dividend) ${target:.2f}")
print(f"expected 12-month total return from ${price:.2f}: {(target + V['dividend_annual']) / price - 1:+.1%}")
# Rating rule, set before these numbers: BUY if the probability that value exceeds the price is above 65%,
# SELL if below 35%, HOLD in between. The band is wide because the distribution is wide.
rating = "BUY" if above > 0.65 else "SELL" if above < 0.35 else "HOLD"
print(f"rating rule (probability value exceeds the price: SELL below 35%, BUY above 65%): {above:.0%} -> {rating}")
with open(os.path.join(R, "distribution_summary.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["metric", "value"])
    for k, v in [("expected_value", ev), ("p10", p10), ("median", p50), ("p90", p90), ("p_above_price", above), ("target_12m", target),
                 ("real_bull_value", vb), ("old_bear_joint_prob", bear_joint), ("exp_revenue_2027", exp_rev), ("exp_adj_eps_2027", exp_eps), ("exp_fmx", exp_fmx), ("buy_below", buy_below), ("sell_above", sell_above), ("rating", rating)]:
        w.writerow([k, round(v, 4) if isinstance(v, float) else v])

# Which input moves the expected value most? Each one moved to a plausible low and high, the rest held.
def ev_with(mult=None, d=None, stock=None, wp=None, margin=None):
    global mid, a1, PATH
    keep = (mid, a1, PATH, I["stock_pay_2027_m"])
    if mult: mid = mult
    if margin: a1 = margin
    if stock: I["stock_pay_2027_m"] = stock
    if d is not None: PATH = {"stop": (0.0, 1.0), "half": (0.5, 1 + d), "continue": (1.0, 1 + d)}
    w = wp or W0; tot = 0
    for prev, cur in zip(H, H[1:]):
        drv = {c: D26[c] * float(cur[c]) / float(prev[c]) for c in cols}
        for path, (tau, cal) in PATH.items():
            tot += w[path] / 17 * value(revenue(drv, tau, cal), path)[2]
    mid, a1, PATH, I["stock_pay_2027_m"] = keep
    return tot
base_ev = ev_with()
lo_m, hi_m = min(mults), max(mults)
T = [("Peer multiple", f"{lo_m:.1f}x / {hi_m:.1f}x", ev_with(mult=lo_m), ev_with(mult=hi_m)),
     ("Share-gain weights", "50/50/0 / 0/50/50", ev_with(wp={"stop": 0.5, "half": 0.5, "continue": 0.0}), ev_with(wp={"stop": 0.0, "half": 0.5, "continue": 0.5})),
     ("Out-of-sample drift", "0% / 11.1%", ev_with(d=0.0), ev_with(d=0.1111)),
     ("Incremental margin on revenue above or below 2026", "22% / 28%", ev_with(margin=0.22), ev_with(margin=0.28)),
     ("Stock pay 2027", "$374m / $306m", ev_with(stock=374), ev_with(stock=306))]
print(f"\nsensitivity of the expected value (${base_ev:.2f}) to one input at a time")
with open(os.path.join(R, "sensitivity_tornado.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["input", "range", "low_value", "high_value", "swing"])
    for n, rg, lo, hi in sorted(T, key=lambda x: -(x[3] - x[2])):
        print(f"  {n:50s} {rg:20s} ${lo:.2f} to ${hi:.2f} (swing ${hi - lo:.2f})")
        w.writerow([n, rg, round(lo, 2), round(hi, 2), round(hi - lo, 2)])
