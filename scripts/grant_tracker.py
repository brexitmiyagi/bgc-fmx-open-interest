# Quarterly scorecard for the treadmill. Add a row to data/rsu_activity.csv and data/share_bridge.csv after each
# 10-Q or 10-K and rerun. It scores the latest period against the thresholds set in the article:
#   grants at 5% of the count or more with total claims flat or higher -> the treadmill is running
#   grants at 3% or less with total claims falling -> it is slowing
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
RS = list(csv.DictReader(open(os.path.join(D, "rsu_activity.csv"))))
SB = list(csv.DictReader(open(os.path.join(D, "share_bridge.csv"))))
claims = lambda r: (float(r["class_a_outstanding_k"]) + float(r["class_b_outstanding_k"])) / 1000 + float(r["participating_rsus_m"]) + float(r["excluded_unvested_m"])
counted = lambda r: (float(r["class_a_outstanding_k"]) + float(r["class_b_outstanding_k"])) / 1000 + float(r["participating_rsus_m"])
last = RS[-1]; yrs = 0.75 if last["period"].startswith("9M") else 0.5 if last["period"].startswith("6M") else 0.25 if last["period"].startswith("3M") else 1
ye = [r for r in SB if r["period_end"].endswith("12-31")][-1]; now = SB[-1]
pace = float(last["granted_k"]) / 1000 / counted(ye) / yrs
dcl = claims(now) - claims(ye)
state = "RUNNING" if round(pace, 3) >= 0.05 and dcl > -1 else "SLOWING" if pace <= 0.03 and dcl <= -1 else "IN BETWEEN"  # claims within 1m count as flat
print(f"{last['period']}: grants {float(last['granted_k']) / 1000:.1f}m = {pace:.1%} of the count a year; total claims {claims(ye):.1f}m -> {claims(now):.1f}m ({dcl:+.1f}m) since {ye['period_end']}: {state}")
with open(os.path.join(R, "grant_tracker.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["period_end", "grant_pace", "claims_change_m", "state"]); w.writerow([now["period_end"], round(pace, 4), round(dcl, 1), state])
