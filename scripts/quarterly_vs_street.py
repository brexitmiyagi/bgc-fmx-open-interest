# My quarterly estimates against the Street (Seeking Alpha consensus). Q4 2026 from nowcast_q4_2026.py;
# 2027 quarters spread my probability-weighted year (history_distribution.py) in the Street's own quarterly pattern, so the difference is the
# level, not the seasonality. EPS from the fitted operating leverage and the trailing adjusted tax rate.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
I = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "forecast_inputs.csv")))}
K = {r["quarter"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_consensus_q.csv")))}
S = {r["case"]: r for r in csv.DictReader(open(os.path.join(R, "scenarios_2027.csv")))}
a0, a1 = [float(x) for x in open(os.path.join(R, "operating_leverage.txt")).read().split()]
t_ae, sh = I["ae_tax_rate"], I["shares_m"]
q4 = 856.0  # nowcast_q4_2026.py, model point estimate
eps = lambda rev: (a0 + a1 * rev) * (1 - t_ae) / sh
qs = ["1Q2027", "2Q2027", "3Q2027", "4Q2027"]
st = {q: float(K[q]["rev_consensus_m"]) for q in qs}
DS = {r["metric"]: r["value"] for r in csv.DictReader(open(os.path.join(R, "distribution_summary.csv")))}
base = float(DS["exp_revenue_2027"])
rows = [["4Q2026", q4, eps(q4), float(K["4Q2026"]["rev_consensus_m"]), float(K["4Q2026"]["eps_consensus"])]]
for q in qs:
    r = base * st[q] / sum(st.values()); rows.append([q, r, eps(r), st[q], float(K[q]["eps_consensus"])])
print(f"{'quarter':8s} {'my revenue':>11s} {'Street':>9s} {'diff':>6s} {'my EPS':>7s} {'Street':>7s}")
for q, r, e, sr, se in rows:
    print(f"{q:8s} ${r:9,.0f}m ${sr:7,.0f}m {r / sr - 1:+6.1%}  ${e:5.2f}  ${se:5.3f}")
y = rows[1:]
print(f"{'2027':8s} ${sum(r[1] for r in y):9,.0f}m ${sum(r[3] for r in y):7,.0f}m {sum(r[1] for r in y) / sum(r[3] for r in y) - 1:+6.1%}  ${sum(r[2] for r in y):5.2f}  ${sum(r[4] for r in y):5.3f}")
print("Quarterly EPS here excludes FMX's result, which is about zero in the middle path; the annual case figure in forecast_and_scenarios.py includes it.")
with open(os.path.join(R, "quarterly_vs_street.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["quarter", "my_revenue_m", "my_eps", "street_revenue_m", "street_eps"])
    for q, r, e, sr, se in rows: w.writerow([q, round(r, 1), round(e, 3), round(sr, 1), se])
