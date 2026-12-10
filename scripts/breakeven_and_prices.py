# 1) What FMX would need to trade, at what price, just to stop losing money.
# 2) How FMX's settlement prices compare with CME's on the five days CME still shows.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")
inp = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "inputs.csv")))}
rpc = inp["cme_ir_revenue_q3_m"] * 1e6 / (inp["cme_ir_adv_q3_k"] * 1000 * inp["q3_2026_trading_days"])
cme_adv = inp["cme_ir_adv_q3_k"] * 1000
now_adv = 128977  # FMX Oct-Nov 2026, from fmx_period_volume.csv
print(f"CME revenue per rate contract ${rpc:.3f}; CME interest rate ADV Q3 {cme_adv:,.0f}; FMX ADV Oct-Nov {now_adv:,} ({now_adv/cme_adv:.2%} of CME)")
for label, loss in [("Q3 2026 run-rate loss ($7.0m x 4)", 7.04 * 4), ("12-month implied loss", 42.24)]:
    for pname, price in [("CME's full price", rpc), ("half CME's price", rpc / 2)]:
        adv = loss * 1e6 / (price * 252)
        print(f"{label} ${loss:.1f}m at {pname} ${price:.3f}: {adv:,.0f} contracts a day = {adv/now_adv:.1f}x today's FMX volume = {adv/cme_adv:.1%} of CME's rates volume")
print("For reference: Eurex US peaked at about 5% (DOJ 2008); ELX hit 4% on one day (Jan 2011).")

# Settlement comparison
cme = {(r["date"], r["product"], r["contract"]): float(r["cme_settle"]) for r in csv.DictReader(open(os.path.join(D, "cme_settlements_dec2026.csv")))}
tick = {"SOFR": 0.0025, "2Y": 1/256, "5Y": 1/128, "10Y": 1/64, "U10": 1/64, "BOND": 1/32, "UB": 1/32}
st = {}
for r in csv.DictReader(open(os.path.join(D, "fmx_settlements_dec2026.csv"))):
    k = (r["date"], r["product"], r["contract"])
    if k not in cme: continue
    traded = int(r["volume"]) > 0; disc = r["flag"] == "d"
    g = ("SOFR" if r["product"] == "SOFR" else "Treasury") + (" traded" if traded else " untraded") + (", discretion" if disc else ", own")
    diff = (float(r["fmx_settle"]) - cme[k]) / tick[r["product"]]
    s = st.setdefault(g, [0, 0, 0.0]); s[0] += 1; s[1] += abs(diff) < 1e-6; s[2] = max(s[2], abs(diff))
for g, (n, eq, mx) in sorted(st.items()):
    print(f"{g}: {eq} of {n} FMX settlements identical to CME's, biggest gap {mx:.0f} tick(s)")
