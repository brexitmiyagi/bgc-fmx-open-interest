# Does the rating survive the guess about acquired energy revenue? BGC doesn't disclose what Trident, Open Energy
# Group and Sage brought in. OTC Global was bought for about 0.7x revenue; a richer deal might be 1.5x. So acquired
# revenue per $1 of consideration from 1/0.7 (1.43) to 1/1.5 (0.67), plus no adjustment at all.
import os, subprocess, sys, csv
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..", "results")
def run(env):
    e = {**os.environ, **env}
    subprocess.run([sys.executable, os.path.join(HERE, "share_gain_persistence.py")], env=e, capture_output=True, check=True)
    subprocess.run([sys.executable, os.path.join(HERE, "history_distribution.py")], env=e, capture_output=True, check=True)
    W = {r["path"]: float(r["weight"]) for r in csv.DictReader(open(os.path.join(R, "share_gain_weights.csv")))}
    S = {r["metric"]: r["value"] for r in csv.DictReader(open(os.path.join(R, "distribution_summary.csv")))}
    return W, S
print("price / revenue paid for the energy deals -> share-gain weights, expected value, P(value > price), rating")
rows = []
for lab, env in (("0.7x (revenue = 1.43 x price)", {"BGC_ACQ_REV_PER_DOLLAR": str(1 / 0.7)}),
                 ("1.0x (used)", {"BGC_ACQ_REV_PER_DOLLAR": "1.0"}),
                 ("1.5x (revenue = 0.67 x price)", {"BGC_ACQ_REV_PER_DOLLAR": str(1 / 1.5)}),
                 ("no adjustment (energy as reported)", {"BGC_ENERGY_RAW_WEIGHTS": "1"})):
    if "BGC_ENERGY_RAW_WEIGHTS" in env:
        e = {**os.environ}; e["BGC_ENERGY_RAW"] = "1"
        out = subprocess.run([sys.executable, os.path.join(HERE, "share_gain_persistence.py")], env=e, capture_output=True, text=True).stdout
        line = [x for x in out.splitlines() if x.startswith("share-gain weights from the data")][0]
        p = [float(t.split("%")[0]) / 100 for t in line.split(": ")[1].replace("stop ", "").replace("half ", "").replace("continue ", "").split(", ")[:3]]
        with open(os.path.join(R, "share_gain_weights.csv"), "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["path", "weight"]); [w.writerow([k, v]) for k, v in zip(("stop", "half", "continue"), p)]
        subprocess.run([sys.executable, os.path.join(HERE, "history_distribution.py")], capture_output=True, check=True)
        W = dict(zip(("stop", "half", "continue"), p)); S = {r["metric"]: r["value"] for r in csv.DictReader(open(os.path.join(R, "distribution_summary.csv")))}
    else:
        W, S = run(env)
    print(f"  {lab:36s} {W['stop']:.0%}/{W['half']:.0%}/{W['continue']:.0%}  ${float(S['expected_value']):.2f}  {float(S['p_above_price']):.0%}  {S['rating']}")
    rows.append([lab, W["stop"], W["half"], W["continue"], S["expected_value"], S["p_above_price"], S["rating"]])
run({"BGC_ACQ_REV_PER_DOLLAR": "1.0"})   # restore the default
with open(os.path.join(R, "robustness_energy.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["assumption", "w_stop", "w_half", "w_continue", "expected_value", "p_above_price", "rating"]); w.writerows(rows)
