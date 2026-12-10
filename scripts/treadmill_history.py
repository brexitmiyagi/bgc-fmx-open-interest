# BGC's treadmill since 2020: cash spent on buybacks plus partnership-unit redemptions and award-tax settlements,
# against total claims on the equity. Before the July 2023 corporate conversion the count is BGC's diluted weighted
# average (which includes partnership units) plus awards excluded from it; from 2023 it is the year-end count.
# The two bases differ, so treat the 2020 starting point as approximate.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
H = list(csv.DictReader(open(os.path.join(D, "bgc_claims_history.csv"))))
cum = 0
for r in H:
    cash = float(r["buybacks_m"]) + float(r["unit_redemptions_and_award_tax_m"]); cum += cash
    cl = float(r["shares_m"]) + float(r["unearned_m"])
    print(f"  {r['year']:7s} claims {cl:6.1f}m  cash ${cash:6.1f}m  cumulative ${cum:7.1f}m")
c0 = float(H[0]["shares_m"]) + float(H[0]["unearned_m"]); c1 = float(H[-1]["shares_m"]) + float(H[-1]["unearned_m"])
mv = 11.77 * 492.2
print(f"2020 to Sep 2026: ${cum:,.0f}m spent ({cum / mv:.0%} of today's ${mv:,.0f}m market value); total claims {c0:.1f}m -> {c1:.1f}m ({c1 / c0 - 1:+.1%})")
