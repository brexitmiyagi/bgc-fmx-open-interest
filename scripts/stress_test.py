# Two questions.
# 1. What does BGC's share count do if the buyback shrinks? Each year BGC adds G new claims (net RSU grants, other
#    issuances, contingent shares). Cash spent on buybacks and award-tax settlements S removes S / price.
#    G is calibrated from history: claims change = G - S / average price, so G = change + S / price.
# 2. What would 2027 owner cash be, and what grant pace would let it match 2027 owner earnings?
# Plus the valuation as three cases (share gains stop / slow / continue), from history_distribution.csv.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
CB = {r["period_end"]: r for r in csv.DictReader(open(os.path.join(R, "share_count_bridge.csv")))}
BP = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "buyback_prices.csv")))}
ST = {r["line"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_statements.csv")))}
cl = lambda d: float(CB[d]["all_claims_m"])
G = {}
for p, a, b, col, yrs in (("2024", "2023-12-31", "2024-12-31", "FY2024", 1), ("2025", "2024-12-31", "2025-12-31", "FY2025", 1), ("9M2026", "2025-12-31", "2026-09-30", "9M2026", 0.75)):
    S = float(ST["buybacks"][col]) + float(ST["equity_award_redemptions"][col])
    G[p] = (cl(b) - cl(a) + S / float(BP[p]["avg_price"])) / yrs
    print(f"new claims added in {p}: {G[p]:.1f}m a year (claims {cl(b) - cl(a):+.1f}m, spend ${S:,.0f}m at ${float(BP[p]['avg_price']):.2f})")
px, base = 11.77, cl("2026-09-30")
g_lo, g_hi = (G["2024"] + G["2025"]) / 2, G["9M2026"]
print(f"\nstanding still at ${px}: ${g_lo * px:,.0f}m a year at the 2024-2025 pace ({g_lo:.0f}m shares), ${g_hi * px:,.0f}m at the 2026 pace ({g_hi:.0f}m)")
print("buyback + award-tax spend a year -> change in total claims a year (2024-2025 pace / 2026 pace)")
rows = []
for S in (466, 300, 200, 100, 0):
    a, b = (g_lo - S / px) / base, (g_hi - S / px) / base
    rows.append((S, a, b))
    print(f"  ${S:>3d}m{' (2026 run-rate)' if S == 466 else '':16s}: {a:+.1%} / {b:+.1%}")
# 2027 owner cash vs owner earnings
fcf27 = 586.0  # three_statement_model.py, before working capital
_, ceps, fmx = [float(x) for x in open(os.path.join(R, "comparable_eps_exfmx.txt")).read().split()]
oe27 = ceps * 520.4
mv = px * 492.2
print(f"\n2027: owner earnings ${oe27:,.0f}m (comparable EPS ${ceps:.3f} x 520.4m); free cash flow ${fcf27:,.0f}m before working capital")
for lab, g in (("2024-2025 pace", g_lo), ("2026 pace", g_hi)):
    oc = fcf27 - g * px
    print(f"  owner cash at the {lab}: ${oc:,.0f}m = {oc / mv:.1%} of today's ${mv:,.0f}m market value (owner earnings {oe27 / mv:.1%})")
g_need = (fcf27 - oe27) / px
print(f"  for owner cash to equal owner earnings, new claims must fall to {g_need:.1f}m a year ({g_need / base:.1%} of claims) from {g_lo:.0f}m-{g_hi:.0f}m ({g_lo / base:.1%}-{g_hi / base:.1%})")
# three cases
H = list(csv.DictReader(open(os.path.join(R, "history_distribution.csv"))))
W = {r["path"]: float(r["weight"]) for r in csv.DictReader(open(os.path.join(R, "share_gain_weights.csv")))}
print("\nthree cases (17 market years each, no model error; multiple 9.9x / 11.2x / 12.4x)")
for path, lab in (("stop", "share gains stop"), ("half", "gains slow"), ("continue", "gains continue")):
    v = [float(r["value"]) for r in H if r["share_path"] == path]
    print(f"  {lab:16s} weight {W[path]:.0%}: average ${sum(v) / len(v):.2f}, range ${min(v):.2f}-${max(v):.2f}")
with open(os.path.join(R, "stress_test.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["spend_m", "claims_change_2024_25_pace", "claims_change_2026_pace"]); [w.writerow([s, round(a, 4), round(b, 4)]) for s, a, b in rows]
# The Street: two analysts, both Buy, $16 targets (data/street_view.csv)
SV = list(csv.DictReader(open(os.path.join(D, "street_view.csv"))))
tgt = sum(float(r["target"]) for r in SV) / len(SV)
print(f"\nStreet: {len(SV)} analysts, average target ${tgt:.0f} = {tgt / 1.57:.1f}x 2027 consensus adjusted EPS ($1.57); after stock pay, ${tgt:.0f} is {(tgt - fmx) / ceps:.1f}x my 2027 comparable EPS")
