# EV/EBITDA and P/E for the three listed interdealer brokers, on the companies' own EBITDA and on EBITDA after stock pay.
# BGC's adjusted EBITDA adds back all equity-based compensation; TP ICAP's and Tradition's include their share-based charge.
# EV = market value + debt (excluding leases) - cash. Brokers hold cash they can't all distribute (regulatory capital,
# settlement), so EV understates what a buyer pays; treat the multiples as relative, not absolute.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
P = list(csv.DictReader(open(os.path.join(D, "peer_ev.csv"))))
_, ceps, fmx = [float(x) for x in open(os.path.join(R, "comparable_eps_exfmx.txt")).read().split()]
F = {r["company"]: r for r in csv.DictReader(open(os.path.join(D, "peers_forward.csv")))}
out = []
for r in P:
    x = lambda k: float(r[k])
    mv = x("price") * x("shares_m"); ev = mv + x("debt_m") - x("cash_m")
    e_rep = x("ebitda_m"); e_after = e_rep - x("stock_pay_m") if r["stock_pay_in_ebitda"] == "excluded" else e_rep
    pe = x("price") / x("eps_2027e")
    if r["company"] == "BGC": pe_after = (x("price") - fmx) / ceps
    elif r["company"] == "TP ICAP": pe_after = x("price") / (x("eps_2027e") * float(F["TP ICAP"]["basis_factor"]))
    else: pe_after = pe
    out.append((r["company"], mv, ev, ev / e_rep, ev / e_after, pe, pe_after))
    print(f"{r['company']:10s} market value {mv:8,.0f} EV {ev:8,.0f}  EV/EBITDA as reported {ev / e_rep:5.1f}x  after stock pay {ev / e_after:5.1f}x  "
          f"P/E 2027 consensus {pe:5.1f}x  after stock pay {pe_after:5.1f}x  ({r['currency']}m)")
with open(os.path.join(R, "valuation_peers.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["company", "market_value_m", "ev_m", "ev_ebitda_reported", "ev_ebitda_after_stock_pay", "pe_2027_consensus", "pe_2027_after_stock_pay"])
    for o in out: w.writerow([o[0]] + [round(v, 1) for v in o[1:]])
