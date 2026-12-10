# Tracks how much US Treasury repo goes through FICC's cleared services as the SEC clearing mandate phases in
# (cash Treasuries 31 Dec 2026, repo 30 Jun 2027). Data: the Office of Financial Research's public API
# (data.financialresearch.gov), which publishes FICC's DVP and GCF repo volumes, and the NY Fed's SOFR volume.
# Run it each month: it refreshes data/clearing_tracker.csv. Cash Treasury trades aren't in this source; for those
# I add FINRA's TRACE Treasury aggregates by hand when they're published.
import os, csv, json, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
SERIES = {"dvp_tv": ("REPO-DVP_TV_TOT-F", "REPO-DVP_TV_TOT-P"), "gcf_tv": ("REPO-GCF_TV_TOT-F", "REPO-GCF_TV_TOT-P"), "sofr_volume": ("FNYR-SOFR_UV-A", None)}
def fetch(m):
    url = f"https://data.financialresearch.gov/v1/series/timeseries?mnemonic={m}&start_date=2024-01-01"
    with urllib.request.urlopen(url, timeout=60) as r: return dict(json.load(r))
data = {}
try:
    for k, (f_, p_) in SERIES.items():
        data[k] = fetch(p_) if p_ else {}
        data[k].update(fetch(f_))   # final figures replace preliminary ones where both exist
except Exception as e:
    print(f"couldn't reach the OFR API ({e}); using the saved copy"); data = None
path = os.path.join(D, "clearing_tracker.csv")
if data:
    dates = sorted(set(data["dvp_tv"]) & set(data["gcf_tv"]) & set(data["sofr_volume"]))
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["date", "dvp_tv_bn", "gcf_tv_bn", "sofr_volume_bn"])
        for d in dates: w.writerow([d, data["dvp_tv"][d] / 1e9, data["gcf_tv"][d] / 1e9, data["sofr_volume"][d] / 1e9])
rows = list(csv.DictReader(open(path)))
by_m = {}
for r in rows:
    by_m.setdefault(r["date"][:7], []).append((float(r["dvp_tv_bn"]), float(r["gcf_tv_bn"]), float(r["sofr_volume_bn"])))
avg = {m: [sum(x[i] for x in v) / len(v) for i in range(3)] for m, v in by_m.items()}
print("month    FICC DVP repo  FICC GCF repo  SOFR volume   ($bn a day; DVP vs a year earlier)")
for m in sorted(avg)[-14:]:
    y = f"{int(m[:4]) - 1}{m[4:]}"
    ch = f"{avg[m][0] / avg[y][0] - 1:+.0%}" if y in avg else ""
    print(f"{m}   {avg[m][0]:10,.0f}   {avg[m][1]:10,.0f}   {avg[m][2]:10,.0f}   {ch}")
print(f"latest day in the data: {rows[-1]['date']}. Watch DVP volume against SOFR volume through the 30 Jun 2027 repo deadline.")
