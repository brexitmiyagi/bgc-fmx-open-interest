# Who holds the positions, from the CFTC Traders in Financial Futures report.
# Compares the CME Treasury complex, CME SOFR and FMX SOFR on the latest Tuesday,
# and lists the weeks FMX SOFR dropped out of the report (fewer than 20 large traders).
import os, csv, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")
R = os.path.join(HERE, "..", "results")
os.makedirs(R, exist_ok=True)
cot = list(csv.DictReader(open(os.path.join(D, "cot_tff.csv"))))
LATEST = "2026-12-01"
ust = ["CME 2Y", "CME 5Y", "CME 10Y", "CME Ultra 10Y", "CME Bond", "CME Ultra Bond"]

def agg(markets, date):
    rs = [r for r in cot if r["date"] == date and r["market"] in markets]
    s = lambda k: sum(int(r[k]) for r in rs)
    oi = s("open_interest_all")
    out = {"oi": oi, "traders": [int(r["traders_tot_all"]) for r in rs]}
    for side in ["long", "short"]:
        out[side] = {
            "Asset managers": s(f"asset_mgr_positions_{side}") / oi,
            "Leveraged funds": s(f"lev_money_positions_{side}") / oi,
            "Dealers": s(f"dealer_positions_{side}_all") / oi,
            "Other reportable": s(f"other_rept_positions_{side}") / oi,
            "Non-reportable": s(f"nonrept_positions_{side}_all") / oi,
            "Spreading (all reportable groups)": (s("dealer_positions_spread_all") + s("asset_mgr_positions_spread") + s("lev_money_positions_spread") + s("other_rept_positions_spread")) / oi,
        }
        out[side]["Dealers incl. their spreads"] = out[side]["Dealers"] + s("dealer_positions_spread_all") / oi
    out["top4"] = (rs[0]["conc_gross_le_4_tdr_long"], rs[0]["conc_gross_le_4_tdr_short"]) if len(rs) == 1 else None
    return out

table = []
for label, mk in [("CME Treasury futures (6 contracts)", ust), ("CME SOFR-3M", ["CME SOFR-3M"]), ("FMX SOFR-3M", ["FMX SOFR-3M"])]:
    a = agg(mk, LATEST)
    print(f"\n{label}, {LATEST}: OI {a['oi']:,}, traders {a['traders']}, top-4 gross long/short % {a['top4']}")
    for side in ["long", "short"]:
        print("  " + side + ": " + ", ".join(f"{k} {v:.1%}" for k, v in a[side].items()))
        table.append([label, side] + [round(100 * v, 1) for v in a[side].values()])

with open(os.path.join(R, "who_holds_2026-12-01.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["market", "side", "Asset managers", "Leveraged funds", "Dealers", "Other reportable", "Non-reportable", "Spreading", "Dealers incl spreads"])
    w.writerows(table)

# FMX SOFR weeks in the report
weeks = sorted({r["date"] for r in cot if r["market"] == "FMX SOFR-3M"})
print("\nFMX SOFR-3M in the COT report:", len(weeks), "weeks, first", weeks[0], "last", weeks[-1])
d = dt.date.fromisoformat(weeks[0]); missing = []
while d <= dt.date.fromisoformat(weeks[-1]):
    if d.isoformat() not in weeks: missing.append(d.isoformat())
    d += dt.timedelta(7)
print("Tuesdays missing between first and last appearance:", missing)
for r in cot:
    if r["market"] == "FMX SOFR-3M":
        print(r["date"], "OI", r["open_interest_all"], "traders", r["traders_tot_all"], "asset mgr long", r["asset_mgr_positions_long"], "short", r["asset_mgr_positions_short"])
