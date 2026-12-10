# Where does BGC's dilution come from, and why does holding the share count cost more cash than the stock pay
# expense? Every claim on BGC's equity at each period end:
#   Class A outstanding + Class B outstanding (counted in EPS)
#   + participating RSUs (in the share count BGC uses for adjusted EPS, anti-dilutive for GAAP EPS)
#   + contingent shares and non-participating RSUs and restricted stock not yet earned (left out of every share count)
# From the Corporate Conversion (July 2023) onward the structure is comparable; before it there were partnership units.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
S = list(csv.DictReader(open(os.path.join(D, "share_bridge.csv"))))
X = list(csv.DictReader(open(os.path.join(D, "excluded_unvested_history.csv"))))
price = 11.77
print("excluded from every share count because not yet earned (m shares): " + ", ".join(f"{r['year_end']} {r['excluded_m']}" for r in X) + f", Sep 2026 {S[-1]['excluded_unvested_m']}")
print(f"\n{'period end':12s} {'Class A':>8s} {'Class B':>8s} {'part. RSUs':>10s} {'counted':>8s} {'not yet earned':>15s} {'all claims':>10s}")
rows = []
for r in S:
    a, b = float(r["class_a_outstanding_k"]) / 1000, float(r["class_b_outstanding_k"]) / 1000
    p, x = float(r["participating_rsus_m"]), float(r["excluded_unvested_m"])
    counted = a + b + p; total = counted + x
    rows.append((r["period_end"], counted, x, total, r["buybacks_plus_award_cash_m"]))
    print(f"{r['period_end']:12s} {a:8.1f} {b:8.1f} {p:10.1f} {counted:8.1f} {x:15.1f} {total:10.1f}")
print("\nchange in claims vs cash spent on buybacks and award tax settlements:")
idx = {r[0]: r for r in rows}
for a, b in (("2023-12-31", "2024-12-31"), ("2024-12-31", "2025-12-31"), ("2025-12-31", "2026-09-30")):
    ra, rb = idx[a], idx[b]; cash = float(rb[4])
    dc, dt = rb[1] - ra[1], rb[3] - ra[3]
    per = f"${cash / -dt:,.0f} per share removed" if dt < -0.05 else "no net reduction"
    print(f"  {a[:7]} to {b[:7]}: counted shares {dc:+.1f}m, all claims {dt:+.1f}m ({dt / ra[3]:+.1%}); cash ${cash:,.1f}m; {per}")
last = rows[-1]
print(f"\nSep 2026: {last[2]:.1f}m shares granted but not yet earned sit outside the {last[1]:.1f}m counted, {last[2] / last[1]:.1%} more; "
      f"worth ${last[2] * price:,.0f}m at ${price:.2f}. Up from {X[0]['excluded_m']}m at the end of 2020.")
print("The stock pay expense for these is already being recognised over their vesting, so owner earnings carry it. The cash")
print("to neutralise them comes later, at the share price when they vest, which is why the cash cost runs above the expense.")
print("Note: weighted-average counts (490.4m in Q4 2025, 492.2m in Q3 2026) suggest a rise; at period ends the counted shares fell.")
with open(os.path.join(R, "share_count_bridge.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["period_end", "counted_m", "not_yet_earned_m", "all_claims_m"]); [w.writerow([r[0], round(r[1], 1), round(r[2], 1), round(r[3], 1)]) for r in rows]
