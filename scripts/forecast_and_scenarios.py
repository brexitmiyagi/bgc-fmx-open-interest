# 2027 forecast, sum of the parts and bull/base/bear cases, built on segment_model.py.
# Revenue by segment comes from the segment regressions under three paths for market activity:
#   bull = drivers stay at their 2026 average, base = halfway (geometric) between 2026 and the
#   2023-2025 average, bear = back to the 2023-2025 average. Each segment keeps its fitted trend.
# Pre-tax adjusted earnings come from the 2022-2026 quarterly relationship with revenue.
# FMX is pulled out of the broker and valued on revenue, so it isn't counted twice.
#
# Tax: BGC's adjusted tax line already takes the deduction for equity-based pay and loan
# forgiveness, so those come out gross; restructuring and Charity Day come out after 25%.
# No governance discount: the measurable cost of the Cantor relationship (services charged to BGC)
# is already an expense inside adjusted earnings. The script prints it per share.
import os, csv

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
I = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "forecast_inputs.csv")))}
V = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "inputs.csv")))}
SEG = {r["case"]: float(r["total"]) for r in csv.DictReader(open(os.path.join(R, "segment_forecast_2027.csv")))}
a0, a1 = [float(x) for x in open(os.path.join(R, "operating_leverage.txt")).read().split()]
t_ae, t_st, sh = I["ae_tax_rate"], I["statutory_tax"], I["shares_m"]
capm = V["ust10y"] / 100 + V["beta"] * V["erp"] / 100
g = V["growth"] / 100; price = V["bgc_price"]
other = 4 * I["other_revenue_q_avg_m"]
fmx_rev26 = I["fmx_rev_q3_2026_m"] * 4; fmx_ae26 = I["fmx_ae_loss_m"]
eff_post = I["fmx_partner_cash_m"] / I["fmx_partner_max_stake"]
print(f"FMX partners' price: ${I['fmx_partner_cash_m']}m for up to {I['fmx_partner_max_stake']:.2%} = ${eff_post:.0f}m effective, {eff_post/fmx_rev26:.1f}x FMX's run-rate revenue (${fmx_rev26:.0f}m); headline $666.7m = {666.7/fmx_rev26:.1f}x")
tw = I["tw_mktcap_m"] / I["tw_rev_2026e_m"]

def owner(post):
    return post - I["stock_pay_2027_m"] - I["loan_forgiveness_avg_m"] - (I["charity_m"] + I["restructuring_avg_m"]) * (1 - t_st)

CASES = {
    "bear": dict(fmx_g=0.10, fees=0.0, mult=2.0, stake=1 - 0.2575),
    "base": dict(fmx_g=0.25, fees=0.0, mult=round(eff_post / fmx_rev26, 1), stake=1 - I["fmx_partner_max_stake"]),
    "bull": dict(fmx_g=0.40, fees=10.0, mult=round(tw, 1), stake=1 - I["fmx_partner_max_stake"]),
}
vals = {}; rows = []
for k, c in CASES.items():
    rev = SEG[k] + other + c["fees"]
    pt = 4 * a0 + a1 * (rev - c["fees"]) + 0.6 * c["fees"]
    fmx_rev = fmx_rev26 * (1 + c["fmx_g"]) + c["fees"]
    fmx_pt = fmx_ae26 + 0.6 * (fmx_rev - fmx_rev26)
    post = (pt - 0.2575 * fmx_pt) * (1 - t_ae)
    oe = owner(post)
    oe_core = oe - 0.7425 * fmx_pt * (1 - t_ae)
    v_core = oe_core / (capm - g) / sh
    v_fmx = c["mult"] * fmx_rev * c["stake"] / sh
    vals[k] = v_core + v_fmx
    rows.append([k, round(rev, 0), round(pt, 1), round(post / sh, 3), round(oe / sh, 3), round(v_core, 2), round(v_fmx, 2), round(vals[k], 2), c["mult"], round(oe_core / sh, 4)])
    print(f"{k}: revenue ${rev:,.0f}m, pre-tax AE ${pt:.0f}m (FMX {fmx_pt:+.1f}m), adjusted EPS ${post/sh:.2f}, owner EPS ${oe/sh:.3f}; broker ${v_core:.2f} + FMX ${v_fmx:.2f} ({c['mult']}x revenue, BGC {c['stake']:.2%}) = ${vals[k]:.2f}")
with open(os.path.join(R, "scenarios_2027.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["case", "revenue_2027_m", "pretax_ae_2027_m", "adj_eps_2027", "owner_eps_2027", "broker_value", "fmx_value", "value", "fmx_multiple", "owner_eps_ex_fmx"]); w.writerows(rows)
print(f"\nCROSS-CHECK (the main valuation is peer_valuation.py): broker valued at {1/(capm-g):.1f}x 2027 owner earnings (CAPM {capm:.2%}, growth {g:.0%})")
for wts in [(0.25, 0.50, 0.25), (0.35, 0.50, 0.15), (0.15, 0.50, 0.35)]:
    wv = wts[0] * vals["bear"] + wts[1] * vals["base"] + wts[2] * vals["bull"]
    tg = wv * (1 + capm) - V["dividend_annual"]
    tag = "  <- used" if wts == (0.25, 0.50, 0.25) else ""
    print(f"CAPM cross-check, weights {wts}: value ${wv:.2f}, 12-month target ${tg:.2f}, BUY under ${0.75*tg:.2f}, SELL over ${1.25*tg:.2f}{tag}")
    if tag: target = tg
print(f"CAPM cross-check target ${target:.2f}; the rating comes from peer_valuation.py")

# Street bridge: what revenue does the consensus EPS need on the same cost line?
st_eps, st_rev = I["consensus_eps_2027"], I["consensus_rev_2027_m"]
base_rev = rows[1][1]; base_eps = rows[1][3]
eps_at_st_rev = (4 * a0 + a1 * st_rev - 0.2575 * 0.3) * (1 - t_ae) / sh
print(f"\nStreet 2027: revenue ${st_rev:,.0f}m, EPS ${st_eps:.2f}. On my cost line, ${st_rev:,.0f}m of revenue gives EPS ${eps_at_st_rev:.2f}")
print(f"bridge: Street ${st_eps:.2f} -> revenue gap (${st_rev-base_rev:,.0f}m) {base_eps-eps_at_st_rev:+.2f}... margin/other {eps_at_st_rev-st_eps:+.2f}; my base ${base_eps:.2f}")
print(f"  i.e. revenue explains ${eps_at_st_rev-base_eps:.2f} of the ${st_eps-base_eps:.2f} gap, the Street's higher margin the other ${st_eps-eps_at_st_rev:.2f}")

# Sensitivity: target vs 2027 revenue and incremental margin (base FMX treatment, 25/50/25 shape kept by shifting all cases)
print("\nsensitivity of the base-case value (no FMX change): rows = revenue vs base, cols = incremental margin")
grid = []
for dr in [-0.05, -0.025, 0.0, 0.025, 0.05]:
    line = [f"{dr:+.1%}"]
    for m in [0.22, a1, 0.28]:
        rev = rows[1][1] * (1 + dr)
        pt = (4 * a0 + a1 * rows[1][1]) + m * (rev - rows[1][1])
        post = (pt - 0.2575 * 0.3) * (1 - t_ae)
        oe_core = owner(post) - 0.7425 * 0.3 * (1 - t_ae)
        line.append(round(oe_core / (capm - g) / sh + rows[1][6], 2))
    grid.append(line); print(line)
with open(os.path.join(R, "sensitivity_value.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["revenue_vs_base", "margin_22pct", f"margin_{a1:.3f}", "margin_28pct"]); w.writerows(grid)

paid = I["cantor_services_charged_2025_m"] + I["cantor_collateral_charge_2025_m"] - I["cantor_services_revenue_2025_m"]
print(f"\nCantor relationship, 2025: BGC charged ${I['cantor_services_charged_2025_m']}m + ${I['cantor_collateral_charge_2025_m']}m collateral, paid ${I['cantor_services_revenue_2025_m']}m back for services; net ${paid:.1f}m = ${paid/sh:.2f}/share pre-tax, already inside adjusted earnings")
print(f"net debt ${I['net_debt_m']:.0f}m (${I['net_debt_m']/sh:.2f}/share) is in the broker's earnings through interest, so not subtracted again")
