# Volume share vs open interest share. FMX numbers come from FMX's own daily trade reports
# (final versions, published around 10:45am ET the next day). CME numbers come from the CFTC
# COT report (open interest) and CME's own volume disclosures.
import os, csv

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")
R = os.path.join(HERE, "..", "results")
os.makedirs(R, exist_ok=True)

def rows(name):
    return list(csv.DictReader(open(os.path.join(D, name))))

inp = {r["name"]: float(r["value"]) for r in rows("inputs.csv")}
cot = rows("cot_tff.csv")
snap = rows("fmx_tenor_snapshots.csv")
per = {r["period"]: r for r in rows("fmx_period_volume.csv")}

ust_markets = ["CME 2Y", "CME 5Y", "CME 10Y", "CME Ultra 10Y", "CME Bond", "CME Ultra Bond"]
def cme_oi(date, markets):
    return sum(int(r["open_interest_all"]) for r in cot if r["date"] == date and r["market"] in markets)

def fmx_oi(date, ust=True):
    return sum(int(r["open_interest"]) for r in snap if r["date"] == date and ((r["tenor"] != "SOFR") == ust))

# Latest: FMX final report for 8 Dec vs COT for Tuesday 1 Dec (latest published)
fmx_ust_oi = fmx_oi("2026-12-08", True)
fmx_sofr_oi = fmx_oi("2026-12-08", False)
cme_ust_oi = cme_oi("2026-12-01", ust_markets)
cme_sofr_oi = cme_oi("2026-12-01", ["CME SOFR-3M"])
print(f"FMX Treasury futures open interest, 8 Dec 2026: {fmx_ust_oi:,}")
print(f"CME Treasury futures open interest, 1 Dec 2026 (COT): {cme_ust_oi:,}")
print(f"FMX share of Treasury futures OI: {fmx_ust_oi/(fmx_ust_oi+cme_ust_oi):.3%}")
print(f"FMX SOFR OI 8 Dec: {fmx_sofr_oi:,}  CME SOFR-3M OI 1 Dec: {cme_sofr_oi:,}  FMX share: {fmx_sofr_oi/(fmx_sofr_oi+cme_sofr_oi):.2%}")

# September 2026, the month BGC calls a record
sep = per["2026-09"]
days = int(sep["us_trading_days"])
fmx_ust_adv_sep = int(sep["ust_total_volume"]) / days
fmx_sofr_adv_sep = int(sep["sofr_total_volume"]) / days
cme_ust_fut_adv_sep = inp["cme_treasury_fut_adv_sep26_m"] * 1e6
print(f"\nSeptember: FMX Treasury futures ADV {fmx_ust_adv_sep:,.0f} vs CME Treasury futures ADV {cme_ust_fut_adv_sep:,.0f}")
print(f"FMX share of Treasury futures volume, Sep: {fmx_ust_adv_sep/(fmx_ust_adv_sep+cme_ust_fut_adv_sep):.2%}")

# Turnover: how many times a day the whole open interest trades
fmx_ust_oi_sep30 = fmx_oi("2026-09-30", True)
cme_ust_oi_sep29 = cme_oi("2026-09-29", ust_markets)
print(f"FMX Treasury OI 30 Sep: {fmx_ust_oi_sep30:,}  CME Treasury OI 29 Sep (COT): {cme_ust_oi_sep29:,}")
print(f"Daily turnover of open interest, Sep: FMX {fmx_ust_adv_sep/fmx_ust_oi_sep30:.1f}x  CME {cme_ust_fut_adv_sep/cme_ust_oi_sep29:.2f}x")
print(f"FMX share of OI, end Sep: {fmx_ust_oi_sep30/(fmx_ust_oi_sep30+cme_ust_oi_sep29):.3%}")

# Volume share vs OI share, Oct-Nov ADV vs 8 Dec OI (FMX side only; CME Oct-Nov volume not published yet)
octnov = per["2026-10to11"]
print(f"\nFMX Treasury futures ADV Oct-Nov: {int(octnov['ust_total_volume'])/int(octnov['us_trading_days']):,.0f}")
print(f"FMX Treasury volume / OI on 8 Dec: {sum(int(r['volume']) for r in snap if r['date']=='2026-12-08' and r['tenor']!='SOFR'):,} traded vs {fmx_ust_oi:,} held")

# Quarter-end OI path (BGC reported it in Q1 and Q2, not in Q3)
for d in ["2026-03-31", "2026-06-30", "2026-09-30", "2026-11-30", "2026-12-08"]:
    print(f"{d}: FMX total OI {fmx_oi(d, True)+fmx_oi(d, False):,} (Treasury {fmx_oi(d, True):,}, SOFR {fmx_oi(d, False):,})")

with open(os.path.join(R, "volume_vs_oi_share.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["measure", "fmx_share_pct"])
    w.writerow(["Treasury futures, volume (Sep 2026)", round(100*fmx_ust_adv_sep/(fmx_ust_adv_sep+cme_ust_fut_adv_sep), 3)])
    w.writerow(["Treasury futures, open interest (8 Dec vs 1 Dec)", round(100*fmx_ust_oi/(fmx_ust_oi+cme_ust_oi), 3)])
    cme_sofr_adv = inp["cme_sofr_fut_adv_q3_k"] * 1000
    fmx_sofr_adv_q3 = int(per["2026Q3"]["sofr_total_volume"]) / int(per["2026Q3"]["us_trading_days"])
    w.writerow(["SOFR futures, volume (Q3 2026)", round(100*fmx_sofr_adv_q3/(fmx_sofr_adv_q3+cme_sofr_adv), 3)])
    w.writerow(["SOFR futures, open interest (8 Dec vs 1 Dec)", round(100*fmx_sofr_oi/(fmx_sofr_oi+cme_sofr_oi), 3)])
print("\nwrote results/volume_vs_oi_share.csv")
for r in csv.reader(open(os.path.join(R, "volume_vs_oi_share.csv"))): print(r)
