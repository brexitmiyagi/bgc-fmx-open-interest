# Total shareholder yield = dividend yield + net reduction in the share count over a year.
# For BGC the share count is the fully diluted count for adjusted earnings (FY2025 vs FY2024); for the
# peers it's stockanalysis.com's year-on-year change in shares outstanding (basic). Different bases, so
# read the gaps, not the decimals.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
P = {r["company"]: r for r in csv.DictReader(open(os.path.join(D, "peers_shareholder_yield.csv")))}
A = {r["year"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_annual.csv")))}
ST = {r["line"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_statements.csv")))}
bgc_chg = float(A["2025"]["fd_shares_adj_m"]) / float(A["2024"]["fd_shares_adj_m"]) - 1
P["BGC"]["share_count_change_yoy"] = str(bgc_chg)
for n, r in P.items():
    dy = float(r["dividend_per_share"]) / float(r["price"]); nb = -float(r["share_count_change_yoy"])
    print(f"{n:32s} dividend yield {dy:5.1%} + net buyback {nb:+5.1%} = shareholder yield {dy + nb:5.1%}")
mc = 492.213 * 11.77
spent = float(ST["buybacks"]["9M2026"]) + float(ST["equity_award_redemptions"]["9M2026"])
print(f"BGC spent ${spent:.1f}m on buybacks and equity-award redemptions in 9M 2026, {spent * 4 / 3 / mc:.1%} of its market value a year, "
      f"and its fully diluted share count still rose {bgc_chg:+.1%} in 2025. The cash goes to offsetting stock pay, not to shrinking the count.")
