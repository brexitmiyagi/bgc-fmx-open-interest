# My quarterly estimates against the Street, and revenue by product line: 2025 actual, 2026 (nine months actual plus my
# Q4), 2027 (the segment model's central case scaled to my probability-weighted total of $3,743m).
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
Q = list(csv.DictReader(open(os.path.join(R, "quarterly_vs_street.csv"))))
for r in Q: print(f"  {r['quarter']}: revenue ${float(r['my_revenue_m']):,.0f}m (Street ${float(r['street_revenue_m']):,.0f}m), adjusted EPS ${float(r['my_eps']):.2f} (Street ${float(r['street_eps']):.3f})")
S = {r["quarter"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_segments_q.csv")))}
SF = {r["case"]: r for r in csv.DictReader(open(os.path.join(R, "segment_forecast_2027.csv")))}
cols = [("rates", "Rates"), ("ecs", "Energy & commodities"), ("fx", "FX"), ("credit", "Credit"), ("equities", "Equities"), ("data_network_posttrade", "Data, network & post-trade")]
a25 = {c: sum(float(S[q][c]) for q in ("1Q2025", "2Q2025", "3Q2025", "4Q2025")) for c, _ in cols}
m26 = {c: sum(float(S[q][c]) for q in ("1Q2026", "2Q2026", "3Q2026")) for c, _ in cols}
q4 = float(Q[0]["my_revenue_m"]) / float(S["3Q2026"]["total_revenue"])
e26 = {c: m26[c] + float(S["3Q2026"][c]) * q4 for c, _ in cols}
scale = 3742.9 / float(SF["base"]["total"])
e27 = {c: float(SF["base"][c]) * scale for c, _ in cols}
rows = []
print("\nproduct           2025A   2026E   2027E")
for c, lab in cols:
    rows.append((lab, a25[c], e26[c], e27[c]))
    print(f"  {lab:28s} {a25[c]:7,.0f} {e26[c]:7,.0f} {e27[c]:7,.0f}  ({e26[c] / a25[c] - 1:+.0%}, {e27[c] / e26[c] - 1:+.0%})")
with open(os.path.join(R, "segment_estimates.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["product", "2025A", "2026E", "2027E"]); [w.writerow([l, round(a), round(b), round(c)]) for l, a, b, c in rows]
