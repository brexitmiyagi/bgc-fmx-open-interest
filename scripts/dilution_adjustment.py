# Awards granted but not yet earned sit outside the share count used for adjusted EPS. The part of their value
# already expensed will arrive as shares with no expense left to deduct from future owner earnings, so dividing
# value by today's count overstates value per share. The part not yet expensed is covered by the stock pay I deduct.
#   non-participating RSUs = all unvested RSUs - the dividend-eligible ones already in the count
#   already expensed       = 1 - unrecognised expense / grant-date value of the unvested balance
#   expected to vest       = 1 - forfeitures at the historical rate (gross_dilution.py) over the remaining vesting
# Contingent acquisition and separation shares (the rest of the 63.5m excluded) are left out.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
V = {r["item"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "rsu_unvested_2026q3.csv")))}
ff = os.path.join(R, "forfeiture_rate.txt"); fr = float(open(ff).read()) if os.path.exists(ff) else 0.019
expensed = 1 - V["unrecognised_rsu_expense_m"] / V["grant_date_fair_value_m"]
nonpart = V["unvested_rsus_m"] - V["dividend_eligible_rsus_m"]
vest = (1 - fr) ** V["weighted_average_vesting_years"]
extra = nonpart * expensed * vest
base = V["adjusted_eps_share_count_m"]; factor = base / (base + extra)
print(f"unvested RSUs {V['unvested_rsus_m']:.1f}m, of which {V['dividend_eligible_rsus_m']:.1f}m dividend-eligible (in the count) -> {nonpart:.1f}m outside it")
print(f"already expensed: 1 - ${V['unrecognised_rsu_expense_m']:.1f}m / ${V['grant_date_fair_value_m']:.1f}m = {expensed:.0%}")
print(f"expected to vest: forfeitures at {fr:.1%} a year over {V['weighted_average_vesting_years']} years -> {vest:.1%}")
print(f"shares already paid for but not counted: {nonpart:.1f}m x {expensed:.0%} x {vest:.1%} = {extra:.1f}m")
print(f"share count for valuation {base:.1f}m + {extra:.1f}m = {base + extra:.1f}m; value per share x {factor:.3f} ({factor - 1:+.1%})")
with open(os.path.join(R, "dilution_factor.txt"), "w") as fh: fh.write(f"{factor}\n")
