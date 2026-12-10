# The measures the market already uses, before my own. For each firm and year:
#   free cash flow minus stock pay (stock pay = share-based compensation expense as reported)
#   change in the diluted share count (each company's own diluted weighted average)
# Then BGC's owner earnings against its owner cash in 2026 so far, and the gap between what BGC grants in RSUs and
# what it expenses.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
S = list(csv.DictReader(open(os.path.join(D, "standard_metrics.csv"))))
print(f"{'':10s} {'period':7s} {'revenue':>8s} {'FCF':>7s} {'SBC':>6s} {'FCF-SBC':>8s} {'% rev':>6s} {'diluted shares':>15s}")
for r in S:
    rev, fcf, sbc = float(r["revenue_m"]), float(r["fcf_m"]), float(r["sbc_m"])
    print(f"{r['company']:10s} {r['period']:7s} {rev:8.1f} {fcf:7.1f} {sbc:6.1f} {fcf - sbc:8.1f} {(fcf - sbc) / rev:6.1%} {r['diluted_shares_m']:>15s}")
def chg(c, a, b):
    x = {r["period"]: float(r["diluted_shares_m"]) for r in S if r["company"] == c and r["diluted_shares_m"]}
    return x[b] / x[a] - 1
print(f"\ndiluted shares 2023 -> 2025: BGC {chg('BGC', '2023', '2025'):+.1%}, TP ICAP {chg('TP ICAP', '2023', '2025'):+.1%}, Tradition {chg('Tradition', '2023', '2025'):+.1%}")
for c in ("BGC", "TP ICAP", "Tradition"):
    rr = [r for r in S if r["company"] == c and r["period"] in ("2024", "2025")]
    v = sum(float(r["fcf_m"]) - float(r["sbc_m"]) for r in rr) / sum(float(r["revenue_m"]) for r in rr)
    print(f"  FCF minus stock pay, 2024-2025: {c} {v:.1%} of revenue")
# BGC 2026 so far: owner earnings vs owner cash
Q = {r["quarter"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_quarterly.csv")))}
I = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "forecast_inputs.csv")))}
qs = ("2026Q1", "2026Q2", "2026Q3")
post = sum(float(Q[q]["adj_posttax_m"]) for q in qs)
stock = sum(float(Q[q]["equity_comp_m"]) - float(Q[q]["allocations_m"]) for q in qs)
oe = post - stock - 0.75 * I["loan_forgiveness_avg_m"] - 0.75 * (I["charity_m"] + I["restructuring_avg_m"]) * (1 - I["statutory_tax"])
ST = {r["line"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_statements.csv")))}
f9 = lambda l: float(ST[l]["9M2026"])
fcf9 = f9("cfo") - f9("capex_fixed_assets") - f9("capex_software"); spent = f9("buybacks") + f9("equity_award_redemptions")
print(f"\nBGC 9M 2026: owner earnings ${oe:,.0f}m (adjusted ${post:,.0f}m less stock pay ${stock:,.0f}m and averaged charges); "
      f"FCF ${fcf9:,.0f}m; FCF minus stock pay ${fcf9 - stock:,.0f}m; spent on own shares ${spent:,.0f}m, ${spent - stock:,.0f}m more than the stock pay expense; total claims unchanged")
RS = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "rsu_activity.csv")))}
for p in ("2024", "2025", "9M2026"):
    g = float(RS[p]["granted_k"]) / 1000 * float(RS[p]["grant_value_per_unit"])
    print(f"  RSUs granted {p}: ${g:,.0f}m of grant value" + (f" (${g / 0.75:,.0f}m a year)" if p == "9M2026" else ""))
print("  RSU amortization expense: $101.7m (2024), $163.6m (2025) (FY2025 10-K compensation note): expense still trails grants")
open(os.path.join(R, "owner_earnings_9m2026.txt"), "w").write(f"{oe:.1f} {fcf9:.1f} {stock:.1f} {spent:.1f}")
