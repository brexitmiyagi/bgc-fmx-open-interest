import os, csv

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

# Each filing's main document from EDGAR, searched for "HMRC". The counts are in the csv.
rows = list(csv.DictReader(open(os.path.join(DATA, "uk_tax_disclosures.csv"))))
silent = [r for r in rows if int(r["hmrc_mentions"]) == 0]
named = [r for r in rows if int(r["hmrc_mentions"]) > 0]
print("Filings checked:", len(rows))
print("Filings with no mention of HMRC:", len(silent), "from", silent[0]["filed"], "to", silent[-1]["filed"])
print("First filing that names HMRC:", named[0]["form"], named[0]["period"], "filed", named[0]["filed"])
assert len(silent) == 9 and named[0]["filed"] == "2026-08-10"

m = {r["item"]: r["value"] for r in csv.DictReader(open(os.path.join(DATA, "uk_tax_matter.csv")))}
total = float(m["total_accrued_2026_09_30_musd"])
years = 2025 - 2017  # tax years 2017/18 through 2024/25
per_year = total / years
shares = 492.2  # fully diluted shares for adjusted earnings, millions
print(f"Accrued ${total}m over {years} tax years = ${per_year:.1f}m a year, about {per_year/shares*100:.1f} cents a share pre-tax")
print(f"Reserve before the Q2 2026 addition: ${total - float(m['added_reserve_q2_2026_musd']):.1f}m")
