# BGC doesn't report FMX's profit or loss. But the ten FMX partners own 25.75% of it and BGC
# consolidates FMX, so their share of FMX's result runs through "net income (loss)
# attributable to noncontrolling interest in subsidiaries". The only other named piece of that
# line is Cantor's 48% of Tower Bridge, which BGC discloses every quarter. Take that out,
# take out the small leftover that was there before the partners joined (Q1 2024), and
# divide by the partners' share. Assumes FMX's result is split pro rata, which the filings
# don't spell out, so I show a range.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
os.makedirs(R, exist_ok=True)
rows = list(csv.DictReader(open(os.path.join(D, "nci_quarterly.csv"))))
other = {r["quarter"]: float(r["nci_net_income_m"]) - float(r["tower_bridge_cantor_share_m"]) for r in rows}
base = other["2024Q1"]
print(f"leftover NCI before the partners joined (Q1 2024): {base:.3f}m a quarter")
out = []
for q, v in other.items():
    if q == "2024Q1": continue
    fmx = (v - base) / 0.2575
    out.append((q, v, fmx)); print(f"{q}: NCI ex Tower Bridge {v:+.3f}m -> implied FMX result {fmx:+.1f}m")
def span(qs, share=0.2575, use_base=True):
    return sum(other[q] - (base if use_base else 0) for q in qs) / share
ttm = ["2025Q4", "2026Q1", "2026Q2", "2026Q3"]
fy25 = ["2025Q1", "2025Q2", "2025Q3", "2025Q4"]
nine26 = ["2026Q1", "2026Q2", "2026Q3"]
since = [q for q in other if q != "2024Q1"]
print(f"\nFY2025 implied FMX result: {span(fy25):+.1f}m")
print(f"9M 2026: {span(nine26):+.1f}m")
print(f"12 months to Q3 2026: {span(ttm):+.1f}m (central, 25.75%)")
print(f"  range: {span(ttm, 0.3605):+.1f}m if partners already own 36.05% ... {span(ttm, 0.2575, False):+.1f}m if all non-Tower-Bridge NCI is FMX")
print(f"Q2 2024 (from 23 Apr) to Q3 2026, cumulative: {span(since):+.1f}m; partners' share {span(since)*0.2575:+.1f}m")
bgc_share = span(ttm) * 0.7425
print(f"BGC's 74.25% of the trailing loss: {bgc_share:+.1f}m pre-tax; after BGC's 11.1% adjusted tax rate {bgc_share*(1-0.111):+.1f}m = {bgc_share*(1-0.111)/492.213:+.3f} a share")
print("FMX revenue Q3 2026 (BGC release): $30.5m; implied FMX costs in Q3: about", round(30.5 - (other['2026Q3'] - base) / 0.2575, 1), "m")
# Balance sheet cross-check: NCI equity
nci_dec23, contrib, nci_sep26 = 13.073, 171.667, 167.858
tb_since = sum(float(r["tower_bridge_cantor_share_m"]) for r in rows if r["quarter"] != "2024Q1")
print(f"\nNCI equity: {nci_dec23} (Dec 2023) + {contrib} contributed = {nci_dec23+contrib:.1f}; Sep 2026 {nci_sep26} -> change {nci_sep26-nci_dec23-contrib:+.1f}m")
print(f"income-statement path: partners' FMX share {span(since)*0.2575:+.1f} + Tower Bridge {tb_since:+.1f} + leftover {base*len(since):+.1f} = {span(since)*0.2575+tb_since+base*len(since):+.1f}m (before distributions and OCI)")
with open(os.path.join(R, "fmx_implied_quarterly.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["quarter", "nci_ex_tower_bridge_m", "implied_fmx_result_m"])
    for q, v, x in out: w.writerow([q, round(v, 3), round(x, 1)])
