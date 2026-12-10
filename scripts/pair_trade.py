# The relative call: long TP ICAP, short BGC. Two numbers per firm, both on the same basis:
#   price / 2027 earnings after stock pay (BGC: my probability-weighted comparable EPS excluding FMX;
#     TP ICAP: consensus FY2027 adjusted EPS put on BGC's basis with basis_factor from peer_valuation)
#   owner cash yield: average owner cash flow 2024-2025 (peer_bridge.py) / market value today
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
I = {r["name"]: r["value"] for r in csv.DictReader(open(os.path.join(D, "inputs.csv")))} if os.path.exists(os.path.join(D, "inputs.csv")) else {}
F = {r["company"]: r for r in csv.DictReader(open(os.path.join(D, "peers_forward.csv")))}
PB = {(r["company"], r["year"]): r for r in csv.DictReader(open(os.path.join(R, "peer_bridge.csv")))}
CL = {(r["company"], r["period_end"]): r for r in csv.DictReader(open(os.path.join(D, "peer_claims.csv")))}
txt = open(os.path.join(R, "comparable_eps_exfmx.txt")).read().split()
bgc_px, bgc_eps, fmx = float(txt[0]), float(txt[1]), float(txt[2])
bgc_pe = (bgc_px - fmx) / bgc_eps
t = F["TP ICAP"]; tpi_px = float(t["price"]) / 100; tpi_eps = float(t["eps_2027e"]) / 100 * float(t["basis_factor"])
tpi_pe = tpi_px / tpi_eps
print(f"price / 2027 earnings after stock pay: BGC {bgc_pe:.1f}x (${bgc_px:.2f} less FMX ${fmx:.2f}, over ${bgc_eps:.3f}); TP ICAP {tpi_pe:.1f}x ({t['price']}p over {tpi_eps * 100:.1f}p)")
bgc_mv = bgc_px * 492.2
tpi_mv = tpi_px * float(CL[("TP ICAP", "2026-06-30")]["shares_outstanding_m"])
for c, mv, ccy in (("BGC", bgc_mv, "$"), ("TP ICAP", tpi_mv, "£")):
    own = float(PB[(c, "2024-2025")]["owner_cash_m"]) / 2
    print(f"owner cash yield {c}: {ccy}{own:,.0f}m a year (2024-2025 average) on {ccy}{mv:,.0f}m = {own / mv:.1%}")
print(f"TP ICAP trades at {1 - tpi_pe / bgc_pe:.0%} below BGC on earnings after stock pay")
# The pricing mechanism: on the Street's adjusted EPS BGC looks cheaper than TP ICAP; on earnings after stock pay it's dearer
I2 = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "pair_inputs.csv")))}
st_b = bgc_px / I2["bgc_eps_2027e"]; st_t = float(t["price"]) / I2["tpi_eps_2027e_p"]
print(f"on 2027 consensus adjusted EPS: BGC {st_b:.1f}x vs TP ICAP {st_t:.1f}x (BGC {st_b / st_t - 1:+.0%}); after stock pay: BGC {bgc_pe:.1f}x vs TP ICAP {tpi_pe:.1f}x (BGC {bgc_pe / tpi_pe - 1:+.0%})")
