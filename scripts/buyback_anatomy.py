# Three questions about BGC's buyback:
# 1. What are the "other issuances of BGC Class A common stock" (9-10m shares a year, not described in the filings)?
#    The statement of changes in equity books share issuance for pay in one line, "equity-based compensation, N shares".
#    If RSU vesting + other issuances + contingent shares to departed staff add up to that line, the other issuances are pay.
# 2. Who sold the shares BGC bought? Related-party purchases are disclosed in the related party note.
# 3. How much does a higher share price raise the yearly cash needed to hold total claims flat?
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
RF = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_class_a_rollforward.csv")))}
RS = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "rsu_activity.csv")))}
BP = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "buyback_prices.csv")))}
IN = list(csv.DictReader(open(os.path.join(D, "insider_sales_to_bgc.csv"))))
ST = {r["line"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_statements.csv")))}
k = lambda p, c: float(RF[p][c]) / 1000
print("1. other issuances")
for p in ("2024", "2025", "9M2026"):
    pay = k(p, "rsu_vesting_k") + k(p, "other_issuances_k") + k(p, "contingent_and_redemptions_k")
    eq = float(RF[p]["equity_comp_shares_in_equity_statement"]) / 1e6
    print(f"  {p}: RSU vesting {k(p, 'rsu_vesting_k'):.1f}m + other issuances {k(p, 'other_issuances_k'):.1f}m + contingent/redemptions {k(p, 'contingent_and_redemptions_k'):.1f}m = {pay:.1f}m; "
          f"equity statement books {eq:.1f}m shares as equity-based compensation ({eq - pay:+.1f}m)")
print("  BGC sold no shares under its July 2023 at-the-market agreement (expired Aug 2025), the DRIP issued 0.1-0.3m shares a year and Cantor's Class B count was unchanged at 109.5m.")
print("  The pay lines tie to the equity-statement count within 0.1m in 2026 and within 2-5m in 2024-2025, so the other issuances are mostly, not provably all, pay.")
print("\n2. who sold to BGC")
yr = {"2024": "2024", "2025": "2025", "9M2026": "2026"}
for p, y in yr.items():
    rows = [r for r in IN if r["date"][:4] == y and (p != "9M2026" or r["date"] <= "2026-09-30")]
    sh = sum(float(r["shares"]) for r in rows) / 1e6; usd = sum(float(r["shares"]) * float(r["price"]) for r in rows) / 1e6
    tot_sh, tot_usd = float(BP[p]["shares_repurchased_m"]), float(BP[p]["amount_m"])
    print(f"  {p}: related parties {sh:.2f}m shares, ${usd:.1f}m = {usd / tot_usd:.0%} of buyback dollars ({tot_sh:.1f}m shares, ${tot_usd:.1f}m)")
print("  2025 is Howard Lutnick's divestiture on becoming US Commerce Secretary: 16.45m shares at $9.2082, agreed 16 May 2025 at that day's close,")
print("  under the repurchase authorization, which the board and Audit Committee approved to include purchases from Cantor, executives and employees.")
print("\n3. price sensitivity")
ab = {}
for p, yrs in (("2024", 1), ("2025", 1), ("9M2026", 0.75)):
    net = (float(RS[p]["granted_k"]) - float(RS[p]["forfeited_k"])) / 1000
    ab[p] = (net + k(p, "other_issuances_k") + k(p, "contingent_and_redemptions_k")) / yrs
    print(f"  {p}: shares to absorb {ab[p]:.1f}m a year (net RSU grants {net:.1f}m + other issuances + contingent)")
avg = sum(ab.values()) / 3
fcf25 = float(ST["cfo"]["FY2025"]) - float(ST["capex_fixed_assets"]["FY2025"]) - float(ST["capex_software"]["FY2025"])
px_now = 11.77; px25 = float(BP["2025"]["avg_price"])
print(f"  about {avg:.0f}m shares a year: each $1 on BGC's price adds about ${avg:.0f}m a year to the cash needed to hold claims flat")
print(f"  at ${px_now:.2f} instead of 2025's average buyback price of ${px25:.2f}: +${avg * (px_now - px25):.0f}m a year, {avg * (px_now - px25) / fcf25:.0%} of 2025 free cash flow (${fcf25:.0f}m)")
with open(os.path.join(R, "buyback_anatomy.txt"), "w") as fh:
    fh.write(f"shares_absorbed_per_year {avg:.2f}\nextra_cost_at_{px_now} {avg * (px_now - px25):.1f}\n")
print("  correction: this assumes grants are fixed in shares. grants_in_dollars.py shows they are closer to fixed in dollars,")
print("  so only the ~11m shares a year of other, contingent and acquisition issuance scale with the price (about $11m a year per $1).")
