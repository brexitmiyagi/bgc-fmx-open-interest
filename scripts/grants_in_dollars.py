# Grants in dollars, not shares.
# 1. Seasonality: what share of each year's RSU grants land in the first nine months? That decides how to annualise 2026.
# 2. Are grants sized in dollars? If the units granted fall as the price rises while the dollars hold up, yes.
# 3. The cost of standing still in dollars: the claims added in a year, valued at the price BGC pays to buy them back.
#    RSUs net of forfeitures plus share-denominated issuance (other issuances, contingent shares, acquisition shares).
#    Compare it with the cash-based figure from peer_bridge.py (spend + change in claims x price) to see if they agree.
# 4. Grant dollars against free cash flow, nine months against nine months.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
G = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "rsu_grants_ytd.csv")))}
RF = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_class_a_rollforward.csv")))}
BP = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "buyback_prices.csv")))}
ST = {r["line"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_statements.csv")))}
CB = {r["period_end"]: r for r in csv.DictReader(open(os.path.join(R, "share_count_bridge.csv")))}
F9 = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_fcf_9m.csv")))}
v = lambda p, c: float(G[p][c]) / 1000
print("1. seasonality: share of the full year granted by...")
for y in ("2024", "2025"):
    print(f"  {y}: Q1 {v(y + 'Q1', 'granted_k') / v(y + 'FY', 'granted_k'):.0%}, H1 {v(y + 'H1', 'granted_k') / v(y + 'FY', 'granted_k'):.0%}, 9M {v(y + '9M', 'granted_k') / v(y + 'FY', 'granted_k'):.0%} of units; "
          f"9M {v(y + '9M', 'grant_fair_value_k') / v(y + 'FY', 'grant_fair_value_k'):.0%} of dollars")
share9 = (v("20249M", "grant_fair_value_k") / v("2024FY", "grant_fair_value_k") + v("20259M", "grant_fair_value_k") / v("2025FY", "grant_fair_value_k")) / 2
u9 = (v("20249M", "granted_k") / v("2024FY", "granted_k") + v("20259M", "granted_k") / v("2025FY", "granted_k")) / 2
g26 = v("20269M", "grant_fair_value_k") / share9; u26 = v("20269M", "granted_k") / u9
print(f"  2026 full year on that pattern: {u26:.1f}m units, ${g26:,.0f}m (dividing by 0.75 would give {v('20269M', 'granted_k') / 0.75:.1f}m and ${v('20269M', 'grant_fair_value_k') / 0.75:,.0f}m)")
print("\n2. units vs dollars")
for y in ("2024FY", "2025FY"):
    print(f"  {y[:4]}: {v(y, 'granted_k'):.1f}m units at ${v(y, 'grant_fair_value_k') / v(y, 'granted_k'):.2f} = ${v(y, 'grant_fair_value_k'):,.0f}m")
print(f"  2026 est: {u26:.1f}m units, ${g26:,.0f}m")
print("  as the price rose, units fell and dollars rose modestly: grants look sized in dollars, so the cost of absorbing them is roughly the dollars, not units x today's price")
print("\n3. cost of standing still, in dollars")
rows = []
for p, a, b, col, k in (("2024", "2023-12-31", "2024-12-31", "FY2024", "2024FY"), ("2025", "2024-12-31", "2025-12-31", "FY2025", "2025FY"), ("9M2026", "2025-12-31", "2026-09-30", "9M2026", "20269M")):
    px = float(BP[p]["avg_price"])
    net_rsu = v(k, "granted_k") - v(k, "forfeited_k")
    shr = sum(float(RF[p][c]) for c in ("other_issuances_k", "contingent_and_redemptions_k", "acquisitions_k")) / 1000
    flow = (net_rsu + shr) * px
    spend = float(ST["buybacks"][col]) + float(ST["equity_award_redemptions"][col])
    cash_based = spend + (float(CB[b]["all_claims_m"]) - float(CB[a]["all_claims_m"])) * px
    rows.append((p, net_rsu * px, shr * px, flow, cash_based))
    print(f"  {p}: RSUs {net_rsu:.1f}m x ${px:.2f} = ${net_rsu * px:,.0f}m + share-denominated issuance {shr:.1f}m = ${shr * px:,.0f}m -> ${flow:,.0f}m; "
          f"cash-based (spend ${spend:,.0f}m + change in claims) ${cash_based:,.0f}m; gap ${cash_based - flow:+,.0f}m")
print("  2024 and 2025 agree within about $6m. In 9M 2026 the cash-based figure is $87m higher.")
A = {r["item"]: float(r["value_m"]) for r in csv.DictReader(open(os.path.join(D, "award_tax_breakdown_9m2026.csv")))}
known = A["rsu_shares_withheld_for_tax"] + A["rsu_tax_accounts_vested"]
print(f"  9M 2026 'payments for tax obligations related to equity awards' ${A['payments_for_tax_obligations']:.1f}m: RSU shares withheld ${A['rsu_shares_withheld_for_tax']:.1f}m + RSU Tax Accounts vested ${A['rsu_tax_accounts_vested']:.1f}m = ${known:.1f}m disclosed; ${A['payments_for_tax_obligations'] - known:.1f}m not broken out")
print(f"  contingent and other excluded claims rose about {A['contingent_claims_increase_m_shares']:.1f}m shares (${A['contingent_claims_increase_m_shares'] * 11.37:.0f}m at $11.37), which may be measurement rather than cash")
print("  so RSU Tax Accounts explain only $8.4m; most of the gap is in the undisclosed part of the tax-payments line")
shr_year = sum(sum(float(RF[p][c]) for c in ("other_issuances_k", "contingent_and_redemptions_k", "acquisitions_k")) / 1000 / (0.75 if p == "9M2026" else 1) for p in ("2024", "2025", "9M2026")) / 3
print(f"  price sensitivity: only the share-denominated issuance (~{shr_year:.0f}m shares a year) scales with the price: about ${shr_year:.0f}m a year per $1")
print("\n4. grant dollars vs free cash flow, nine months")
for y, k in (("9M2024", "20249M"), ("9M2025", "20259M"), ("9M2026", "20269M")):
    f = F9[y]; fcf = float(f["cfo_m"]) - float(f["capex_fixed_m"]) - float(f["capex_software_m"])
    print(f"  {y}: RSU grants ${v(k, 'grant_fair_value_k'):,.0f}m, free cash flow ${fcf:,.0f}m")
print("  full years: grants $176m -> $191m (+8%); free cash flow $243m -> $328m (+35%)")
# 2027 owner cash in dollars
oe27 = float(open(os.path.join(R, "comparable_eps_exfmx.txt")).read().split()[1]) * 520.4
grants27 = g26 * 1.10; forf = 12; share_iss = shr_year * 11.77
need = grants27 - forf + share_iss
print(f"\n2027 (dollars): RSU grants ${grants27:,.0f}m (2026 estimate +10%) - forfeitures ${forf}m + share-denominated issuance ${share_iss:,.0f}m = ${need:,.0f}m to stand still")
for lab, extra in (("if the 2026 gap doesn't repeat", 0), ("if it repeats (~$117m a year)", 87 / 0.75)):
    oc = 586 - need - extra
    print(f"  owner cash {lab}: ${oc:,.0f}m = {oc / (11.77 * 492.2):.1%} yield, against owner earnings ${oe27:,.0f}m")
with open(os.path.join(R, "grants_in_dollars.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["period", "rsu_cost_m", "share_issuance_cost_m", "flow_based_m", "cash_based_m"])
    for r in rows: w.writerow([r[0]] + [round(x, 1) for x in r[1:]])
