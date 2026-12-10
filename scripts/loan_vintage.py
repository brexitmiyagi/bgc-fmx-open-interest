# The loan book as future pay. Forgivable loans to brokers are paid out in cash now and expensed as they
# are forgiven, so the book is compensation already handed out but not yet in earnings.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
L = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "employee_loans.csv")))}
I = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "forecast_inputs.csv")))}
sh, t_ae = I["shares_m"], I["ae_tax_rate"]
f = lambda p, k: float(L[p][k]) if L[p][k] else None
one_off_2025 = 41.8   # Q4 2025 forgiveness from 'alterations to employee loan arrangements', left out of adjusted earnings
rates = []
for y, prev in (("2023", "2022"), ("2024", "2023"), ("2025", "2024")):
    exp = f(y, "comp_expense_m") - (one_off_2025 if y == "2025" else 0)
    avg = (f(y, "balance_end_m") + f(prev, "balance_end_m")) / 2
    rates.append(exp / avg)
    print(f"{y}: lent ${f(y, 'net_cash_lent_m'):,.0f}m, expensed ${exp:,.0f}m (ex one-off), average book ${avg:,.0f}m -> {exp / avg:.1%} of the book expensed")
exp26 = f("9M2026", "comp_expense_m") * 4 / 3; avg26 = (f("9M2026", "balance_end_m") + f("2025", "balance_end_m")) / 2
rates.append(exp26 / avg26)
print(f"2026 (9M annualized): lent ${f('9M2026', 'net_cash_lent_m') * 4 / 3:,.0f}m, expensed ${exp26:,.0f}m, average book ${avg26:,.0f}m -> {exp26 / avg26:.1%}")
r = sum(rates) / len(rates); book = f("9M2026", "balance_end_m")
print(f"average 2023-2026: {r:.1%} of the book a year (range {min(rates):.1%} to {max(rates):.1%}), i.e. about {1 / r:.1f} years to work through")
print("the rate has moved between years by more than half its level, so the years below are a guide to the order of magnitude, not a forecast")
print(f"book at 30 Sep 2026 ${book:,.1f}m = ${book / sh:.2f} a share of pay already handed out")
yrs = []; b = book
for yr in (2027, 2028, 2029):
    e = b * r; yrs.append(e); b -= e
    print(f"  {yr}: about ${e:,.0f}m of expense from today's book alone, ${e * (1 - t_ae) / sh:.2f} a share after adjusted tax")
print(f"9M 2026: cash lent ${f('9M2026', 'net_cash_lent_m'):,.1f}m vs expensed ${f('9M2026', 'comp_expense_m'):,.1f}m, so ${f('9M2026', 'net_cash_lent_m') - f('9M2026', 'comp_expense_m'):,.1f}m of pay went out in cash ahead of the income statement")
print("That expense is already inside adjusted earnings as it amortizes (only the 2025 one-off was excluded), so owner earnings carry it; what they don't carry is the cash running ahead of it while the book grows.")
