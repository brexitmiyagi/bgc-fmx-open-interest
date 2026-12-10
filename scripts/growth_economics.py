# Is BGC's growth bought? Three tests.
# 1. Relative growth (not market share): BGC's segments against TP ICAP's matching lines, 2025 vs 2024.
# 2. Hiring or productivity: front-office headcount against revenue.
# 3. Recruiting spend: forgivable loans and stock pay, shown next to organic revenue for scale only.
import os, csv
TRACK = []   # the relative-growth tracker, written to results/relative_growth_tracker.csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
B = {r["quarter"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_segments_q.csv")))}
yr = lambda y, s: sum(float(B[f"{q}Q{y}"][s] or 0) for q in range(1, 5))
otc = lambda y: sum(float(B[f"{q}Q{y}"]["otc_revenue_disclosed"] or 0) for q in range(1, 5))

print("1. 2025 vs 2024 growth by product: BGC (US$, reported) vs TP ICAP (constant currency, and reported in GBP)")
for r in csv.DictReader(open(os.path.join(D, "tp_icap_divisions.csv"))):
    s = r["bgc_segment"]; a, b = yr(2024, s), yr(2025, s)
    if s == "ecs": b -= otc(2025)
    tp_cc = float(r["fy2025_gbp_m"]) / float(r["fy2024_constant_ccy_gbp_m"]) - 1
    tp_rep = float(r["fy2025_gbp_m"]) / float(r["fy2024_reported_gbp_m"]) - 1
    TRACK.append(["FY2025", r["line"], round((b / a - 1) * 100, 1), round(tp_cc * 100, 1), round(((b / a - 1) - tp_cc) * 100, 1), "BGC US$ reported" + (" ex OTC" if s == "ecs" else "")])
    print(f"  {r['line']:30s} BGC {b / a - 1:+6.1%}   TP ICAP {tp_cc:+6.1%} cc ({tp_rep:+.1%} reported)   gap {(b / a - 1) - tp_cc:+6.1%}" + ("  (BGC ex OTC Global)" if s == "ecs" else ""))
print("  BGC's growth is in dollars and includes some currency gain; its 2025 constant-currency rates aren't in my data, so read gaps under ~2 points as noise")

print("\n2. Front-office headcount and revenue")
H = {int(r["year_end"]): r for r in csv.DictReader(open(os.path.join(D, "front_office_headcount.csv")))}
A = {r["year"]: r for r in csv.DictReader(open(os.path.join(D, "revenue_annual.csv")))}
rev = {y: float(A[str(y)][[k for k in A[str(y)] if k != "year"][0]]) for y in range(2022, 2026) if str(y) in A}
for y in range(2022, 2026):
    print(f"  {y}: front office {int(H[y]['bgc_front_office']):,}, revenue ${rev[y]:,.0f}m, revenue per head ${rev[y] / int(H[y]['bgc_front_office']) * 1000:,.0f}k")
h22, h24 = int(H[2022]["bgc_front_office"]), int(H[2024]["bgc_front_office"])
print(f"  2022-2024: headcount {h24 / h22 - 1:+.1%}, revenue {rev[2024] / rev[2022] - 1:+.1%}; most of the growth came from more revenue per head, not more heads")
print("  2025: headcount +16.1% 'primarily due to the acquisition of OTC Global'; BGC says revenue per front-office employee rose 16.4% to $1.2m")
print(f"  TP ICAP: brokers {int(H[2024]['tp_icap_brokers_period_end']):,} -> {int(H[2025]['tp_icap_brokers_period_end']):,} ({int(H[2025]['tp_icap_brokers_period_end']) / int(H[2024]['tp_icap_brokers_period_end']) - 1:+.1%}); revenue per broker GBP 752k, +4% cc")

print("\n3. Recruiting spend against organic revenue gained")
L = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "employee_loans.csv")))}
AN = {r["year"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_annual.csv")))}
sp = lambda y: float(AN[str(y)]["equity_comp_m"]) - float(AN[str(y)]["allocations_m"])
org = {2024: rev[2024] - rev[2023] if 2023 in rev else None}
for y in (2023, 2024, 2025):
    if str(y) not in L or not L[str(y)]["net_cash_lent_m"]: continue
    gain = (rev[y] - (otc(y) if y == 2025 else 0)) - rev[y - 1] if (y - 1) in rev else None
    lent = float(L[str(y)]["net_cash_lent_m"])
    g = f"organic revenue gain ${gain:,.0f}m" if gain else "prior-year revenue not in file"
    print(f"  {y}: net cash lent to brokers ${lent:,.0f}m; stock pay ${sp(y):,.0f}m ({sp(y) / rev[y]:.1%} of revenue); {g}")
n26 = sum(float(B[f"{q}Q2026"]["total_revenue"]) for q in (1, 2, 3)) - sum(float(B[f"{q}Q2026"]["otc_revenue_disclosed"] or 120) for q in (1, 2, 3))
n25 = sum(float(B[f"{q}Q2025"]["total_revenue"]) for q in (1, 2, 3)) - sum(float(B[f"{q}Q2025"]["otc_revenue_disclosed"] or 0) for q in (1, 2, 3))
lent26 = float(L["9M2026"]["net_cash_lent_m"])
print(f"  9M 2026: net cash lent ${lent26:,.0f}m vs ${float(L['9M2025']['net_cash_lent_m']):,.0f}m a year earlier; organic revenue gain ${n26 - n25:,.0f}m")
print("  Organic growth here includes market volumes and existing brokers, and nothing in the filings ties revenue to the loans,")
print("  so I don't divide one by the other. The loans are a cost to watch: see loan_vintage.py for what the book will expense.")

print("\n4. Has it carried on in 2026? H1 2026 vs H1 2025, BGC constant currency (from its releases) vs TP ICAP constant currency")
CC = list(csv.DictReader(open(os.path.join(D, "constant_currency_2026.csv"))))
for r in csv.DictReader(open(os.path.join(D, "tp_icap_h1.csv"))):
    s = r["bgc_segment"]
    if s == "ecs":
        h26 = sum(float(B[q]["ecs"]) - (float(B[q]["otc_revenue_disclosed"]) if B[q]["otc_revenue_disclosed"] else 120.0) for q in ("1Q2026", "2Q2026"))
        h25 = sum(float(B[q]["ecs"]) - float(B[q]["otc_revenue_disclosed"] or 0) for q in ("1Q2025", "2Q2025"))
        g = h26 / h25 - 1; lab = "reported, ex OTC Global (Q2 2026 OTC assumed $120m)"
    else:
        rows = [c for c in CC if c["segment"] == s and c["quarter"] in ("1Q2026", "2Q2026")]
        g = sum(float(c["constant_currency_change_pct"]) * float(c["prior_year_revenue_m"]) for c in rows) / sum(float(c["prior_year_revenue_m"]) for c in rows) / 100
        lab = "constant currency"
    tp = float(r["constant_ccy_pct"]) / 100
    TRACK.append(["H1 2026", r["line"], round(g * 100, 1), round(tp * 100, 1), round((g - tp) * 100, 1), "BGC " + lab])
    print(f"  {r['line']:22s} BGC {g:+6.1%} ({lab})   TP ICAP {tp:+6.1%}   gap {g - tp:+6.1%}")

print("\n5. Does the 2025 headcount definition change explain the productivity jump?")
E2 = {int(r["year_end"]): r for r in csv.DictReader(open(os.path.join(D, "total_employees.csv")))}
for y in range(2022, 2026):
    tot, fo = int(E2[y]["total_employees"]), int(E2[y]["front_office"])
    print(f"  {y}: all staff {tot:,}, front office {fo:,} ({fo / tot:.1%} of staff); revenue per employee (all staff) ${rev[y] / tot * 1000:,.0f}k")
print(f"  revenue per employee, all staff: 2024 to 2025 {rev[2025] / int(E2[2025]['total_employees']) / (rev[2024] / int(E2[2024]['total_employees'])) - 1:+.1%}; "
      f"2022 to 2024 {rev[2024] / int(E2[2024]['total_employees']) / (rev[2022] / int(E2[2022]['total_employees'])) - 1:+.1%}")
print("  The total staff count doesn't depend on who is called front office, and the front-office share of staff rose in 2025.")
print("  If technology staff had been moved out of the count, that share would have fallen. So the wording changed; the productivity gain is real.")

with open(os.path.join(HERE, "..", "results", "relative_growth_tracker.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["period", "line", "bgc_growth_pct", "tp_icap_cc_growth_pct", "gap_pts", "bgc_basis"]); w.writerows(TRACK)
