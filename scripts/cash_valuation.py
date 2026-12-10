# A second valuation, from cash. Stock pay costs nothing in cash when it's granted, but BGC then spends cash
# to stop the share count growing: buybacks, plus cash paid to settle equity awards. So the cash left for owners is
#   cash from operations - capex - (buybacks + award settlements) - (rise in the diluted share count x price)
# i.e. free cash flow after keeping the share count flat.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
ST = {r["line"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_statements.csv")))}
A = {r["year"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_annual.csv")))}
PF = {r["company"]: r for r in csv.DictReader(open(os.path.join(D, "peers_fcf.csv")))}
PJ = {r["line"]: r for r in csv.DictReader(open(os.path.join(R, "three_statement_projection.csv")))}
DS = {r["metric"]: r["value"] for r in csv.DictReader(open(os.path.join(R, "distribution_summary.csv")))}
V = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "inputs.csv")))}
f = lambda l, c: float(ST[l][c])
price, sh = V["bgc_price"], 492.213; mc = price * sh
print("history ($m): free cash flow, cash spent holding the count, owner cash flow")
tot = 0; costs = {}
for y in ("2023", "2024", "2025"):
    c = "FY" + y
    fcf = f("cfo", c) - f("capex_fixed_assets", c) - f("capex_software", c)
    spend = f("buybacks", c) + f("equity_award_redemptions", c)
    d_sh = float(A[y]["fd_shares_adj_m"]) - float(A[str(int(y) - 1)]["fd_shares_adj_m"])
    px = (float(A[y]["price_year_end"]) + float(A[str(int(y) - 1)]["price_year_end"])) / 2
    hold = spend + d_sh * px; costs[y] = hold; tot += fcf - hold
    print(f"  {y}: FCF ${fcf:,.1f}m; buybacks + award settlements ${spend:,.1f}m; diluted shares {d_sh:+.1f}m at ~${px:.2f}; cost of holding the count ${hold:,.1f}m; owner cash flow ${fcf - hold:+,.1f}m")
fcf9 = f("cfo", "9M2026") - f("capex_fixed_assets", "9M2026") - f("capex_software", "9M2026")
sp9 = f("buybacks", "9M2026") + f("equity_award_redemptions", "9M2026")
print(f"  9M 2026: FCF ${fcf9:,.1f}m; buybacks + award settlements ${sp9:,.1f}m (diluted count 490.4m in Q4 2025, 492.2m in Q3 2026); owner cash flow about ${fcf9 - sp9:+,.1f}m")
tot += fcf9 - sp9
print(f"  2023 to 9M 2026 together: owner cash flow ${tot:+,.0f}m, while debt rose ${1775.2 - 1051.1:,.0f}m from the end of 2022 (acquisitions ${39.8 + 64.2 + 280.7:,.0f}m, the other ${1775.2 - 1051.1 - (39.8 + 64.2 + 280.7):,.0f}m covering payouts above cash flow)")
print(f"compare: accounting stock pay 2025 ${f('equity_based_comp', 'FY2025'):.1f}m vs cash cost of holding the count ${costs['2025']:.1f}m; "
      f"9M 2026 annualized ${sp9 * 4 / 3:.1f}m vs equity-based comp ${f('equity_based_comp', '9M2026') * 4 / 3:.1f}m")

fcf27 = float(PJ["fcf"]["2027E"])
lo_cost, hi_cost = costs["2025"], sp9 * 4 / 3
own_hi, own_lo = fcf27 - lo_cost, fcf27 - hi_cost
print(f"\n2027E free cash flow before working capital ${fcf27:,.0f}m (three_statement_model.py); less the cost of holding the count "
      f"(${lo_cost:,.0f}m as in 2025 to ${hi_cost:,.0f}m at the 2026 pace) -> owner cash flow ${own_lo:,.0f}m to ${own_hi:,.0f}m, "
      f"${own_lo / sh:.2f} to ${own_hi / sh:.2f} a share, a {own_lo / mc:.1%} to {own_hi / mc:.1%} yield at ${price:.2f}")
fmx = float(DS["exp_fmx"]) if "exp_fmx" in DS else 1.40
vals = []
for n, r in PF.items():
    y_ = float(r["fcf_yield"])
    lo, hi = own_lo / sh / y_ + fmx, own_hi / sh / y_ + fmx
    vals += [lo, hi]
    print(f"  at {n}'s trailing FCF yield {y_:.2%} ({r['as_of']}; payout of FCF {float(r['fcf_payout_ratio']):.0%}): ${lo:.2f} to ${hi:.2f} a share incl. FMX ${fmx:.2f}")
mid = (min(vals) + max(vals)) / 2
print(f"cash method range ${min(vals):.2f} to ${max(vals):.2f}, midpoint ${mid:.2f} ({mid / price - 1:+.0%})")
print("Caveats: the peers' trailing cash flows swing with working capital (TP ICAP paid out 154% of its trailing FCF), and part of BGC's")
print("buyback spend offsets units granted in earlier years, so the cash view overstates the cost of one year's stock pay. I use it as a check.")
with open(os.path.join(R, "cash_valuation.txt"), "w") as fh: fh.write(f"{min(vals)}\n{max(vals)}\n{mid}\n")
