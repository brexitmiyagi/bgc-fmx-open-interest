# Two inputs to the valuation that I used to set by hand, now taken from history.
# 1. Scenario weights. The bear case has activity falling back to its 2023-25 average. How often has the
#    biggest driver, CME interest rate futures volume, fallen that far in a year? CME 10-Ks, 2008-2025
#    (2008 on, so the CBOT and NYMEX mergers are in every year).
# 2. The bear-case multiple. A common objection: in a bad year investors pay more per dollar of depressed
#    earnings, so a mid-cycle multiple on trough earnings overstates the downside. I checked what BGC's own
#    multiple did in its two soft patches since the Newmark spin: the 2020 earnings decline and 2022.
import os, csv, math
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data"); R = os.path.join(HERE, "..", "results")
A = [(int(r["year"]), float(r["cme_rates_adv_k"])) for r in csv.DictReader(open(os.path.join(D, "cme_rates_adv_annual.csv")))]
C = {r["quarter"]: float(r["cme_rates_adv_k"]) for r in csv.DictReader(open(os.path.join(D, "cme_adv.csv")))}
y26 = [C[q] for q in ("1Q2026", "2Q2026", "3Q2026")]
y2325 = [v for q, v in C.items() if q[2:] in ("2023", "2024", "2025")]
fall = (sum(y2325) / len(y2325)) / (sum(y26) / len(y26)) - 1
print(f"bear case: CME rates ADV from the 2026 average {sum(y26) / 3:,.0f}k back to the 2023-25 average {sum(y2325) / len(y2325):,.0f}k ({fall:+.1%})")
ch = [(y, b / a - 1) for (_, a), (y, b) in zip(A, A[1:])]
print("year-on-year change in CME interest rate ADV: " + ", ".join(f"{y} {c:+.0%}" for y, c in ch))
big = [y for y, c in ch if c <= fall]
half = [y for y, c in ch if fall < c <= fall / 2]
print(f"falls at least as large as the bear case: {len(big)} of {len(ch)} years ({', '.join(map(str, big))}) = {len(big) / len(ch):.0%}")
print(f"falls between half and all of it: {len(half)} of {len(ch)}")
after = [(y, c) for (y0, c0), (y, c) in zip(ch, ch[1:]) if c0 >= 0.10]
print(f"years after a 10%+ rise (2026 is one): {len(after)}; fell as far as the bear case in {sum(c <= fall for _, c in after)}")
wb = round(len(big) / len(ch) / 0.05) * 0.05
W = {"bear": wb, "bull": 0.25}; W["base"] = round(1 - W["bear"] - W["bull"], 2)
print(f"weights: bear {W['bear']:.0%} (history, rounded to 5%), bull {W['bull']:.0%} (unchanged: the bull needs BGC's share gains to keep their full pace, "
      f"which no volume history can tell me, and H1 2026 equities and credit already slowed), base {W['base']:.0%}")
with open(os.path.join(R, "scenario_weights.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["case", "weight"]); [w.writerow([k, W[k]]) for k in ("bear", "base", "bull")]

print("\nBGC adjusted P/E (price / that year's post-tax adjusted EPS)")
P = list(csv.DictReader(open(os.path.join(D, "bgc_pe_history.csv"))))
for r in P:
    print(f"  {r['date']}: ${float(r['price']):.2f} / ${float(r['adj_eps_trailing']):.2f} = {float(r['price']) / float(r['adj_eps_trailing']):.1f}x{'  soft' if r['soft'] == '1' else ''}")
norm = [float(r["price"]) / float(r["adj_eps_trailing"]) for r in P if r["soft"] == "0"]
soft = [float(r["price"]) / float(r["adj_eps_trailing"]) for r in P if r["soft"] == "1" and r["date"].endswith("12-31")]
ratio = (sum(soft) / len(soft)) / (sum(norm) / len(norm))
print(f"normal year-ends average {sum(norm) / len(norm):.1f}x; soft year-ends average {sum(soft) / len(soft):.1f}x; ratio {ratio:.2f}")
print("In both soft patches BGC's multiple fell, it did not rise. Both were also broad market sell-offs, so I don't")
print("read the size of the fall as BGC-specific. But there is no sign of a trough premium in BGC's own history.")
with open(os.path.join(R, "bear_multiple_ratio.txt"), "w") as fh: fh.write(f"{ratio}\n")
