# The jump in receivables from broker-dealers ($468m at 31 Dec 2025 to $1,686m at 30 Sep 2026). Note 10 of the
# 10-Qs splits it: almost all of it is "contract values of fails to deliver" on matched-principal trades, offset by
# matching "fails to receive" in payables, and the Q3 2026 10-Q says they "subsequently settled at the contracted
# amounts". The pattern repeats every quarter-end and disappears at every year-end.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "data")
for r in csv.DictReader(open(os.path.join(D, "fails_by_quarter.csv"))):
    ftd, ftr = float(r["fails_to_deliver_k"]) / 1000, float(r["fails_to_receive_k"]) / 1000
    print(f"{r['period_end']}: fails to deliver ${ftd:,.0f}m, fails to receive ${ftr:,.0f}m, net ${ftd - ftr:,.0f}m; interest rate swap notional ${float(r['irs_notional_k']) / 1e6:,.1f}bn")
print("Quarter-ends in 2025-2026 carry $0.8bn-$1.7bn of gross fails; year-ends $0.2bn-$0.3bn. The net is small ($10m-$209m).")
print("Q3 2025 was higher than Q3 2026, so the rise from December 2025 is the year-end low, not new risk.")
print("Interest rate swap notional swings too ($34.3bn at end-2023, $0.5bn end-2024, zero end-2025, $70.6bn at Q3 2026; fair value $1.5m),")
print("consistent with matched client trades around quarter-ends. BGC's year-end balance sheet is its smallest.")
