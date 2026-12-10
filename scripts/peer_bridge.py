# The same owner-cash bridge for BGC, TP ICAP and Tradition, on one basis, 2024-2025, plus 2026 so far.
# Window: end-2023 to end-2025. It starts after BGC's July 2023 corporate conversion, which swapped partnership units
# into RSUs and makes any earlier BGC share count incomparable.
# For each firm and year:
#   total claims         = shares outstanding (less treasury and employee-trust holdings) + awards granted but not yet
#                          delivered. One measure for all three. TP ICAP's April 2024 exchange of 12.9m cash-settled
#                          awards into equity awards is left in, which counts against TP ICAP.
#   free cash flow       = operating cash after capex and leases (TP ICAP: its FCF measure less lease payments;
#                          Tradition: CFO less capex and leases plus associate dividends; BGC: CFO less capex)
#   cash to hold claims  = buybacks + trust purchases or award-tax cash - option proceeds
#                          + change in total claims x average buyback price
#   owner cash flow      = free cash flow - cash to hold claims
#   total pay            = all compensation, cash and stock, as reported
# Ratios use revenue as the denominator for everyone, so no one's earnings definition decides the answer.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
ST = {r["line"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_statements.csv")))}
RS = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "rsu_activity.csv")))}
BP = {r["period"]: r for r in csv.DictReader(open(os.path.join(D, "buyback_prices.csv")))}
PB = {(r["company"], r["year"]): r for r in csv.DictReader(open(os.path.join(D, "peer_share_bridge.csv")))}
CL = {(r["company"], r["period_end"]): r for r in csv.DictReader(open(os.path.join(D, "peer_claims.csv")))}
PAY = {(r["company"], r["period"]): r for r in csv.DictReader(open(os.path.join(D, "peer_pay.csv")))}
claims = lambda c, d: float(CL[(c, d)]["shares_outstanding_m"]) + float(CL[(c, d)]["unvested_awards_m"] or 0)
cnt = lambda c, d: float(CL[(c, d)]["shares_outstanding_m"])
rows = []
for y in ("2024", "2025"):
    a, b = f"{int(y) - 1}-12-31", f"{y}-12-31"
    f = lambda l: float(ST[l]["FY" + y])
    fcf = f("cfo") - f("capex_fixed_assets") - f("capex_software")
    spend = f("buybacks") + f("equity_award_redemptions")
    px = float(BP[y]["avg_price"]); dcl = claims("BGC", b) - claims("BGC", a)
    rows.append(dict(c="BGC", y=y, fcf=fcf, spend=spend, dcl=dcl, hold=spend + dcl * px,
                     grants=float(RS[y]["granted_k"]) / 1000, base=cnt("BGC", a), cl0=claims("BGC", a), cl1=claims("BGC", b)))
    for c in ("TP ICAP", "Tradition"):
        r = PB[(c, y)]; x = lambda k: float(r[k])
        fcf = x("fcf_base_m") - x("lease_m") - x("capex_m") + x("assoc_div_m")
        spend = x("buyback_m") + x("trust_purchases_m") - x("share_proceeds_m")
        dcl = claims(c, b) - claims(c, a)
        rows.append(dict(c=c, y=y, fcf=fcf, spend=spend, dcl=dcl, hold=spend + dcl * x("avg_price"),
                         grants=x("grants_equity_m"), base=cnt(c, a), cl0=claims(c, a), cl1=claims(c, b)))
for r in rows:
    r["owner"] = r["fcf"] - r["hold"]; p = PAY[(r["c"], r["y"])]
    r["rev"], r["pay"], r["tax"] = float(p["revenue_m"]), float(p["total_pay_m"]), float(p["cash_tax_m"])
print("2024 and 2025, each in its own currency (millions)")
print(f"{'':10s} {'year':5s} {'grants':>7s} {'claims':>7s} {'FCF':>7s} {'spent':>7s} {'hold':>7s} {'owner':>7s} {'pay/rev':>7s} {'tax/rev':>7s} {'owner/rev':>9s}")
for r in rows:
    print(f"{r['c']:10s} {r['y']:5s} {r['grants'] / r['base']:7.1%} {r['cl1'] / r['cl0'] - 1:+7.1%} {r['fcf']:7.1f} {r['spend']:7.1f} {r['hold']:7.1f} {r['owner']:7.1f} {r['pay'] / r['rev']:7.1%} {r['tax'] / r['rev']:7.1%} {r['owner'] / r['rev']:9.1%}")
print("\ntwo years together")
summ = []
for c in ("BGC", "TP ICAP", "Tradition"):
    rr = [r for r in rows if r["c"] == c]
    t = {k: sum(r[k] for r in rr) for k in ("fcf", "spend", "hold", "owner", "rev", "pay", "tax", "grants")}
    g = sum(r["grants"] / r["base"] for r in rr) / 2
    ch = rr[-1]["cl1"] / rr[0]["cl0"] - 1
    summ.append((c, g, ch, t))
    print(f"  {c:10s} grants {g:.1%} a year | total claims {ch:+.1%} | spent {t['spend']:,.0f} = {t['spend'] / t['fcf']:.0%} of FCF | cost to hold claims {t['hold'] / t['fcf']:.0%} of FCF | "
          f"owner cash {t['owner']:,.0f} = {t['owner'] / t['rev']:.1%} of revenue | total pay {t['pay'] / t['rev']:.1%} of revenue | cash tax {t['tax'] / t['rev']:.1%} of revenue")
tpi = [r for r in rows if r["c"] == "TP ICAP"]
ex = (tpi[-1]["cl1"] - 12.913737) / tpi[0]["cl0"] - 1
print(f"  TP ICAP claims excluding the 12.9m awards moved from cash to equity settlement in 2024: {ex:+.1%}")
# 2026 so far. TP ICAP doesn't publish award balances at the half year, so compare shares outstanding for both.
f9 = lambda l: float(ST[l]["9M2026"])
fcf9 = f9("cfo") - f9("capex_fixed_assets") - f9("capex_software"); sp9 = f9("buybacks") + f9("equity_award_redemptions")
d9 = claims("BGC", "2026-09-30") - claims("BGC", "2025-12-31")
own9 = fcf9 - (sp9 + d9 * float(BP["9M2026"]["avg_price"]))
print(f"\n2026 so far")
print(f"  BGC 9M: FCF {fcf9:,.1f}, spent {sp9:,.1f}, total claims {d9:+.1f}m, owner cash {own9:+,.1f} ({own9 / float(PAY[('BGC', '9M2026')]['revenue_m']):+.1%} of revenue); "
      f"shares outstanding {cnt('BGC', '2026-09-30') / cnt('BGC', '2025-12-31') - 1:+.1%}; total pay {float(PAY[('BGC', '9M2026')]['total_pay_m']) / float(PAY[('BGC', '9M2026')]['revenue_m']):.1%} of revenue")
print(f"  TP ICAP H1: spent 81 (buyback 64 + trust 17); shares outstanding {cnt('TP ICAP', '2026-06-30') / cnt('TP ICAP', '2025-12-31') - 1:+.1%} in six months; "
      f"total pay {821 / 1292:.1%} of revenue. Half-year cash flow is seasonal (bonuses, settlement balances), so no H1 owner cash figure.")
with open(os.path.join(R, "peer_bridge.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["company", "year", "grants_pct_of_shares", "total_claims_change", "fcf_m", "share_spend_m", "hold_cost_m", "owner_cash_m", "revenue_m", "total_pay_pct_rev", "cash_tax_pct_rev", "owner_cash_pct_rev"])
    for r in rows:
        w.writerow([r["c"], r["y"], round(r["grants"] / r["base"], 4), round(r["cl1"] / r["cl0"] - 1, 4), round(r["fcf"], 1), round(r["spend"], 1), round(r["hold"], 1), round(r["owner"], 1), r["rev"], round(r["pay"] / r["rev"], 4), round(r["tax"] / r["rev"], 4), round(r["owner"] / r["rev"], 4)])
    for c, g, ch, t in summ:
        w.writerow([c, "2024-2025", round(g, 4), round(ch, 4), round(t["fcf"], 1), round(t["spend"], 1), round(t["hold"], 1), round(t["owner"], 1), round(t["rev"], 1), round(t["pay"] / t["rev"], 4), round(t["tax"] / t["rev"], 4), round(t["owner"] / t["rev"], 4)])
# TP ICAP's 2025: its free cash flow fell to £172m from £346m. Its annual report says about half of the year-on-year
# working-capital swing was settlement balances that reversed immediately after the year end.
print(f"\nTP ICAP 2025 free cash flow £172m vs £346m in 2024; working capital -£125m (settlement balances -£39m, other -£86m) vs +£79m; the company says about half the swing reversed after year-end")
# Pay mix: TP ICAP's revenue includes Parameta (data). Its front-office cost was £83m on £191m of external revenue.
# Parameta's share of employment cost isn't disclosed, so bound it: between half its front-office cost and all of it plus its £15m of management costs.
for lo_hi, par_pay in (("low", 83 * 0.5), ("high", 83 + 15)):
    print(f"TP ICAP pay ratio excluding Parameta ({lo_hi} estimate of Parameta pay £{par_pay:.0f}m): {(1485 - par_pay) / (2353 - 191):.1%} of 2025 revenue (BGC 2025: 67.5%)")
# Awards granted but not yet delivered, on the same basis as the claims table (shares outstanding exclude treasury and trust shares)
print("\nawards granted but not yet delivered, as % of shares outstanding, end-2025")
for c in ("BGC", "TP ICAP", "Tradition"):
    r = CL[(c, "2025-12-31")]
    print(f"  {c:10s} {float(r['unvested_awards_m']):.1f}m on {float(r['shares_outstanding_m']):.1f}m = {float(r['unvested_awards_m']) / float(r['shares_outstanding_m']):.1%}")
