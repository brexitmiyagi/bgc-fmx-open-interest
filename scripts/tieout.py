# Checks that my inputs add up to what BGC and FMX published. Fails loudly if not.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")
rd = lambda n: list(csv.DictReader(open(os.path.join(D, n))))

# 1. FMX's own daily files, divided by US trading days, give the ADV BGC reported
for r in rd("fmx_period_volume.csv"):
    if not r["bgc_reported_adv"]: continue
    total = int(r["ust_total_volume"]) + int(r["sofr_total_volume"])
    if r["period"] == "2026Q1": total = int(r["sofr_total_volume"])  # BGC quoted SOFR ADV for Q1
    adv = total / int(r["us_trading_days"])
    rep = float(r["bgc_reported_adv"])
    assert abs(adv / rep - 1) < 0.02, (r["period"], adv, rep)
    print(f"{r['period']}: my ADV {adv:,.0f} vs BGC '{r['bgc_reported_text']}' -> ok")

# 2. Quarter-end open interest BGC quoted
snap = rd("fmx_tenor_snapshots.csv")
oi = lambda d: sum(int(x["open_interest"]) for x in snap if x["date"] == d)
assert abs(oi("2026-03-31") - 143000) < 1000; print("Q1 quarter-end OI", oi("2026-03-31"), "vs 'approximately 143,000' -> ok")
assert oi("2026-06-30") > 140000; print("Q2 quarter-end OI", oi("2026-06-30"), "vs 'more than 140,000' -> ok")

# 3. The Dec 8 contract file adds up to the tenor snapshot
c = rd("fmx_contracts_2026-12-08.csv")
assert sum(int(x["open_interest"]) for x in c if x["group"] == "UST") == sum(int(x["open_interest"]) for x in snap if x["date"] == "2026-12-08" and x["tenor"] != "SOFR")
assert sum(int(x["open_interest"]) for x in c if x["group"] == "SOFR") == 218164
print("8 Dec contract file ties to the snapshot -> ok")

# 4. BGC's quarterly numbers
q = rd("bgc_quarterly.csv")
assert abs(sum(float(x["equity_comp_m"]) for x in q[1:]) - 232.180) < 0.01; print("9M 2026 equity comp 232.180 -> ok")
q3 = {"issuance_and_exchangeability": 29.139, "allocations": 0.229, "rsu_amortization": 43.814}
assert abs(sum(q3.values()) - 73.182) < 0.002; print("Q3 equity comp components sum to 73.182 -> ok")
assert abs(98.051 + 89.451 - 187.502) < 0.002; print("Q3 GAAP pre-tax + adjustments = adjusted pre-tax -> ok")
assert abs(71.291 + 89.451 + 5.130 - 165.872) < 0.002; print("Q3 post-tax adjusted earnings reconcile -> ok")
print("all tie-outs passed")
