# How much new stock BGC hands out each year, and what its buyback and award-tax cash actually buys.
# Gross dilution = RSUs granted (less forfeited) as a share of the counted share base.
# The cash split, at each period's average buyback price:
#   offsetting new grants     = net RSU grants x price  (stock pay settled in cash, a cost of pay)
#   net reduction in claims   = fall in total claims (share_count_bridge.py) x price (the part owners keep)
#   other                     = the rest: other share issuances BGC doesn't itemise (9-10m a year), contingent and
#                               acquisition shares, and timing
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
RS = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "rsu_activity.csv")))}
BP = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "buyback_prices.csv")))}
CB = {r["period_end"]: r for r in csv.DictReader(open(os.path.join(R, "share_count_bridge.csv")))}
ST = {r["line"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_statements.csv")))}
print("gross dilution (RSUs granted, net of forfeitures, as % of counted shares at the start of the period)")
spans = {"2024": ("2023-12-31", "2024-12-31", "FY2024", 1), "2025": ("2024-12-31", "2025-12-31", "FY2025", 1), "9M2026": ("2025-12-31", "2026-09-30", "9M2026", 0.75)}
out = []
for p, (a, b, col, yrs) in spans.items():
    g = (float(RS[p]["granted_k"]) - float(RS[p]["forfeited_k"])) / 1000
    base = float(CB[a]["counted_m"])
    print(f"  {p}: granted {float(RS[p]['granted_k']) / 1000:.1f}m, forfeited {float(RS[p]['forfeited_k']) / 1000:.1f}m -> {g / base:.1%} of {base:.0f}m" + (f" ({g / base / yrs:.1%} a year)" if yrs != 1 else ""))
    price = float(BP[p]["avg_price"])
    cash = float(ST["buybacks"][col]) + float(ST["equity_award_redemptions"][col])
    red = float(CB[a]["all_claims_m"]) - float(CB[b]["all_claims_m"])
    offset, reduce_ = g * price, max(red, 0) * price
    other = cash - offset - reduce_
    out.append((p, cash, offset, reduce_, other, g / base / yrs))
print("\nwhat the cash bought ($m, at each period's average buyback price)")
for p, cash, off, red, oth, _ in out:
    print(f"  {p}: spent {cash:,.1f} = offsetting new grants {off:,.1f} ({off / cash:.0%}) + net reduction in claims {red:,.1f} ({red / cash:.0%}) + other issuance and timing {oth:,.1f} ({oth / cash:.0%})")
tot = [sum(x[i] for x in out) for i in (1, 2, 3, 4)]
print(f"  2024 to 9M 2026: spent {tot[0]:,.0f} = grants {tot[1]:,.0f} ({tot[1] / tot[0]:.0%}) + net reduction {tot[2]:,.0f} ({tot[2] / tot[0]:.0%}) + other {tot[3]:,.0f} ({tot[3] / tot[0]:.0%})")
fr = [float(RS[p]["forfeited_k"]) / (float(RS[p]["opening_rsus_k"]) + float(RS[p]["granted_k"])) / (0.75 if p == "9M2026" else 1) for p in ("2024", "2025", "9M2026")]
print(f"\nRSU forfeiture rate (forfeited / opening + granted, annualized): " + ", ".join(f"{x:.1%}" for x in fr) + f"; average {sum(fr) / 3:.1%} a year")
with open(os.path.join(R, "forfeiture_rate.txt"), "w") as fh: fh.write(f"{sum(fr) / 3}\n")
with open(os.path.join(R, "gross_dilution.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["period", "cash_m", "offset_grants_m", "net_reduction_m", "other_m", "gross_dilution_annual"])
    for r in out: w.writerow([r[0]] + [round(x, 1) for x in r[1:5]] + [round(r[5], 4)])
