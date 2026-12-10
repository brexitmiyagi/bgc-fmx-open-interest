# Why is BGC's adjusted tax rate only ~11%? FY2025 10-K tax note against the adjusted-earnings figures.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
A = {r["year"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_annual.csv")))}
I = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "forecast_inputs.csv")))}
gaap_tax, fed = 67.208, 44.923          # FY2025 10-K rate reconciliation (US$ m): total provision, tax at 21%
gaap_pre = fed / 0.21
pillar2 = 3.215
adj_pre, adj_post = float(A["2025"]["adj_pretax_m"]), float(A["2025"]["adj_posttax_m"])
adj_tax = adj_pre - adj_post
print(f"2025 GAAP: pre-tax ${gaap_pre:,.1f}m, tax ${gaap_tax:.1f}m, effective rate {gaap_tax / gaap_pre:.1%}; Pillar 2 added ${pillar2:.1f}m (1.5 points)")
print(f"2025 adjusted: pre-tax ${adj_pre:,.1f}m, tax ${adj_tax:.1f}m, rate {adj_tax / adj_pre:.1%}")
print(f"the adjusted tax charge is ${adj_tax - gaap_tax:+.1f}m different from GAAP tax: adjusted earnings add back ${adj_pre - gaap_pre:,.0f}m of costs but keep their tax deductions")
eq = float(A["2025"]["equity_comp_m"])
print(f"stock pay ${eq:.0f}m is the biggest of those costs; at 25% its deduction is worth about ${eq * 0.25:.0f}m, roughly the gap between a ~23% and a ~10% rate")
sh = I["shares_m"]
# What happens if BGC shifts pay from stock to cash. Stock pay is added back in adjusted earnings; cash pay
# is not. Both are deductible, so the tax bill in dollars doesn't change (ignoring the timing and price of
# the stock deduction). Adjusted pre-tax earnings fall by the full cash amount, the same tax is spread over a
# smaller base, so the adjusted rate rises. The rate rising is a symptom, not a second cost: the whole hit
# to adjusted EPS is the cash itself. GAAP earnings and owner earnings (which already deduct stock pay) don't move.
print("shifting pay from stock to cash, 2025 base:")
for x in (50, 100):
    pre, post = adj_pre - x, adj_post - x
    print(f"  ${x}m shifted: adjusted pre-tax ${pre:,.1f}m, same tax ${adj_tax:.1f}m, rate {adj_tax / pre:.1%} (from {adj_tax / adj_pre:.1%}); "
          f"adjusted post-tax -${x}m = -${x / sh:.2f} a share; owner earnings unchanged")
print("So the Street's adjusted EPS is the measure exposed to a change in pay mix. Owner earnings are not.")
