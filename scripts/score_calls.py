# Pre-registered calls on BGC, with the thresholds set before the data. Fill in "actual" when it's reported
# and run this to score them. Nothing is deleted or edited after the fact; misses stay in.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
for r in csv.DictReader(open(os.path.join(D, "calls_register.csv"))):
    status = "open" if not r["actual"] else (r["result"] or "actual recorded, score by the threshold")
    f = f"mine {r['my_forecast']} vs Street {r['street']}" if r["my_forecast"] else "no point forecast"
    print(f"{r['registered']}  {r['subject']:16s} {r['metric']:34s} {f:28s} rule: {r['threshold']:55s} resolves {r['resolves']}: {status}")
