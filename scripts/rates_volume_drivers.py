# What is behind CME's record rates volume in 2026? Quarterly, 1Q2021-3Q2026, compare CME
# interest rate futures ADV with: daily swings in the 2-year and 10-year Treasury yields (FRED),
# leveraged funds' short positions in Treasury futures (CFTC, the usual basis-trade proxy) and
# marketable Treasury debt outstanding (Treasury MSPD). Correlations on 23 quarters, so read
# them as direction, not proof.
import os, csv, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
rd = lambda n: {r["quarter"]: r for r in csv.DictReader(open(os.path.join(D, n)))}
C, V, T = rd("cme_adv.csv"), rd("vol_quarterly.csv"), rd("tff_treasury_quarterly.csv")
debt = {}
for r in csv.DictReader(open(os.path.join(D, "marketable_debt_monthly.csv"))):
    y, m = int(r["month_end"][:4]), int(r["month_end"][5:7])
    if m % 3 == 0: debt[f"{m//3}Q{y}"] = float(r["total_marketable_bn"])
Q = sorted([q for q in C if q in V and q in T and q in debt], key=lambda s: (s[2:], s[0]))
adv = np.array([float(C[q]["cme_rates_adv_k"]) for q in Q])
X = {"2y yield daily swing (bp)": [float(V[q]["ust2y_daily_vol_bp"]) for q in Q],
     "10y yield daily swing (bp)": [float(V[q]["ust10y_daily_vol_bp"]) for q in Q],
     "leveraged funds' Treasury futures shorts": [float(T[q]["lev_short_k"]) for q in Q],
     "marketable Treasury debt ($bn)": [debt[q] for q in Q]}
print(f"{len(Q)} quarters, {Q[0]} to {Q[-1]}")
for k, v in X.items():
    print(f"  corr(CME rates ADV, {k}) = {np.corrcoef(adv, v)[0,1]:+.2f}")
# 2026 vs 2022: the comparison in the piece
def avg(qs, f): return sum(f(q) for q in qs) / len(qs)
for lab, qs in [("2022", ["1Q2022", "2Q2022", "3Q2022", "4Q2022"]), ("2025", ["1Q2025", "2Q2025", "3Q2025", "4Q2025"]), ("2026 Q1-Q3", ["1Q2026", "2Q2026", "3Q2026"])]:
    print(f"{lab}: CME rates ADV {avg(qs, lambda q: float(C[q]['cme_rates_adv_k'])):,.0f}k, 10y swing {avg(qs, lambda q: float(V[q]['ust10y_daily_vol_bp'])):.1f}bp, 2y swing {avg(qs, lambda q: float(V[q]['ust2y_daily_vol_bp'])):.1f}bp, lev shorts {avg(qs, lambda q: float(T[q]['lev_short_k'])):,.0f}k, marketable debt ${avg(qs, lambda q: debt[q]):,.0f}bn")
print(f"leveraged funds' Treasury futures shorts: peak {max(T, key=lambda q: float(T[q]['lev_short_k']))} {max(float(T[q]['lev_short_k']) for q in T):,.0f}k; 3Q2026 {float(T['3Q2026']['lev_short_k']):,.0f}k")

# Volume per trillion dollars of marketable debt, and what 2027 looks like if that ratio goes
# back to its 2025 level while the debt keeps growing at its latest 12-month pace.
ratio = {}
for lab, qs in [("2022", ["1Q2022","2Q2022","3Q2022","4Q2022"]), ("2023", ["1Q2023","2Q2023","3Q2023","4Q2023"]), ("2024", ["1Q2024","2Q2024","3Q2024","4Q2024"]), ("2025", ["1Q2025","2Q2025","3Q2025","4Q2025"]), ("2026 Q1-Q3", ["1Q2026","2Q2026","3Q2026"])]:
    ratio[lab] = avg(qs, lambda q: float(C[q]["cme_rates_adv_k"]) / (debt[q] / 1000))
    print(f"{lab}: CME rates ADV per $1tn of marketable debt {ratio[lab]:,.0f}k")
months = sorted(csv.DictReader(open(os.path.join(D, "marketable_debt_monthly.csv"))), key=lambda r: r["month_end"])
last, yr_ago = float(months[-1]["total_marketable_bn"]), float(months[-13]["total_marketable_bn"])
g_debt = last / yr_ago - 1
debt27 = last * (1 + g_debt)
print(f"marketable debt {months[-1]['month_end']} ${last:,.0f}bn, up {g_debt:.1%} in 12 months; a year on at that pace ${debt27:,.0f}bn")
adv23_25 = avg([q for q in Q if q[2:] in ("2023", "2024", "2025")], lambda q: float(C[q]["cme_rates_adv_k"]))
print(f"2027 CME rates ADV if the ratio returns to 2025's: {ratio['2025']*debt27/1000:,.0f}k; at 2023's ratio {ratio['2023']*debt27/1000:,.0f}k; vs 2026 Q1-Q3 {avg(['1Q2026','2Q2026','3Q2026'], lambda q: float(C[q]['cme_rates_adv_k'])):,.0f}k and the 2023-25 average {adv23_25:,.0f}k used in my bear case")
