# What FMX's futures volume would bring in if it charged what CME earns per interest rate
# contract. FMX's fee page says it isn't collecting any exchange trading fees.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")
inp = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "inputs.csv")))}
per = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "fmx_period_volume.csv")))}
rpc = inp["cme_ir_revenue_q3_m"] * 1e6 / (inp["cme_ir_adv_q3_k"] * 1000 * inp["q3_2026_trading_days"])
print(f"CME interest rate clearing and transaction fees per contract, Q3 2026: ${rpc:.3f}")
on = per["2026-10to11"]
adv = (int(on["ust_total_volume"]) + int(on["sofr_total_volume"])) / int(on["us_trading_days"])
annual = adv * 252 * rpc / 1e6
print(f"FMX futures ADV Oct-Nov 2026: {adv:,.0f}; at CME's rate that's ${annual:.1f}m a year")
q = list(csv.DictReader(open(os.path.join(D, "bgc_quarterly.csv"))))
rev = sum(float(r["revenue_m"]) for r in q)
print(f"vs BGC trailing revenue ${rev:,.0f}m = {annual/rev:.2%}")
print(f"CME interest rate fees, annualised from Q3: ${inp['cme_ir_revenue_q3_m']*4/1000:.2f}bn; 1% of that ${inp['cme_ir_revenue_q3_m']*4*0.01:.0f}m")
