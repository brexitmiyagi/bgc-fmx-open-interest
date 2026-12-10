# Pulls the CFTC Traders in Financial Futures report (futures only) for the CME Treasury
# contracts, CME SOFR and FMX SOFR, from the CFTC's public API. Writes data/cot_tff.csv.
# FMX's Treasury futures aren't in here because the CFTC only publishes a market once
# 20 or more traders hold reportable positions in it.
import os, csv, json, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "cot_tff.csv")

CODES = {
    "042601": "CME 2Y", "044601": "CME 5Y", "043602": "CME 10Y", "043607": "CME Ultra 10Y",
    "020601": "CME Bond", "020604": "CME Ultra Bond", "134741": "CME SOFR-3M", "134FM1": "FMX SOFR-3M",
}
FIELDS = ["report_date_as_yyyy_mm_dd", "cftc_contract_market_code", "market_and_exchange_names",
          "open_interest_all", "traders_tot_all",
          "dealer_positions_long_all", "dealer_positions_short_all",
          "asset_mgr_positions_long", "asset_mgr_positions_short",
          "lev_money_positions_long", "lev_money_positions_short",
          "other_rept_positions_long", "other_rept_positions_short",
          "dealer_positions_spread_all", "asset_mgr_positions_spread", "lev_money_positions_spread", "other_rept_positions_spread",
          "nonrept_positions_long_all", "nonrept_positions_short_all",
          "conc_gross_le_4_tdr_long", "conc_gross_le_4_tdr_short"]

where = "report_date_as_yyyy_mm_dd >= '2025-05-01' AND cftc_contract_market_code in (%s)" % ",".join("'%s'" % c for c in CODES)
q = urllib.parse.urlencode({"$where": where, "$limit": 10000, "$order": "report_date_as_yyyy_mm_dd", "$select": ",".join(FIELDS)})
url = "https://publicreporting.cftc.gov/resource/gpe5-46if.json?" + q
rows = json.load(urllib.request.urlopen(url, timeout=90))
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["date", "market"] + FIELDS[3:])
    for r in rows:
        w.writerow([r["report_date_as_yyyy_mm_dd"][:10], CODES[r["cftc_contract_market_code"]]] + [r.get(k, "") for k in FIELDS[3:]])
print("wrote", len(rows), "rows to", os.path.relpath(OUT, HERE))
