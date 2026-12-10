# How much the answer depends on the out-of-sample drift. Reruns segment_model.py -> forecast_and_scenarios.py
# -> peer_valuation.py -> history_distribution.py with each setting, then restores the default run.
# Drift choices: last two quarters ex currency (default, 9.3%), last four ex currency (10.2%), all seven ex
# currency (10.6%), all seven with currency (11.1%), none.
import os, subprocess, sys, csv
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..", "results")
def run(drift=None):
    env = dict(os.environ)
    if drift is not None: env["BGC_DRIFT"] = str(drift)
    for s in ("segment_model.py", "forecast_and_scenarios.py", "scenario_history.py", "peer_valuation.py", "history_distribution.py"):
        subprocess.run([sys.executable, os.path.join(HERE, s)], env=env, capture_output=True, check=True)
    return {r["metric"]: r["value"] for r in csv.DictReader(open(os.path.join(R, "distribution_summary.csv")))}
print("drift -> expected value, 12-month target, rating (history distribution)")
for d, lab in ((0.0, "none"), (0.0928, "last two ex currency (used)"), (0.102, "last four ex currency"), (0.106, "all seven ex currency"), (0.1111, "all seven with currency")):
    s = run(d)
    print(f"  {d:5.1%} {lab:28s} expected value ${float(s['expected_value']):.2f}, target ${float(s['target_12m']):.2f}, {s['rating']}")
s = run(None)
print(f"default rerun: expected value ${float(s['expected_value']):.2f}, {s['rating']}")
