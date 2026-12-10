# Income statement, cash flow and balance sheet: 2023-2025 and nine months 2026 from the filings,
# then Q4 2026 and 2027 projected from the earnings model. The projection is condensed: working
# capital and broker-dealer balances are held flat (they swing by hundreds of millions with settlement
# timing, e.g. receivables from broker-dealers went from $468m to $1,686m in nine months 2026),
# so read projected cash as cash before working capital.
#
# GAAP bridge: GAAP pre-tax = adjusted pre-tax - equity-based comp - acquired amortization - other
# excluded items. Checked against 2025 below. Cash: equity-based comp is non-cash in the income statement,
# but BGC spends cash settling awards ("redemption and repurchase of equity awards", in financing), so
# that line is projected too.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
rd = lambda n: {r["line"]: r for r in csv.DictReader(open(os.path.join(D, n)))}
ST, BS = rd("bgc_statements.csv"), rd("bgc_balance_sheet.csv")
I = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "forecast_inputs.csv")))}
A = {r["year"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_annual.csv")))}
DS = {r["metric"]: r["value"] for r in csv.DictReader(open(os.path.join(R, "distribution_summary.csv")))}
a0, a1 = [float(x) for x in open(os.path.join(R, "operating_leverage.txt")).read().split()]
f = lambda d, l, c: float(d[l][c]) if d[l][c] else None

# 1. does the GAAP bridge work on 2025?
adj25 = float(A["2025"]["adj_pretax_m"])
other25 = adj25 - f(ST, "equity_based_comp", "FY2025") - f(ST, "acquired_intangible_amortization", "FY2025") - f(ST, "gaap_pretax", "FY2025")
print(f"2025: adjusted pre-tax ${adj25:.1f}m - equity-based comp ${f(ST, 'equity_based_comp', 'FY2025'):.1f}m - acquired amortization "
      f"${f(ST, 'acquired_intangible_amortization', 'FY2025'):.1f}m - other excluded items ${other25:.1f}m = GAAP pre-tax ${f(ST, 'gaap_pretax', 'FY2025'):.1f}m")
print(f"  (other excluded items in 2025 included the $41.8m loan-forgiveness one-off and Charity Day)")
etr = f(ST, "income_tax", "FY2025") / f(ST, "gaap_pretax", "FY2025")

# assumptions for the projection (each one also in the Excel model)
SP = I["stock_pay_2027_m"]                       # equity-based comp line, $m a year
AMORT = 39.0                                     # FY2025 10-K: acquired intangible amortization expected in the next 12 months
OTHER = I["charity_m"] + I["restructuring_avg_m"] + I["loan_forgiveness_avg_m"]
DA_OTHER = f(ST, "dep_and_amortization", "FY2025") - f(ST, "acquired_intangible_amortization", "FY2025")
LEND = (f(ST, "net_cash_lent_to_employees", "FY2025") + f(ST, "net_cash_lent_to_employees", "9M2026") * 4 / 3) / 2
LOAN_AMORT = {"Q4 2026": f(ST, "employee_loan_amortization", "9M2026") / 3, "2027": 95.0}   # loan_vintage.py: ~$95m from today's book
CAPEX = (f(ST, "capex_fixed_assets", "9M2026") + f(ST, "capex_software", "9M2026")) * 4 / 3
REDEEM = f(ST, "equity_award_redemptions", "9M2026") * 4 / 3
BUYBACK = f(ST, "buybacks", "9M2026") * 4 / 3
DIV = 4 * 0.02 * 488.0   # $0.02 a quarter; dividends paid in 2025 were $39.0m
print(f"assumptions a year: equity comp ${SP:.0f}m, acquired amortization ${AMORT:.0f}m, other excluded ${OTHER:.1f}m, GAAP tax rate {etr:.1%} (2025), "
      f"other D&A ${DA_OTHER:.1f}m, net lending ${LEND:.0f}m, capex ${CAPEX:.0f}m, award redemptions ${REDEEM:.0f}m, buybacks ${BUYBACK:.0f}m, dividends ${DIV:.0f}m")

R26 = I["rev_9m_2026_m"] + (I["q4_2026_rev_guide_low_m"] + I["q4_2026_rev_guide_high_m"]) / 2
def period(rev, n_q, label):
    k = n_q / 4
    adj = n_q * a0 + a1 * rev if n_q == 1 else 4 * a0 + a1 * rev
    gp = adj - SP * k - AMORT * k - OTHER * k
    tax = gp * etr; ni = gp - tax
    cfo = ni + SP * k + (DA_OTHER + AMORT) * k + LOAN_AMORT[label] - LEND * k
    fcf = cfo - CAPEX * k
    to_holders = DIV * k + BUYBACK * k + REDEEM * k
    return dict(revenue=rev, adj_pretax=adj, gaap_pretax=gp, tax=tax, net_income=ni, cfo_before_wc=cfo, capex=CAPEX * k, fcf=fcf,
                dividends=DIV * k, buybacks=BUYBACK * k, award_redemptions=REDEEM * k, change_in_cash=fcf - to_holders,
                lending=LEND * k, loan_amort=LOAN_AMORT[label], da=(DA_OTHER + AMORT) * k, amort=AMORT * k, sp=SP * k)
q4 = period(856.0, 1, "Q4 2026")                          # nowcast_q4_2026.py
y27 = period(float(DS["exp_revenue_2027"]), 4, "2027")    # probability-weighted revenue, history_distribution.py

def roll(bs, p):
    nb = dict(bs)
    nb["cash"] += p["change_in_cash"]
    nb["employee_loans"] += p["lending"] - p["loan_amort"]
    nb["fixed_and_software"] += p["capex"] - (p["da"] - p["amort"])
    nb["intangibles"] -= p["amort"]
    nb["equity"] += p["net_income"] + p["sp"] - p["dividends"] - p["buybacks"] - p["award_redemptions"]
    return nb
b0 = dict(cash=f(BS, "cash", "2026-09-30"), employee_loans=f(BS, "employee_loans", "2026-09-30"), fixed_and_software=0.0, intangibles=0.0,
          other_assets=f(BS, "total_assets", "2026-09-30") - f(BS, "cash", "2026-09-30") - f(BS, "employee_loans", "2026-09-30"),
          debt=f(BS, "debt", "2026-09-30"), other_liabilities=f(BS, "total_liabilities", "2026-09-30") - f(BS, "debt", "2026-09-30"),
          equity=f(BS, "equity_incl_nci", "2026-09-30"))
# fixed assets, software and intangibles sit in other_assets at 30 Sep; only their changes are tracked
b1 = roll(b0, q4); b2 = roll(b1, y27)
assets = lambda b: b["cash"] + b["employee_loans"] + b["fixed_and_software"] + b["intangibles"] + b["other_assets"]
for lab, b in (("30 Sep 2026", b0), ("31 Dec 2026E", b1), ("31 Dec 2027E", b2)):
    chk = assets(b) - b["debt"] - b["other_liabilities"] - b["equity"]
    print(f"{lab}: cash ${b['cash']:,.0f}m, employee loans ${b['employee_loans']:,.0f}m, total assets ${assets(b):,.0f}m; debt ${b['debt']:,.0f}m, "
          f"equity incl. NCI ${b['equity']:,.0f}m; balance check {chk:+.1f}")
    assert abs(chk) < 0.5

print("\nhistory vs projection, $m")
hdr = ["FY2023", "FY2024", "FY2025", "9M2026"]
for line in ("revenue", "gaap_pretax", "consolidated_net_income", "cfo", "buybacks", "equity_award_redemptions", "dividends"):
    print(f"  {line:26s} " + "  ".join(f"{f(ST, line, c):8.1f}" for c in hdr))
for lab, p in (("Q4 2026E", q4), ("2027E", y27)):
    print(f"  {lab}: revenue ${p['revenue']:,.0f}m, adjusted pre-tax ${p['adj_pretax']:,.0f}m, GAAP pre-tax ${p['gaap_pretax']:,.0f}m, net income ${p['net_income']:,.0f}m, "
          f"cash from operations before working capital ${p['cfo_before_wc']:,.0f}m, free cash flow ${p['fcf']:,.0f}m; "
          f"dividends ${p['dividends']:.0f}m + buybacks ${p['buybacks']:.0f}m + award redemptions ${p['award_redemptions']:.0f}m; cash change ${p['change_in_cash']:+,.0f}m")

# cash returned vs the share count
mc = I["shares_m"] * 11.77
spent = f(ST, "buybacks", "9M2026") + f(ST, "equity_award_redemptions", "9M2026")
print(f"\n9M 2026: buybacks ${f(ST, 'buybacks', '9M2026'):.1f}m + equity-award redemptions ${f(ST, 'equity_award_redemptions', '9M2026'):.1f}m = ${spent:.1f}m, "
      f"{spent * 4 / 3 / mc:.1%} of market value a year; fully diluted shares 490.4m (Q4 2025) -> 492.2m (Q3 2026)")
debt = f(BS, "debt", "2026-09-30")
print(f"leverage: debt ${debt:,.0f}m = {debt / y27['adj_pretax']:.1f}x 2027E adjusted pre-tax; 2025 interest paid ${f(ST, 'interest_paid', 'FY2025'):.1f}m")
for r in csv.DictReader(open(os.path.join(D, "bgc_debt_2025.csv"))):
    print(f"  {r['instrument']}: ${float(r['amount_m']):,.1f}m, matures {r['maturity']}")
print("  the revolver was extended on 15 May 2026 to 15 May 2030; the first bond maturity is the 8% notes in May 2028")

with open(os.path.join(R, "three_statement_projection.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["line", "Q4 2026E", "2027E"])
    for k in q4: w.writerow([k, round(q4[k], 1), round(y27[k], 1)])
    for k in b1: w.writerow(["bs_" + k, round(b1[k], 1), round(b2[k], 1)])
