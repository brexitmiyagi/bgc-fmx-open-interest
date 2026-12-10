# Why BGC's cash tax runs above the tax in its adjusted earnings, split into two parts:
#   structural: current tax (owed for the year) above the adjusted tax charge. The adjusted charge, like GAAP tax,
#               books deferred tax benefits: deductions (mainly stock pay and US losses) that only turn into cash
#               if BGC's US entities become taxable. Meanwhile profits are earned and taxed abroad, in cash.
#   timing:     cash tax paid against current tax (payments for earlier years, instalments).
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
T = {r["line"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_tax_detail.csv")))}
A = {r["year"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_annual.csv")))}
v = lambda l, y: float(T[l]["FY" + y])
out = []
print(f"{'$m':44s} {'2023':>8s} {'2024':>8s} {'2025':>8s} {'3-yr':>8s}")
for y in ("2023", "2024", "2025"):
    adj = float(A[y]["adj_pretax_m"]) - float(A[y]["adj_posttax_m"])
    out.append(dict(y=y, adj=adj, cur=v("current_tax", y), defd=v("deferred_tax", y), gaap=v("gaap_tax", y), cash=v("cash_tax_paid", y),
                    dom=v("pretax_domestic", y), fgn=v("pretax_foreign", y), cf=v("current_foreign", y)))
def line(label, f):
    xs = [f(o) for o in out]; print(f"{label:44s} " + " ".join(f"{x:8.1f}" for x in xs) + f" {sum(xs):8.1f}"); return xs
line("tax in adjusted earnings", lambda o: o["adj"])
line("current tax (owed for the year)", lambda o: o["cur"])
line("  of which foreign", lambda o: o["cf"])
line("deferred tax (benefit booked, not cash)", lambda o: o["defd"])
line("cash tax paid", lambda o: o["cash"])
s = line("gap: cash tax over adjusted tax", lambda o: o["cash"] - o["adj"])
st = line("  structural: current tax over adjusted tax", lambda o: o["cur"] - o["adj"])
tm = line("  timing: cash paid over current tax", lambda o: o["cash"] - o["cur"])
line("pre-tax income, US", lambda o: o["dom"])
line("pre-tax income, outside the US", lambda o: o["fgn"])
print(f"\n{sum(st) / sum(s):.0%} of the three-year gap is structural: BGC owed more tax each year than its adjusted earnings charge, "
      f"because profits are made and taxed abroad while US results are losses after stock pay and interest. "
      f"Timing added {sum(tm):+.0f}m, all of it in 2025 ({tm[2]:+.0f}m); in 2023-2024 BGC paid less than it owed in the year.")
print(f"deferred tax asset for employee compensation: ${float(T['dta_employee_comp']['FY2024']):.1f}m (2024) -> ${float(T['dta_employee_comp']['FY2025']):.1f}m (2025); "
      f"loss carryforwards ${float(T['dta_loss_carryforwards']['FY2024']):.1f}m -> ${float(T['dta_loss_carryforwards']['FY2025']):.1f}m")
with open(os.path.join(R, "tax_gap.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["year", "adjusted_tax", "current_tax", "deferred_tax", "cash_tax", "structural_gap", "timing_gap"])
    for o in out: w.writerow([o["y"], round(o["adj"], 1), o["cur"], o["defd"], o["cash"], round(o["cur"] - o["adj"], 1), round(o["cash"] - o["cur"], 1)])
