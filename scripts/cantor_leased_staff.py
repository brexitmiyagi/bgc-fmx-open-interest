# Cantor charges BGC for US admin services, and part of that is pay for Cantor
# employees "deemed leased employees" of BGC. The leased-staff part sits inside
# BGC's compensation line. I wanted to know when it jumped and whether it kept going.
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "..", "data", "cantor_services.csv"))))
yr = {r["period"]: r for r in rows if r["kind"] == "year"}
q = {r["period"]: r for r in rows if r["kind"] == "quarter"}
f = lambda r, k: float(r[k])

prev = None
for y in ["2022", "2023", "2024", "2025"]:
    tot, le = f(yr[y], "charged_by_cantor_m"), f(yr[y], "of_which_leased_employee_comp_m")
    chg = f" ({le / prev - 1:+.0%})" if prev else ""
    print(f"{y}: Cantor charged ${tot:.1f}m, of which leased-employee pay ${le:.1f}m{chg}")
    prev = le

# fourth quarters aren't filed separately; year minus nine months
nine = lambda yy: sum(f(q[f"{i}Q{yy}"], "of_which_leased_employee_comp_m") for i in (1, 2, 3))
q4_24 = f(yr["2024"], "of_which_leased_employee_comp_m") - nine("2024")
q4_25 = f(yr["2025"], "of_which_leased_employee_comp_m") - nine("2025")
print(f"derived 4Q2024 ${q4_24:.1f}m, 4Q2025 ${q4_25:.1f}m (year less nine months)")
for y in ("2024", "2025", "2026"):
    vals = [f(q[f"{i}Q{y}"], "of_which_leased_employee_comp_m") for i in (1, 2, 3)]
    print(f"{y} quarters 1-3: " + ", ".join(f"${v:.1f}m" for v in vals) + f"; nine months ${sum(vals):.1f}m")
step = nine("2025") - nine("2024")
print(f"the step: nine months 2025 vs 2024 +${step:.1f}m, first visible in 1Q2025 (${f(q['1Q2025'], 'of_which_leased_employee_comp_m'):.1f}m vs ${f(q['1Q2024'], 'of_which_leased_employee_comp_m'):.1f}m)")
print(f"nine months 2026 vs 2025: {nine('2026') / nine('2025') - 1:+.1%}, so the jump held but did not grow")
