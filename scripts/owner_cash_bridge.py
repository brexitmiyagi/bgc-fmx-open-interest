# One reconciliation instead of two blended valuations: from owner earnings to owner cash flow, 2023-2025.
# Owner earnings = BGC's adjusted post-tax earnings less stock pay (equity-based comp excluding allocations of
#   partnership income) and the average excluded charges (loan forgiveness, restructuring, Charity Day).
# Owner cash flow = cash from operations less capex, less the cash spent holding the diluted share count flat
#   (buybacks + cash paid for award taxes + change in diluted shares x average price).
# Each line is the gap between what the earnings measure assumes and what the cash flow statement shows. A line that
# has the same sign in all three years is structural; a line that changes sign is timing.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
A = {r["year"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_annual.csv")))}
ST = {r["line"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_statements.csv")))}
I = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "forecast_inputs.csv")))}
rows = {}
for y in ("2023", "2024", "2025"):
    c = "FY" + y; f = lambda l: float(ST[l][c])
    post, pre = float(A[y]["adj_posttax_m"]), float(A[y]["adj_pretax_m"])
    stock = float(A[y]["equity_comp_m"]) - float(A[y]["allocations_m"])
    owner = post - stock - I["loan_forgiveness_avg_m"] - (I["charity_m"] + I["restructuring_avg_m"]) * (1 - I["statutory_tax"])
    capex = f("capex_fixed_assets") + f("capex_software")
    d_sh = float(A[y]["fd_shares_adj_m"]) - float(A[str(int(y) - 1)]["fd_shares_adj_m"])
    hold = f("buybacks") + f("equity_award_redemptions") + d_sh * (float(A[y]["price_year_end"]) + float(A[str(int(y) - 1)]["price_year_end"])) / 2
    owner_cash = f("cfo") - capex - hold
    items = {"stock pay: expense vs cash to hold the count": stock - hold,
             "broker loans: amortization vs net cash lent": (f("employee_loan_amortization") - f("loan_one_off_excluded")) - f("net_cash_lent_to_employees"),
             "tax: adjusted tax vs cash tax paid": (pre - post) - f("cash_taxes_paid"),
             "capex vs depreciation and software amortization": (f("dep_and_amortization") - f("acquired_intangible_amortization")) - capex}
    items["working capital and other (residual)"] = owner_cash - owner - sum(items.values())
    rows[y] = (owner, items, owner_cash)
lab = list(rows["2025"][1].keys())
print(f"{'$m':52s} {'2023':>8s} {'2024':>8s} {'2025':>8s} {'3-yr':>8s}")
print(f"{'Owner earnings':52s} " + " ".join(f"{rows[y][0]:8.1f}" for y in rows) + f" {sum(rows[y][0] for y in rows):8.1f}")
for l in lab:
    v = [rows[y][1][l] for y in rows]
    print(f"  {l:50s} " + " ".join(f"{x:+8.1f}" for x in v) + f" {sum(v):+8.1f}")
print(f"{'Owner cash flow':52s} " + " ".join(f"{rows[y][2]:8.1f}" for y in rows) + f" {sum(rows[y][2] for y in rows):8.1f}")
# Which lines repeat? A line is structural only if it has the same sign in all three years.
print("\nsign test, 2023-2025:")
rep = []
for l in lab:
    v = [rows[y][1][l] for y in rows]
    same = all(x < 0 for x in v) or all(x > 0 for x in v)
    if same: rep.append(l)
    print(f"  {l:50s} {'repeats' if same else 'swings'} ({', '.join(f'{x:+.0f}' for x in v)})")
tax = [rows[y][1][lab[2]] for y in rows]
print(f"the line that repeats is tax: cash tax paid ran above the tax in adjusted earnings by {-tax[0]:.0f}m, {-tax[1]:.0f}m and {-tax[2]:.0f}m")
print(f"stock pay and broker loans swing in sign; over three years they net to {sum(rows[y][1][lab[0]] for y in rows):+.0f}m and {sum(rows[y][1][lab[1]] for y in rows):+.0f}m")
struct = sum(rows[y][0] for y in rows) + sum(tax)
print(f"owner earnings less the repeating tax gap, 2023-2025: ${struct:,.0f}m, against owner earnings of ${sum(rows[y][0] for y in rows):,.0f}m and owner cash flow of ${sum(rows[y][2] for y in rows):,.0f}m")
with open(os.path.join(R, "owner_cash_bridge.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["line", "2023", "2024", "2025"])
    w.writerow(["Owner earnings"] + [round(rows[y][0], 1) for y in rows])
    for l in lab: w.writerow([l] + [round(rows[y][1][l], 1) for y in rows])
    w.writerow(["Owner cash flow"] + [round(rows[y][2], 1) for y in rows])
