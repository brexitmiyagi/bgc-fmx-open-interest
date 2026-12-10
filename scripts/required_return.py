# What return is the market asking of each interdealer broker, using each company's OWN expected growth?
# With earnings growing at g and paid out or bought back, P/E = 1/(r - g), so r = E/P + g.
# An earlier version gave every company the same 2-3% growth, which made "BGC is priced to return less"
# fall out of the assumption. Here each gets its own 2027 consensus revenue growth (revenue, not EPS,
# because one year of EPS growth is too noisy to stand in for a long-run rate).
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
P = {r["company"]: r for r in csv.DictReader(open(os.path.join(D, "peers_forward.csv")))}
G = {r["company"]: float(r["rev_2027e"]) / float(r["rev_2026e"]) - 1 for r in csv.DictReader(open(os.path.join(D, "consensus_growth.csv")))}
V = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "inputs.csv")))}
S = {r["case"]: r for r in csv.DictReader(open(os.path.join(R, "scenarios_2027.csv")))}
amort = 0.065
# BGC on its probability-weighted 2027 comparable EPS and FMX value (history_distribution.py)
H = list(csv.DictReader(open(os.path.join(R, "history_distribution.csv"))))
WP = {r["path"]: float(r["weight"]) for r in csv.DictReader(open(os.path.join(R, "share_gain_weights.csv")))}
comp = sum(WP[r["share_path"]] / 17 * float(r["comparable_eps_2027"]) for r in H)
fmx = sum(WP[k] * float(S[c]["fmx_value"]) for k, c in (("stop", "bear"), ("half", "base"), ("continue", "bull")))
pe = {"BGC": (V["bgc_price"] - fmx) / comp}
epsg = {"BGC": 1.565 / 1.435 - 1}   # Seeking Alpha consensus adjusted EPS 2027 / 2026
for n in ("TP ICAP", "Compagnie Financiere Tradition"):
    r = P[n]; pe[n] = float(r["price"]) / float(r["eps_2027e"]) / float(r["basis_factor"])
    epsg[n] = float(r["eps_2027e"]) / float(r["eps_2026e"]) - 1
print("2027 P/E on BGC's comparable basis, consensus growth, implied return r = E/P + g (revenue growth)")
rr = {}
for n in pe:
    rr[n] = 1 / pe[n] + G[n]
    print(f"  {n:32s} {pe[n]:5.1f}x  revenue growth {G[n]:+5.1%}  EPS growth {epsg[n]:+5.1%}  P/E per point of EPS growth {pe[n] / (epsg[n] * 100):.2f}  implied return {rr[n]:.1%}")
print("On its own consensus growth BGC is not priced to return less than its peers. That earlier claim was circular and is withdrawn.")
print("But a year of consensus growth is not a perpetual rate. The non-circular question: what long-run growth does BGC's")
print("price need, if investors want the same return from it as they want from each peer?")
for n in ("TP ICAP", "Compagnie Financiere Tradition"):
    print(f"  at {n}'s implied {rr[n]:.1%}: BGC needs {rr[n] - 1 / pe['BGC']:.1%} a year forever")
print(f"  BGC's 2027 consensus revenue growth is {G['BGC']:.1%}; brokerage revenue fell in 1 of the last 4 years and long-run CME rates volume grew about 5% a year 2008-2025")
