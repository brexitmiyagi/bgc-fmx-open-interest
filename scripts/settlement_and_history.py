# Two smaller checks. How often FMX had to set a settlement price by discretion (its
# reports flag those with a "d"), and what CME earns per interest rate contract now vs a
# year ago, the price an entrant would have to undercut.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")
rd = lambda n: list(csv.DictReader(open(os.path.join(D, n))))
for r in rd("fmx_settlement_flags_2026.csv"):
    a, b = int(r["traded_contract_days"]), int(r["traded_flagged_d"])
    print(f"{r['group']} 2026: {b} of {a} contract-days with trades settled by discretion ({b/a:.0%}); "
          f"{r['untraded_flagged_d']} of {r['untraded_contract_days']} untraded contract-days too")
for r in rd("fmx_vs_cftc_open_interest.csv"):
    assert r["fmx_final_report_sofr_oi"] == r["cftc_cot_fmx_sofr_oi"]
print("FMX final-report SOFR open interest equals the CFTC's number on all", len(rd("fmx_vs_cftc_open_interest.csv")), "dates checked")
inp = {r["name"]: float(r["value"]) for r in rd("inputs.csv")}
r25 = inp["cme_ir_revenue_q3_2025_m"] * 1e6 / (inp["cme_ir_adv_q3_2025_k"] * 1000 * inp["q3_2025_trading_days"])
r26 = inp["cme_ir_revenue_q3_m"] * 1e6 / (inp["cme_ir_adv_q3_k"] * 1000 * inp["q3_2026_trading_days"])
print(f"CME interest rate fees per contract: Q3 2025 ${r25:.3f}, Q3 2026 ${r26:.3f} ({r26/r25-1:+.1%})")
