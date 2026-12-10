# Values BGC on owner earnings (run owner_earnings.py first). No value given to FMX's futures
# exchange in the base case. Two methods: CAPM, and TP ICAP's GAAP P/E applied to BGC earnings
# put on a GAAP-like basis (owner earnings less amortization of acquired intangibles). I don't use
# BGC's own history as a discount rate: owner EPS in 2023 was close to zero, so the implied rate
# is meaningless. The script prints it anyway. Rating rule I use in every piece: more than 25%
# above the 12-month target is a SELL, more than 25% below is a BUY, HOLD in between.
import os, csv

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "data")
R = os.path.join(HERE, "..", "results")
inp = {r["name"]: float(r["value"]) for r in csv.DictReader(open(os.path.join(D, "inputs.csv")))}
owner_eps, hist_median, gaap_like_eps = [float(x) for x in open(os.path.join(R, "owner_eps.txt")).read().split()]
price = inp["bgc_price"]; g = inp["growth"] / 100
capm = inp["ust10y"] / 100 + inp["beta"] * inp["erp"] / 100
implied = owner_eps / price + g
print(f"owner EPS ${owner_eps:.3f}, growth {g:.0%}")
print(f"cost of equity: price-implied {implied:.2%}, CAPM {capm:.2%} (10y {inp['ust10y']}% + beta {inp['beta']:.2f} x ERP {inp['erp']}%)")

value = lambda r, gg=g: owner_eps * (1 + gg) / (r - gg)
v_hist, v_capm = value(hist_median), value(capm)
# Third method: BGC's owner EPS on TP ICAP's GAAP P/E. TP ICAP's GAAP earnings carry its own
# share-based pay and amortisation, my owner EPS carries the stock pay but not amortisation,
# so this flatters BGC a bit.
v_peer = gaap_like_eps * inp["peer_pe_tp_icap"]
fair = (v_capm + v_peer) / 2
print(f"(not used: BGC's own 2020-2025 median implied rate is {hist_median:.2%}, which would give ${v_hist:.2f})")
print(f"value at CAPM ${v_capm:.2f}, on TP ICAP's {inp['peer_pe_tp_icap']}x applied to GAAP-like EPS ${gaap_like_eps:.3f}: ${v_peer:.2f}; fair value (average of the two) ${fair:.2f}")
r_mid = capm
target = fair * (1 + r_mid) - inp["dividend_annual"]
print(f"12-month target: fair value carried a year at {r_mid:.2%} less ${inp['dividend_annual']:.2f} dividends = ${target:.2f}")
print(f"rating lines: BUY under ${0.75*target:.2f}, SELL over ${1.25*target:.2f}; price ${price:.2f} -> "
      + ("BUY" if price < 0.75*target else "SELL" if price > 1.25*target else "HOLD"))
print(f"upside to target {target/price-1:.1%}")

# FMX at its April 2024 partner price
fmx = inp["fmx_post_money_m"]; sh = 492.213
own_now = 1 - inp["fmx_partner_stake_pct"] / 100
own_after = own_now - inp["fmx_partner_volume_stake_pct"] / 100
print(f"\nFMX at the $667m partner valuation: BGC's {own_now:.2%} = ${fmx*own_now:.0f}m (${fmx*own_now/sh:.2f}/share); "
      f"if partners earn the extra 10.3%: {own_after:.2%} = ${fmx*own_after:.0f}m (${fmx*own_after/sh:.2f}/share)")
print(f"price minus BGC's FMX stake at partner price: ${price - fmx*own_now/sh:.2f}; P/owner earnings ex-FMX {(price - fmx*own_now/sh)/owner_eps:.1f}x")

print("\nsensitivity: fair value by growth and discount rate")
rows = []
for gg in [0.02, 0.03, 0.04]:
    line = [f"{gg:.0%}"]
    for r in [0.085, 0.09, 0.10, 0.11]:
        line.append(round(value(r, gg), 2))
    rows.append(line); print(line)
with open(os.path.join(R, "valuation_grid.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["growth", "8.5%", "9.0%", "10.0%", "11.0%"]); w.writerows(rows)
# price-implied growth at CAPM
gi = (capm * price - owner_eps) / (price + owner_eps)
print(f"growth the price implies at CAPM: {gi:.2%}")
