# The buyback treadmill: cash BGC spends retiring stock and partnership units, against adjusted
# earnings and against what happens to the fully diluted share count.
# Cash = repurchases of Class A stock + redemption/repurchase of limited partnership interests
# (before the July 2023 conversion) or of equity awards (after it, mostly tax paid on vesting).
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
cash = {r["year"]: float(r["repurchase_class_a_m"]) + float(r["redemption_of_lp_interests_or_equity_awards_m"]) for r in csv.DictReader(open(os.path.join(D, "equity_cash_annual.csv")))}
A = {r["year"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_annual.csv")))}
rows = []; prev = None
for y in sorted(cash):
    ae = float(A[y]["adj_posttax_m"]); sh = float(A[y]["fd_shares_adj_m"])
    ch = "" if prev is None else f"{sh/prev-1:+.1%}"
    rows.append([y, round(cash[y], 1), round(ae, 1), round(cash[y] / ae, 3), sh, ch])
    print(f"{y}: spent ${cash[y]:,.1f}m = {cash[y]/ae:.0%} of post-tax adjusted earnings (${ae:,.1f}m); fully diluted shares {sh}m {ch}")
    prev = sh
c3 = sum(cash[y] for y in ("2023", "2024", "2025")); a3 = sum(float(A[y]["adj_posttax_m"]) for y in ("2023", "2024", "2025"))
s0, s1 = float(A["2022"]["fd_shares_adj_m"]), float(A["2025"]["fd_shares_adj_m"])
print(f"2023-2025: ${c3:,.0f}m spent, {c3/a3:.0%} of ${a3:,.0f}m adjusted earnings; share count {s0}m -> {s1}m ({s1/s0-1:+.1%})")
print("2021 includes buybacks funded by the $535m Insurance sale proceeds.")
b = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "buybacks.csv")))}
c9 = float(b["9M2026"]["repurchase_class_a_m"]) + float(b["9M2026"]["tax_withholding_on_vesting_m"])
print(f"9M 2026: ${c9:,.1f}m spent, {c9/538.0:.0%} of $538.0m adjusted earnings; shares bought back {b['9M2026']['shares_repurchased_m']}m vs issued for equity pay {b['9M2026']['shares_issued_equity_comp_m']}m")
with open(os.path.join(R, "buyback_treadmill.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["year", "cash_spent_m", "posttax_ae_m", "cash_over_ae", "fd_shares_m", "share_change"]); w.writerows(rows)
