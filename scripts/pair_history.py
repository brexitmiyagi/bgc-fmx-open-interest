# The pair as a measured trade: long TP ICAP, short BGC.
#   history: daily adjusted closes 2019-2026 (Yahoo Finance chart API; TP ICAP converted to USD at the same day's
#            GBP/USD), relative return by year, volatility, correlation and worst drawdown of the pair
#   valuation gap through time: year-end P/E on the Street's adjusted EPS for both, and on earnings after stock pay
#            (BGC owner EPS from owner_earnings.py; TP ICAP adjusted EPS x the FY2025 basis factor, held constant)
#   12-month scenarios: carry (dividends received less paid less borrow) + earnings growth gap at constant multiples
#            + BGC's multiple moving toward TP ICAP's (none, half, all)
import os, csv, math
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
P = list(csv.DictReader(open(os.path.join(D, "pair_prices.csv"))))
I = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "pair_inputs.csv")))}
F = {r["company"]: r for r in csv.DictReader(open(os.path.join(D, "peers_forward.csv")))}
OE = {r["year"]: r for r in csv.DictReader(open(os.path.join(R, "owner_earnings_history.csv")))}
for r in P:
    r["b"] = float(r["bgc_adj"]); r["t_usd"] = float(r["tcap_adj_gbp"]) * float(r["gbpusd"]); r["t_gbp"] = float(r["tcap_adj_gbp"])
# daily log return of the pair (long TP ICAP, short BGC)
rel_usd = [math.log(b["t_usd"] / a["t_usd"]) - math.log(b["b"] / a["b"]) for a, b in zip(P, P[1:])]
rel_loc = [math.log(b["t_gbp"] / a["t_gbp"]) - math.log(b["b"] / a["b"]) for a, b in zip(P, P[1:])]
rb = [math.log(b["b"] / a["b"]) for a, b in zip(P, P[1:])]; rt = [math.log(b["t_usd"] / a["t_usd"]) for a, b in zip(P, P[1:])]
sd = lambda x: (sum((v - sum(x) / len(x)) ** 2 for v in x) / (len(x) - 1)) ** 0.5
cov = sum((a - sum(rb) / len(rb)) * (b - sum(rt) / len(rt)) for a, b in zip(rb, rt)) / (len(rb) - 1)
print(f"{P[0]['date']} to {P[-1]['date']}, {len(P)} common trading days")
print(f"annualised volatility: BGC {sd(rb) * 252 ** 0.5:.0%}, TP ICAP in USD {sd(rt) * 252 ** 0.5:.0%}, the pair {sd(rel_usd) * 252 ** 0.5:.0%} in USD, {sd(rel_loc) * 252 ** 0.5:.0%} with sterling hedged")
print(f"correlation of daily returns {cov / (sd(rb) * sd(rt)):.2f}")
recent = [v for v, r in zip(rel_loc, P[1:]) if r["date"] >= "2025-01-01"]
print(f"since January 2025 the pair's volatility (sterling hedged) is {sd(recent) * 252 ** 0.5:.0%}")
# relative total return by calendar year (USD)
yrs = sorted(set(r["date"][:4] for r in P)); out = []
for y in yrs:
    rr = [r for r in P if r["date"][:4] == y]
    prev = [r for r in P if r["date"][:4] < y]
    a = prev[-1] if prev else rr[0]; b = rr[-1]
    tb, tt = b["b"] / a["b"] - 1, b["t_usd"] / a["t_usd"] - 1
    out.append((y, tb, tt, (1 + tt) / (1 + tb) - 1))
    print(f"  {y}: BGC {tb:+.0%}, TP ICAP (USD) {tt:+.0%}, pair {(1 + tt) / (1 + tb) - 1:+.0%}")
cum = P[-1]["t_usd"] / P[0]["t_usd"] / (P[-1]["b"] / P[0]["b"]) - 1
lv = 0; peak = 0; dd = 0
for v in rel_usd:
    lv += v; peak = max(peak, lv); dd = min(dd, lv - peak)
print(f"whole period: pair {cum:+.0%} (BGC {P[-1]['b'] / P[0]['b'] - 1:+.0%}, TP ICAP in USD {P[-1]['t_usd'] / P[0]['t_usd'] - 1:+.0%}); worst drawdown of the pair {math.exp(dd) - 1:.0%}")
# valuation gap at year-ends
print("\nyear-end trailing P/E: Street adjusted basis | after stock pay")
fac = float(F["TP ICAP"]["basis_factor"]); gaps = []
for y in ("2021", "2022", "2023", "2024", "2025"):
    rr = [r for r in P if r["date"][:4] == y][-1]
    bpx, tpx = float(rr["bgc_close"]), float(rr["tcap_close_gbp"]) * 100
    te = I[f"tpi_adj_eps_{y}_p"]
    if y in OE:
        be, bo = float(OE[y]["adj_eps"]), float(OE[y]["owner_eps"])
    else:
        A = {r["year"]: r for r in csv.DictReader(open(os.path.join(D, "bgc_annual.csv")))}
        be = float(A[y]["adj_eps_reported"]); bo = None
    s1 = f"BGC {bpx / be:5.1f}x vs TP ICAP {tpx / te:4.1f}x"
    s2 = f"BGC {bpx / bo:6.1f}x vs TP ICAP {tpx / (te * fac):4.1f}x" if bo else "n/a"
    print(f"  {y}: {s1} | {s2}")
# 12-month scenarios
tpx = float(F["TP ICAP"]["price"]); bpx = float(open(os.path.join(R, "comparable_eps_exfmx.txt")).read().split()[0])
_, ceps, fmx = [float(x) for x in open(os.path.join(R, "comparable_eps_exfmx.txt")).read().split()]
carry = I["tpi_dividend_fy2025_p"] / tpx - I["bgc_dividend_annual"] / bpx - I["bgc_borrow_fee_pct"] / 100
g_t = I["tpi_eps_2027e_p"] / I["tpi_eps_2026e_p"] - 1; g_b = I["bgc_eps_2027e"] / I["bgc_eps_2026e"] - 1
m_b = (bpx - fmx) / ceps; m_t = tpx / (I["tpi_eps_2027e_p"] * fac)
print(f"\n12-month pair scenarios (long TP ICAP, short BGC, equal value, sterling hedged)")
print(f"  carry {carry:+.1%} (TP ICAP yield {I['tpi_dividend_fy2025_p'] / tpx:.1%} - BGC yield {I['bgc_dividend_annual'] / bpx:.1%} - borrow {I['bgc_borrow_fee_pct']:.1f}%)")
print(f"  earnings growth at constant multiples: TP ICAP {g_t:+.1%}, BGC {g_b:+.1%} -> {g_t - g_b:+.1%}")
sc = []
for lab, k in (("BGC's premium widens by half", -0.5), ("no change in the gap", 0.0), ("half the gap closes", 0.5), ("all of it closes", 1.0)):
    m = m_b - k * (m_b - m_t)
    move = (fmx + m * ceps) / bpx - 1
    tot = carry + (g_t - g_b) - move
    sc.append((lab, move, tot))
    print(f"  {lab:30s}: BGC multiple {m:.1f}x, BGC re-rating {move:+.1%} -> pair {tot:+.1%}")
print(f"BGC short: {I['bgc_short_interest_m']:.1f}m shares short ({I['bgc_short_pct_float']:.1f}% of float, {I['bgc_days_to_cover']:.1f} days to cover); borrow {I['bgc_borrow_fee_pct']:.1f}% a year")
print(f"one standard deviation of the pair over a year is {sd(recent) * 252 ** 0.5:.0%} on 2025-2026 data ({sd(rel_loc) * 252 ** 0.5:.0%} since 2019), so even the 'all of it closes' case is about half of one standard deviation")
with open(os.path.join(R, "pair_history.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["year", "bgc_return", "tpi_return_usd", "pair_return"]); [w.writerow([y, round(a, 4), round(b, 4), round(c, 4)]) for y, a, b, c in out]
with open(os.path.join(R, "pair_scenarios.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["scenario", "bgc_rerating", "pair_return"]); [w.writerow([l, round(a, 4), round(b, 4)]) for l, a, b in sc]
# for charting: the pair index, month-ends
with open(os.path.join(R, "pair_index_monthly.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["month", "tp_icap_over_bgc_index"])
    seen = {}
    for r in P: seen[r["date"][:7]] = r
    for m, r in sorted(seen.items()): w.writerow([m, round(100 * (r["t_usd"] / P[0]["t_usd"]) / (r["b"] / P[0]["b"]), 1)])
