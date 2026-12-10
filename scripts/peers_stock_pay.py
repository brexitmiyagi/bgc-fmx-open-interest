# BGC's headline "adjusted" earnings add back stock pay. Most of its peers'
# headline numbers don't. So I put every broker on the same footing: earnings
# after stock pay (reported net income already charges it), with acquired
# intangible amortization added back after a 25% tax, and compare stock pay
# with the earnings it comes out of.
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "..", "data", "peers_stock_pay.csv"))))
num = lambda v: float(v) if v not in ("", None) else None

print(f"{'company':32s} {'stock pay / pre-stock-pay earnings':>12s} {'stock pay / revenue':>10s} {'P/E reported':>8s} {'P/E ex acq. amort.':>8s}")
for r in rows:
    ni, sp, rev, amort = num(r["net_income_m"]), num(r["stock_pay_m"]), num(r["revenue_m"]), num(r["acquired_amortization_m"])
    owners = num(r["net_income_to_owners_m"]) or ni
    eps, px = num(r["diluted_eps"]), num(r["price"])
    share = f"{sp / (ni + sp):.0%}" if sp is not None else "n/a"
    per_rev = f"{sp / rev:.1%}" if sp is not None and rev else "n/a"
    pe = px / eps
    # scale EPS by (owners' income + after-tax amortization) / owners' income
    pe_x = f"{px / (eps * (owners + 0.75 * amort) / owners):.1f}x" if amort is not None else "n/a"
    print(f"{r['company'] + ' ' + r['fiscal_year']:32s} {share:>12s} {per_rev:>10s} {pe:>7.1f}x {pe_x:>8s}")

# BGC on its own trailing numbers, from owner_earnings.py
print()
print("BGC trailing four quarters to 3Q2026 (owner_earnings.py): stock pay $325.5m vs GAAP net income for")
print("fully diluted shares $232.9m -> stock pay is " + f"{325.5 / (232.9 + 325.5):.0%}" + " of pre-stock-pay earnings")
print("BGC price $11.77: 8.3x adjusted EPS $1.41 (stock pay added back), 19.7x GAAP-like $0.598, 17.8x owner EPS $0.663")
print("Tradition: stock pay and diluted EPS not in what I could read; P/E uses basic EPS")

# The test that matters more: does BGC pay its people MORE in total, or just pay them in stock
# instead of cash? Total compensation (cash + stock) as a share of revenue, interdealer brokers only.
print("\nTotal pay (cash + stock) as % of revenue, and stock's share of that pay")
for r in csv.DictReader(open(os.path.join(HERE, "..", "data", "peers_total_pay.csv"))):
    rev, tp, sp = float(r["revenue_m"]), float(r["total_pay_m"]), float(r["stock_pay_m"])
    print(f"  {r['company'] + ' ' + r['period']:40s} total pay {tp / rev:.1%} of revenue; stock {sp / rev:.1%} of revenue, {sp / tp:.0%} of pay")
print("Stock pay reconciles: GAAP equity-based line FY2025 $329.6m - 9M 2025 $233.7m + 9M 2026 $232.2m = $328.1m trailing,")
print("the same as the adjusted-earnings add-back ($325.5m of stock pay + $2.6m allocations of net income).")
# Data businesses pay differently from broking, so the same ratio with each firm's data revenue taken out:
# BGC's data, network and post-trade line, TP ICAP's Parameta Solutions (external), Tradition has none.
print("\nTotal pay as % of revenue excluding data businesses")
B = {r["quarter"]: r for r in csv.DictReader(open(os.path.join(HERE, "..", "data", "bgc_segments_q.csv")))}
for r in csv.DictReader(open(os.path.join(HERE, "..", "data", "peers_total_pay.csv"))):
    if not r["data_revenue_m"]: continue
    rev = float(r["revenue_m"]) - float(r["data_revenue_m"])
    print(f"  {r['company'] + ' ' + r['period']:40s} {float(r['total_pay_m']) / rev:.1%} (revenue ex data {rev:,.0f})")
