# Who sells into BGC's buyback? The authorization explicitly allows purchases from Cantor, partners and
# employees, and the related-party notes list each sale by an officer, director or former CEO.
import os, csv
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
S = list(csv.DictReader(open(os.path.join(D, "insider_sales_to_bgc.csv"))))
T = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "buyback_totals.csv")))}
by = defaultdict(lambda: [0, 0.0])
for r in S:
    y = r["date"][:4]; n = int(r["shares"]); by[y][0] += n; by[y][1] += n * float(r["price"])
for y in sorted(by):
    print(f"{y}: insiders sold BGC {by[y][0] / 1e6:.2f}m shares for ${by[y][1] / 1e6:.1f}m")
l = [r for r in S if r["seller"].startswith("Howard Lutnick")][0]
lv = int(l["shares"]) * float(l["price"]) / 1e6
print(f"2025: total buyback {T['2025']['shares_repurchased_m']}m shares, ${T['2025']['amount_m']}m; Lutnick's sale {int(l['shares']) / 1e6:.2f}m shares, ${lv:.1f}m = "
      f"{int(l['shares']) / 1e6 / float(T['2025']['shares_repurchased_m']):.0%} of shares and {lv / float(T['2025']['amount_m']):.0%} of dollars")
q1 = [r for r in S if r["date"].startswith("2026-01")][0]
print(f"Q1 2026: BGC bought {float(T['1Q2026']['shares_repurchased_m']) * 1e3:,.0f}k shares, all of it Windeatt's {int(q1['shares']):,} at ${q1['price']}")
s26 = sum(int(r["shares"]) for r in S if r["date"] < "2026-10" and r["date"] >= "2026")
print(f"9M 2026: insiders {s26 / 1e6:.2f}m of {T['9M2026']['shares_repurchased_m']}m shares ({s26 / 1e6 / float(T['9M2026']['shares_repurchased_m']):.0%})")
# Was the price fair? It was agreed on 16 May 2025; most of it closed on 19 May (BGC Q3 2026 10-Q).
P = {r["date"]: float(r["close"]) for r in csv.DictReader(open(os.path.join(D, "bgc_closes_may2025.csv")))}
print(f"Lutnick's price $9.2082 vs BGC's close on 16 May 2025 (agreed) ${P['2025-05-16']:.2f} ({9.2082 / P['2025-05-16'] - 1:+.1%}) "
      f"and on 19 May (16.1m shares closed) ${P['2025-05-19']:.2f} ({9.2082 / P['2025-05-19'] - 1:+.1%})")
print("So it was set at the market when agreed; on the day most of it closed BGC was buying below the market.")
