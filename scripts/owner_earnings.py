# BGC's adjusted earnings leave out stock pay. BGC pays a big chunk of its brokers in stock
# and then spends cash buying shares back so the count doesn't grow. I take the stock pay out
# gross: BGC's adjusted tax line already takes the tax deduction for equity-based pay and loan
# forgiveness, so allowing another tax shield would count it twice. The yearly 9/11 Charity
# Day gift and restructuring come out after a 25% statutory-type rate, since the adjusted tax
# line doesn't deduct those.
# Then there's a third thing adjusted earnings skip: "other compensation charges". That's
# restructuring pay and loan forgiveness. It's lumpy, so I take the 2020-2025 average and deduct
# that every year. I leave out the $168.6m of 2021 charges BGC's 10-K ties to the Insurance sale,
# which was paid for by a $313m gain.
import os, csv, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")
R = os.path.join(HERE, "..", "results")
os.makedirs(R, exist_ok=True)
rd = lambda n: list(csv.DictReader(open(os.path.join(D, n))))
inp = {r["name"]: float(r["value"]) for r in rd("inputs.csv")}
q = rd("bgc_quarterly.csv")
oc = {r["period"]: r for r in rd("other_comp_charges.csv")}
years = [str(y) for y in range(2020, 2026)]
other_avg = sum(float(oc[y]["other_comp_charges_m"]) - float(oc[y]["insurance_sale_related_m"]) for y in years) / len(years)
ST = 0.25
loan_avg = sum(float(oc[y]["loan_forgiveness_excluded_m"]) - (float(oc[y]["loan_forgiveness_excluded_m"]) if y == "2021" else 0) for y in years) / len(years)
restr_avg = other_avg - loan_avg
other_ttm = sum(float(oc[k]["other_comp_charges_m"]) for k in ["2025Q4", "2026Q1", "2026Q2", "2026Q3"])

ttm = {k: sum(float(r[k]) for r in q) for k in ["revenue_m", "adj_pretax_m", "adj_posttax_m", "equity_comp_m", "allocations_m", "gaap_net_income_fd_m", "amort_intangibles_m"]}
ttm_eps = sum(float(r["adj_eps"]) for r in q)
shares = float(q[-1]["fd_shares_adj_m"])
tax = 1 - ttm["adj_posttax_m"] / ttm["adj_pretax_m"]
stock_pay = ttm["equity_comp_m"] - ttm["allocations_m"]
charity = inp["charity_day_m"]
owner = ttm["adj_posttax_m"] - stock_pay - charity * (1 - ST)
owner_eps = owner / shares
owner_n = owner - loan_avg - restr_avg * (1 - ST)
owner_n_eps = owner_n / shares
owner_a = owner - 41.8 - (other_ttm - 41.8) * (1 - ST)
price = inp["bgc_price"]

print("Trailing four quarters, Q4 2025 to Q3 2026")
print(f"  revenue ${ttm['revenue_m']:,.1f}m")
print(f"  adjusted pre-tax ${ttm['adj_pretax_m']:.1f}m, post-tax ${ttm['adj_posttax_m']:.1f}m, implied tax rate {tax:.1%}")
print(f"  adjusted EPS (sum of quarters) ${ttm_eps:.2f}; price/adjusted EPS {price/ttm_eps:.1f}x")
print(f"  equity-based comp line ${ttm['equity_comp_m']:.1f}m, of which allocations of net income ${ttm['allocations_m']:.1f}m, stock pay ${stock_pay:.1f}m")
print(f"  stock pay taken out gross ${stock_pay:.1f}m (BGC's adjusted tax already deducts it); Charity Day after 25% tax ${charity*(1-ST):.1f}m")
print(f"  other comp charges 2020-2025 average split: loan forgiveness ${loan_avg:.1f}m (gross), restructuring and other ${restr_avg:.1f}m (after 25% tax)")
print(f"  owner earnings ${owner:.1f}m on {shares:.1f}m fully diluted shares = ${owner_eps:.3f}/share")
print(f"  price/owner earnings {price/owner_eps:.1f}x; GAAP net income for fully diluted shares ${ttm['gaap_net_income_fd_m']:.1f}m")
print(f"  other compensation charges left out of adjusted earnings: trailing four quarters ${other_ttm:.1f}m; 2020-2025 average without the Insurance-sale charges ${other_avg:.1f}m")
print(f"  owner earnings after the average other comp charges ${owner_n:.1f}m = ${owner_n_eps:.3f}/share, P/E {price/owner_n_eps:.1f}x  <- base case")
print(f"  owner earnings after the actual trailing charges ${owner_a:.1f}m = ${owner_a/shares:.3f}/share")
gaap_like = owner_n - ttm["amort_intangibles_m"] * (1 - ST)
print(f"  for the peer comparison, also take out amortization of acquired intangibles (${ttm['amort_intangibles_m']:.1f}m pre-tax), which TP ICAP's GAAP earnings carry: ${gaap_like:.1f}m = ${gaap_like/shares:.3f}/share")
print(f"  stock pay as % of adjusted post-tax earnings: {stock_pay/ttm['adj_posttax_m']:.1%}")

bb = {r["period"]: r for r in rd("buybacks.csv")}
cash9m26 = float(bb["9M2026"]["repurchase_class_a_m"]) + float(bb["9M2026"]["tax_withholding_on_vesting_m"])
q4_25 = (float(bb["FY2025"]["repurchase_class_a_m"]) - float(bb["9M2025"]["repurchase_class_a_m"])) + (float(bb["FY2025"]["tax_withholding_on_vesting_m"]) - float(bb["9M2025"]["tax_withholding_on_vesting_m"]))
print(f"\nCash on buybacks plus tax withheld on vesting shares: 9M 2026 ${cash9m26:.1f}m, trailing four quarters ${cash9m26+q4_25:.1f}m")
print(f"  9M 2026 shares bought back {float(bb['9M2026']['shares_repurchased_m']):.1f}m vs issued for equity comp {float(bb['9M2026']['shares_issued_equity_comp_m']):.1f}m")
print(f"  fully diluted share count for adjusted earnings: Q3 2025 494.2m -> Q3 2026 {shares:.1f}m")

print("\nHistory (year-end price, full-year figures)")
hist = []
g = inp["growth"] / 100
with open(os.path.join(R, "owner_earnings_history.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["year", "price", "adj_eps", "owner_eps_stock_pay_only", "owner_eps", "owner_eps_actual_other_comp", "p_adj", "p_owner", "implied_cost_of_equity_pct"])
    for r in rd("bgc_annual.csv"):
        t = 1 - float(r["adj_posttax_m"]) / float(r["adj_pretax_m"])
        sp = float(r["equity_comp_m"]) - float(r["allocations_m"])
        oe0 = float(r["adj_posttax_m"]) - sp - charity * (1 - ST)
        oe = oe0 - loan_avg - restr_avg * (1 - ST)
        lf = float(oc[r["year"]]["loan_forgiveness_excluded_m"]) - (142.9 if r["year"] == "2021" else 0)
        oea = oe0 - lf - (float(oc[r["year"]]["other_comp_charges_m"]) - float(oc[r["year"]]["insurance_sale_related_m"]) - lf) * (1 - ST)
        sh = float(r["fd_shares_adj_m"]); p = float(r["price_year_end"])
        ae_eps = float(r["adj_posttax_m"]) / sh; oe_eps = oe / sh
        ic = oe_eps / p + g
        hist.append(ic)
        w.writerow([r["year"], p, round(ae_eps, 3), round(oe0/sh, 3), round(oe_eps, 3), round(oea/sh, 3), round(p/ae_eps, 1), round(p/oe_eps, 1), round(100*ic, 2)])
        print(f"  {r['year']}: price ${p:.2f}, adjusted EPS ${ae_eps:.3f}, owner EPS stock pay only ${oe0/sh:.3f}, base ${oe_eps:.3f}, with that year's actual charges ${oea/sh:.3f}, P/owner {p/oe_eps:.1f}x, implied CoE {ic:.2%}")
    w.writerow(["TTM Q3 2026", price, round(ttm["adj_posttax_m"]/shares, 3), round(owner_eps, 3), round(owner_n_eps, 3), round(owner_a/shares, 3), round(price/(ttm['adj_posttax_m']/shares), 1), round(price/owner_n_eps, 1), round(100*(owner_n_eps/price+g), 2)])
print(f"  median implied cost of equity 2020-2025: {statistics.median(hist):.2%}")
with open(os.path.join(R, "owner_eps.txt"), "w") as f:
    f.write(f"{owner_n_eps:.6f}\n{statistics.median(hist):.6f}\n{gaap_like/shares:.6f}\n")
