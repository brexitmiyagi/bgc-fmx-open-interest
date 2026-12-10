# Does stock pay shrink when revenue does? BGC's equity-based comp (less allocations of net income to
# partnership units) against total revenue, and owner earnings against adjusted earnings, 2020-2025.
# 2020-2021 revenue includes the Insurance business sold in November 2021, so 2022 total revenue is not
# like-for-like; brokerage revenue fell 2.6% in 2022 (segment_model.py).
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
A = {r["year"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_annual.csv")))}
REV = {r["year"]: float(r["revenue_m"]) for r in csv.DictReader(open(os.path.join(D, "revenue_annual.csv")))}
O = {r["year"]: r for r in csv.DictReader(open(os.path.join(R, "owner_earnings_history.csv")))}
prev = None
for y in ("2020", "2021", "2022", "2023", "2024", "2025"):
    sp = float(A[y]["equity_comp_m"]) - float(A[y]["allocations_m"])
    ch = "" if prev is None else f" ({sp / prev[0] - 1:+.1%} vs revenue {REV[y] / prev[1] - 1:+.1%})"
    print(f"{y}: revenue ${REV[y]:,.1f}m, stock pay ${sp:,.1f}m{ch}; adjusted EPS ${float(O[y]['adj_eps']):.3f}, owner EPS ${float(O[y]['owner_eps']):.3f}")
    prev = (sp, REV[y])
print("2020-2022: revenue fell each year (partly the Insurance sale) and stock pay rose each year, 169.5 -> 237.8.")
print("Over the same years adjusted EPS rose from $0.577 to $0.688 while owner EPS fell from $0.201 to $0.140.")

# The cleaner test: brokerage revenue without the insurance business, which BGC sold on 1 Nov 2021.
# Here stock pay is the full equity-based comp line including allocations, because BGC's 2019 release
# doesn't split out allocations.
X = list(csv.DictReader(open(os.path.join(D, "bgc_brokerage_ex_insurance.csv"))))
print("\nbrokerage revenue excluding insurance vs equity-based comp (incl. allocations):")
for a, b in zip(X, X[1:]):
    ra = float(a["total_brokerage_m"]) - float(a["insurance_m"]); rb = float(b["total_brokerage_m"]) - float(b["insurance_m"])
    sa, sb = float(a["equity_based_comp_incl_allocations_m"]), float(b["equity_based_comp_incl_allocations_m"])
    print(f"  {b['year']}: brokerage ex insurance ${rb:,.1f}m ({rb / ra - 1:+.1%}), equity-based comp ${sb:,.1f}m ({sb / sa - 1:+.1%})")
r0 = float(X[0]["total_brokerage_m"]) - float(X[0]["insurance_m"]); r3 = float(X[-1]["total_brokerage_m"]) - float(X[-1]["insurance_m"])
s0 = float(X[0]["equity_based_comp_incl_allocations_m"]); s3 = float(X[-1]["equity_based_comp_incl_allocations_m"])
print(f"2019 to 2022: brokerage revenue ex insurance {r3 / r0 - 1:+.1%}, equity-based comp {s3 / s0 - 1:+.1%}. It fell 2.0% in 2022 including allocations;")
print("excluding allocations (a profit share, not pay) it rose 7.2% that year.")
