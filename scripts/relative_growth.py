# Relative growth, not market share. BGC's growth by product line against TP ICAP's (constant currency)
# and against CME futures volume as one outside measure of activity. Caveats: TP ICAP leans London and
# BGC leans US; BGC's 2025 figures are in reported dollars (BGC gave no constant-currency figures for 2025);
# Tradition and the rest of the market are missing; CME is listed futures, not the OTC markets brokers
# serve. So "grew faster than activity" is the most this supports. It is not a share number.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
T = list(csv.DictReader(open(os.path.join(R, "relative_growth_tracker.csv"))))
A = {r["line"]: float(r["adv_2025_k"]) / float(r["adv_2024_k"]) - 1 for r in csv.DictReader(open(os.path.join(D, "cme_adv_annual_2024_2025.csv")))}
C = {r["quarter"]: r for r in csv.DictReader(open(os.path.join(D, "cme_adv.csv")))}
col = {"rates": "cme_rates_adv_k", "equities": "cme_equity_adv_k", "fx": "cme_fx_adv_k", "energy": "cme_energy_adv_k"}
h1 = {k: sum(float(C[q][c]) for q in ("1Q2026", "2Q2026")) / sum(float(C[q][c]) for q in ("1Q2025", "2Q2025")) - 1 for k, c in col.items()}
key = {"Rates": "rates", "FX & Money Markets": "fx", "Equities": "equities", "Energy & Commodities": "energy"}
print("line, period: BGC growth / TP ICAP growth / CME volume growth -> BGC minus TP ICAP, BGC minus CME")
for r in T:
    k = key.get(r["line"]); 
    if not k: 
        print(f"  {r['line']}, {r['period']}: BGC {float(r['bgc_growth_pct']):+.1f}% / TP ICAP {float(r['tp_icap_cc_growth_pct']):+.1f}% (no CME line)"); continue
    cme = 100 * (A[k] if r["period"] == "FY2025" else h1[k])
    b, t = float(r["bgc_growth_pct"]), float(r["tp_icap_cc_growth_pct"])
    print(f"  {r['line']}, {r['period']}: BGC {b:+.1f}% / TP ICAP {t:+.1f}% / CME {cme:+.1f}% -> {b - t:+.1f} pts, {b - cme:+.1f} pts")
print("BGC outgrew CME volume in every line CME measures, in both periods; it outgrew TP ICAP in rates, FX and energy, and lagged it in credit")
print("(both periods) and equities (H1 2026). TP ICAP credits its credit growth to the Vantage acquisition and its RealQ launch.")
