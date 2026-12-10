# Downside from history. 2022 was the last year BGC's brokerage revenue fell (-2.6%, segment_model.py).
# Sharper in-year falls have happened (rates revenue $167.2m in Q1 2020 to $119.3m in Q3), so -10% and -15% too. Applied to 2026E,
# with stock pay held where it is, since it doesn't fall with volume.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
I = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "forecast_inputs.csv")))}
V = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "inputs.csv")))}
B = {r["quarter"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_segments_q.csv")))}
a0, a1 = [float(x) for x in open(os.path.join(R, "operating_leverage.txt")).read().split()]
t_ae, t_st, sh = I["ae_tax_rate"], I["statutory_tax"], I["shares_m"]
rev26 = sum(float(B[q]["total_revenue"]) for q in ("1Q2026", "2Q2026", "3Q2026")) + 835  # Q4 at guidance midpoint
def run(lab, rev):
    pt = 4 * a0 + a1 * rev
    post = (pt - 0.2575 * I["fmx_ae_loss_m"]) * (1 - t_ae)
    owner = post - I["stock_pay_2027_m"] - I["loan_forgiveness_avg_m"] - (I["charity_m"] + I["restructuring_avg_m"]) * (1 - t_st)
    print(f"  {lab}: revenue ${rev:,.0f}m ({rev / rev26 - 1:+.1%}), pre-tax AE ${pt:,.0f}m, adjusted EPS ${post / sh:.2f}, owner EPS ${owner / sh:.3f}")
    return post / sh, owner / sh
print(f"2026E revenue ${rev26:,.0f}m (nine months actual + Q4 guidance midpoint)")
base_adj, base_own = run("2026E", rev26)
for lab, chg in [("2022 repeat (brokerage -2.6%)", -0.026), ("deeper: revenue -10%", -0.10), ("severe: revenue -15%", -0.15)]:
    adj, own = run(lab, rev26 * (1 + chg))
    print(f"      adjusted EPS {adj / base_adj - 1:+.0%}, owner EPS {own / base_own - 1:+.0%}")
print("stock pay held at $%.0fm; that's why owner earnings fall about twice as fast as adjusted earnings" % I["stock_pay_2027_m"])
