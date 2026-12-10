# The valuation and the rating, in one place.
# Value: the earnings distribution (history_distribution.py), per share after the already-expensed awards outside
# the share count (dilution_adjustment.py). Cash is not blended in: owner_cash_bridge.py reconciles earnings to cash.
# Rating rule, set before the numbers: BUY if the probability that value exceeds the price is above 65%, SELL if
# below 35%, HOLD in between. robustness_energy.py shows whether the label survives the acquired-revenue guess.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
DS = {r["metric"]: r["value"] for r in csv.DictReader(open(os.path.join(R, "distribution_summary.csv")))}
RB = list(csv.DictReader(open(os.path.join(R, "robustness_energy.csv")))) if os.path.exists(os.path.join(R, "robustness_energy.csv")) else []
V = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "inputs.csv")))}
price = V["bgc_price"]
ev, p10, p50, p90, pa = (float(DS[k]) for k in ("expected_value", "p10", "median", "p90", "p_above_price"))
print(f"value per share: expected ${ev:.2f} ({ev / price - 1:+.1%}), median ${p50:.2f}, 10th-90th percentile ${p10:.2f}-${p90:.2f}")
print(f"probability value exceeds ${price:.2f}: {pa:.0%} -> {DS['rating']} (SELL below 35%, BUY above 65%)")
print(f"12-month target (expected value + a year's cost of equity - dividend): ${float(DS['target_12m']):.2f}")
if RB:
    ps = [float(r["p_above_price"]) for r in RB]; labs = sorted({r["rating"] for r in RB})
    print(f"across the acquired-revenue assumptions: probability {min(ps):.0%}-{max(ps):.0%}, ratings {', '.join(labs)}")
    if len(labs) > 1: print("the label is not robust to that assumption: it sits on the HOLD/SELL line")
with open(os.path.join(R, "valuation_summary.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["metric", "value"])
    for k in ("expected_value", "median", "p10", "p90", "p_above_price", "target_12m", "rating"): w.writerow([k, DS[k]])
