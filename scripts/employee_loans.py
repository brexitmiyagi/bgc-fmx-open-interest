# BGC lends money to brokers, some of it forgivable over time. The forgiven part is pay.
# Normal amortisation goes through adjusted earnings. In Q4 2025 BGC forgave $41.8m at once and
# left it out of adjusted earnings. The Q4 2021 forgiveness was part of the Insurance sale charges.
# I also scale the book by revenue, because in dollars it grows with the business.
import os, csv

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")
L = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "employee_loans.csv")))}
O = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "other_comp_charges.csv")))}
f = lambda k, c: float(L[k][c])
print("Loan book (loans, forgivable loans and other receivables from employees and partners):")
for k in ["2018", "2019", "2020", "2021", "2022", "2023", "2024", "2025", "9M2026"]:
    print(f"  {k}: ${f(k,'balance_end_m'):.1f}m")
shares = 492.213
rev = {r['year']: float(r['revenue_m']) for r in csv.DictReader(open(os.path.join(D, 'revenue_annual.csv')))}
for k, y in [('2018','2018'),('2019','2019'),('2020','2020'),('2021','2021'),('2022','2022'),('2023','2023'),('2024','2024'),('2025','2025'),('9M2026','TTM Q3 2026')]:
    print(f"  {k}: book as % of revenue {f(k,'balance_end_m')/rev[y]:.1%}")
print(f"  Sep 30 2026 book ${f('9M2026','balance_end_m'):.1f}m = ${f('9M2026','balance_end_m')/shares:.2f} a share; up ${f('9M2026','balance_end_m')-f('2025','balance_end_m'):.1f}m in nine months")
lent_ttm = f("9M2026", "net_cash_lent_m") + f("2025", "net_cash_lent_m") - f("9M2025", "net_cash_lent_m")
exp_ttm = f("9M2026", "comp_expense_m") + f("2025", "comp_expense_m") - f("9M2025", "comp_expense_m")
forg = float(O["2025Q4"]["loan_forgiveness_excluded_m"])
print(f"Trailing four quarters: net cash lent ${lent_ttm:.1f}m; loan comp expense ${exp_ttm:.1f}m, of which ${forg:.1f}m forgiveness left out of adjusted earnings, so ${exp_ttm-forg:.1f}m inside it")
print(f"9M 2026: net cash lent ${f('9M2026','net_cash_lent_m'):.1f}m vs loan comp expense ${f('9M2026','comp_expense_m'):.1f}m")
tot = sum(float(O[y]["loan_forgiveness_excluded_m"]) for y in ["2020", "2021", "2022", "2023", "2024", "2025"])
print(f"Loan forgiveness left out of adjusted earnings 2020-2025: ${tot:.1f}m (Q4 2021 $116.6m + $26.3m, both inside the $168.6m the FY2021 10-K ties to the Insurance sale; 2022 $1.6m; Q4 2025 $41.8m)")
oc = [float(O[y]["other_comp_charges_m"]) for y in ["2020", "2021", "2022", "2023", "2024", "2025"]]
print(f"Other compensation charges left out of adjusted earnings 2020-2025: total ${sum(oc):.1f}m, by year {oc}")
assert abs(exp_ttm - 147.1) < 0.1 and abs(lent_ttm - 136.8) < 0.1
