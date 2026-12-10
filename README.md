# bgc-fmx-open-interest

Data and code behind my Seeking Alpha piece on BGC Group (BGC), December 2026. The short version: FMX, BGC's futures exchange, has real trading volume but almost no open interest in its Treasury futures, and the positions it does have in SOFR belong to about 20 dealers. Separately, BGC's adjusted earnings leave out the stock it pays its brokers, so I put that back and value the company on what's left.

Everything here can be rerun. Python 3, no extra packages.

## How to run

From anywhere:

    python3 scripts/get_cot.py          # refreshes data/cot_tff.csv from the CFTC (optional, a copy is included)
    python3 scripts/tieout.py           # checks my FMX totals against what BGC reported
    python3 scripts/fmx_vs_cme.py       # volume share vs open interest share
    python3 scripts/who_holds.py        # who holds the positions, CFTC Traders in Financial Futures
    python3 scripts/fmx_at_cme_prices.py
    python3 scripts/owner_earnings.py   # adjusted earnings minus stock pay
    python3 scripts/valuation.py        # needs owner_earnings.py to have run first
    python3 scripts/settlement_and_history.py
    python3 scripts/fmx_implied_pnl.py  # FMX's profit or loss, backed out of minority interest
    python3 scripts/breakeven_and_prices.py
    python3 scripts/uk_tax_disclosures.py
    python3 scripts/employee_loans.py
    python3 scripts/model_backtest.py
    python3 scripts/segment_model.py
    python3 scripts/forecast_and_scenarios.py   # needs segment_model.py first
    python3 scripts/rates_volume_drivers.py
    python3 scripts/nowcast_q4_2026.py          # runs segment_model.py itself; needs model_backtest.py first
    python3 scripts/buyback_treadmill.py
    python3 scripts/cantor_leased_staff.py
    python3 scripts/peers_stock_pay.py
    python3 scripts/rates_robustness.py
    python3 scripts/model_backtest.py           # run before segment_model.py and nowcast_q4_2026.py (writes the drift)
    python3 scripts/scenario_history.py         # scenario weights and the bear multiple from history; before peer_valuation.py
    python3 scripts/peer_valuation.py           # three-case valuation at peer multiples; needs forecast_and_scenarios.py first
    python3 scripts/growth_economics.py         # (also listed below) writes the relative-growth tracker
    python3 scripts/share_gain_persistence.py   # share-gain weights from BGC's record; needs growth_economics.py first
    python3 scripts/dilution_adjustment.py      # share count for valuation incl. already-expensed unearned awards
    python3 scripts/history_distribution.py     # the valuation: 17 years of history x 3 share-gain paths x model error

    python3 scripts/three_statement_model.py    # needs history_distribution.py first
    python3 scripts/cash_valuation.py           # needs three_statement_model.py first
    python3 scripts/robustness_energy.py        # reruns persistence and valuation at 0.7x / 1.0x / 1.5x acquired revenue, then restores
    python3 scripts/valuation_summary.py        # the value range and the rating rule
    python3 scripts/owner_cash_bridge.py        # owner earnings to owner cash, 2023-2025
    python3 scripts/gross_dilution.py           # grants as % of the count, and what the buyback cash bought
    python3 scripts/peer_bridge.py              # the same cash bridge for BGC, TP ICAP and Tradition
    python3 scripts/tax_gap.py
    python3 scripts/pair_trade.py               # needs history_distribution.py and peer_bridge.py first
    python3 scripts/pair_history.py             # needs owner_earnings.py and history_distribution.py first
    python3 scripts/buyback_anatomy.py
    python3 scripts/treadmill_history.py
    python3 scripts/standard_metrics.py         # free cash flow minus stock pay and diluted share counts, all three firms
    python3 scripts/stress_test.py              # needs history_distribution.py first
    python3 scripts/grants_in_dollars.py        # seasonality, grants in dollars, cost of standing still in dollars
    python3 scripts/valuation_peers.py          # EV/EBITDA and P/E, reported and after stock pay
    python3 scripts/estimates_table.py          # quarterly estimates vs Street, revenue by product
    python3 scripts/grant_tracker.py            # rerun after each 10-Q once you add a row to rsu_activity.csv and share_bridge.csv
    python3 scripts/share_count_bridge.py
    python3 scripts/receivables_fails.py
    python3 scripts/score_calls.py               # the pre-registered calls and their status
    python3 scripts/clearing_tracker.py         # needs internet: refreshes data/clearing_tracker.csv from the OFR API
    python3 scripts/stock_pay_history.py        # needs owner_earnings.py first
    python3 scripts/shareholder_yield.py
    python3 scripts/quarterly_vs_street.py
    python3 scripts/downside_2022.py            # needs peer_valuation.py first
    python3 scripts/growth_economics.py
    python3 scripts/relative_growth.py          # needs growth_economics.py first
    python3 scripts/required_return.py
    python3 scripts/drift_sensitivity.py        # reruns the model three times, then restores the default
    python3 scripts/build_excel_model.py        # optional, needs openpyxl; results/BGC-model.xlsx is included
    python3 scripts/buyback_insiders.py
    python3 scripts/loan_vintage.py
    python3 scripts/tax_reconciliation.py

## Which script makes which number in the post

- tieout.py: my FMX daily totals match BGC's quoted ADV (80,332 vs "more than 80,000" for Q3, 111,526 vs 112,000 for September) and quarter-end open interest (142,739 vs about 143,000 in Q1).
- fmx_vs_cme.py: 7,414 Treasury futures open at FMX on 8 Dec vs 23.7m at CME on 1 Dec, 0.031% share. 0.8% of volume in September. Turnover 6.9x a day at FMX vs 0.32x at CME. SOFR 218,164 open, 1.6% of CME.
- who_holds.py: FMX SOFR has 20 reportable traders, zero asset managers, dealers 64.9% of longs (about 85% with spreads), top four 68% long and 75% short. CME Treasury futures: asset managers 61% of longs, leveraged funds about 40% of shorts. FMX SOFR missing on 15 and 22 Sep.
- fmx_at_cme_prices.py: CME earned about $0.49 per interest rate contract in Q3. FMX's Oct-Nov volume at that rate would be about $16m a year, roughly 0.5% of BGC's revenue.
- owner_earnings.py: trailing owner earnings. $687.6m adjusted post-tax earnings less stock pay taken out gross ($325.5m, because BGC's adjusted tax line already deducts it), Charity Day after a 25% tax rate, and the 2020-2025 average of the other compensation charges (loan forgiveness $7.2m gross, restructuring $23.7m after 25% tax; the $168.6m of 2021 Insurance-sale charges left out). Owner earnings $326.2m, $0.663 a share, 17.8x at $11.77. Stock pay only: $0.714. Actual trailing charges: $0.479. History 2020 to 2025.
- valuation.py: a cross-check on trailing numbers. CAPM 8.88% on $0.663 ($11.61) and TP ICAP's 12.7x GAAP P/E on BGC's GAAP-like $0.598 ($7.61). The main valuation is forecast_and_scenarios.py.
- settlement_and_history.py: 64% of FMX SOFR settlements on traded days carry the discretion flag (1,396 of 2,176), 17% for Treasuries (135 of 811); FMX's own SOFR open interest equals the CFTC's on all five dates checked; CME's interest rate fees per contract $0.487 in Q3 2025 vs $0.489 in Q3 2026.
- fmx_implied_pnl.py: BGC never reports FMX's result. Minority interest less Cantor's Tower Bridge share, less the Q1 2024 leftover, divided by the partners' 25.75%: FMX lost about $42.2m in the 12 months to Q3 2026 (range $30.2m to $48.0m), $37.9m in 2025, $82.9m since April 2024. Cross-checked against the minority interest balance sheet (within $0.7m).
- breakeven_and_prices.py: to cover FMX's loss at CME's $0.489 a contract FMX needs about 228,000 (Q3 run-rate) to 343,000 (trailing) contracts a day, 1.8x to 2.7x its Oct-Nov volume; at half CME's price 457,000 to 685,000, 3.0% to 4.5% of CME's rates volume. Also: FMX settlements vs CME's for 2 to 8 Dec 2026, 85 of 105 identical to the tick (Treasuries 54 of 60, SOFR 31 of 45).
- data/challengers.csv: the four earlier entrants (BrokerTec Futures, Eurex US, Euronext.Liffe Eurodollars, ELX) with sources. None of them appears in the CFTC's COT data; I searched the legacy dataset (6dca-aqww) by exchange name.
- uk_tax_disclosures.py: none of the nine 10-Qs and 10-Ks BGC filed from May 2024 to May 2026 mentions HMRC, the first one that does is the Q2 2026 10-Q filed 10 Aug 2026. Also the $40.6m accrual spread over eight tax years, about $5.1m a year or about 1 cent a share, and the $16.1m that was already reserved before the Q2 2026 addition.
- employee_loans.py: the loan book to employees and partners from 2018 to Sep 2026 ($505.6m, $1.03 a share) and as a share of revenue (14.9% now, 19.8% in 2020), net cash lent vs loan comp expense, and every block of loan forgiveness BGC left out of adjusted earnings (Q4 2021 amounts sit inside the $168.6m tied to the Insurance sale; Q4 2025 $41.8m).
- segment_model.py: quarterly segment revenue 1Q2021-3Q2026 (BGC releases) regressed on CME rates, energy and FX volumes, OVX and VIX (FRED) plus a trend. Rates elasticity to CME rates volume 0.52 (R2 0.83); ECS R2 0.97 after taking OTC Global out. BGC beat the model by 5.5% in 2026: +$139.2m over nine months, $27.4m (20%) of it currency on BGC's constant-currency rates. OTC explains 34% of nine-month 2026 revenue growth; ex-OTC growth +15.2%. 2027 cases: bear $3,058m (no drift), base $3,552m, bull $3,779m of brokerage and data revenue with the 9.3% ex-currency out-of-sample drift. The debt-scaled rates driver is printed for reference only (see rates_robustness.py).
- forecast_and_scenarios.py: 2027 revenue (bear $3,174m, base $3,667m, bull $3,904m), pre-tax AE from the fitted 24.9% incremental margin, adjusted EPS ($1.32 / $1.53 / $1.64), owner EPS and FMX value per case. Also the CAPM cross-check (17.0x owner earnings, target $14.85 on 25/50/25 weights) and the Street bridge (Street $1.57 vs my base $1.53).
- rates_volume_drivers.py: what CME rates volume tracks, 1Q2021-3Q2026. Correlation with marketable Treasury debt +0.82, leveraged funds' Treasury futures shorts (the basis trade) +0.76, 2-year yield daily swings +0.24, 10-year -0.09. Volume per $1tn of debt 460k (2022) to 516k (2026). Leveraged shorts peaked in 4Q2025 at 11,072k and were 8,927k in 3Q2026. Debt $32,498bn on 30 Nov 2026, +7.6% in a year.
- rates_robustness.py: the test that sank the debt story. Correlation of CME rates volume with marketable debt is +0.84 in levels, +0.28 detrended, +0.09 in year-on-year changes; 2-year yield swings +0.44, +0.38, +0.50. In a year-on-year regression only 2-year swings are significant (t 2.4).
- model_backtest.py: fitted through 2024 the model under-predicted 2025 by 10.7%; fitted through 2025 it under-predicted nine-month 2026 by 11.5%; too low in all 7 out-of-sample quarters (mean +11.1%). Taking out currency (BGC's 2026 constant-currency figures; none for 2025): 1Q26 +12.3%, 2Q26 +10.4%, 3Q26 +8.1%. The drift used for 2027 is the last two quarters ex currency, +9.3%, written to results/model_drift.txt. Total-revenue error 11.1%, about +/- $79m on Q4. BGC's guidance: above the midpoint in 12 of 15 quarters, never below the range, average +3.1% ($861m for Q4). Against the Street over 13 quarters: revenue beat 12 times by 2.0% on average; EPS met or beat 13 times, by 1.5 cents or more 3 times.
- peer_valuation.py: the three illustrative cases at forward peer multiples. TP ICAP 10.2x on BGC's basis, Tradition 12.4x, midpoint 11.3x; US bracket Virtu 8.5x, Marex 9.4x, MarketAxess 19.2x, Tradeweb 27.4x. Cases $7.53 / $10.19 / $13.00. Superseded as the rating source by history_distribution.py, because the old bull held activity flat and the old bear's weight ignored that it needs two things at once.
- history_distribution.py: the valuation. 17 market years (2009-2025) x 3 share-gain paths (34/31/34 from share_gain_persistence.py) x 16 blocks of model error = 816 outcomes; multiple 9.9x / 11.2x / 12.4x by path; value per share x 0.946 for already-expensed unearned awards. Expected value $10.47 (-11.0%), median $10.33, 10th/90th percentiles $7.09 / $14.03, 36% of outcomes above $11.77 -> HOLD on the rule (SELL below 35%, BUY above 65%); SELL above $11.89, BUY below $9.01. Probability the value is above each price (results/probability_vs_price.csv): $8 72%, $9 65%, $10 56%, $11 41%, $12 35%, $13 27%, $14 11%. Price is 12.1x probability-weighted 2027 comparable EPS excluding FMX ($0.867); FMX $1.29 a share. Sensitivity (path-linked multiple, no error, central $10.39): share-gain weights $9.33-$11.45, peer multiple $9.38-$11.39, stock pay $9.66-$11.12, drift $9.39-$10.59, margin $10.24-$10.55.
- three_statement_model.py: income statement, cash flow and balance sheet, 2023 to 9M 2026 from XBRL and the 10-K, projected through Q4 2026 and 2027 and checked to balance. GAAP bridge ties on 2025 (adjusted pre-tax $650.3m - equity comp $329.6m - acquired amortization $35.5m - other $71.5m = $213.7m). 2027E: GAAP pre-tax $450m, net income $309m, cash from operations before working capital $689m, free cash flow $591m. Dividends, buybacks and equity-award redemptions exceeded free cash flow in 2024, 2025 and 9M 2026. Debt $1,775m: revolver $240.0m drawn of $700m, extended on 15 May 2026 to 15 May 2030 (the FY2025 10-K showed 26 Apr 2027); 8% notes May 2028, 6.6% 2029, 6.15% 2030.
- cash_valuation.py: owner cash flow history (2023 +$88.6m, 2024 -$87.7m, 2025 -$74.0m, 9M 2026 about nil; debt up $724m from end-2022, acquisitions $385m) and a cash-yield cross-check, no longer used in the rating because BGC's forward pre-working-capital cash isn't comparable with the peers' trailing yields.
- share_count_bridge.py: every claim on BGC's equity at each period end since the 2023 Corporate Conversion: Class A + Class B + participating RSUs (counted) plus contingent shares and non-participating RSUs not yet earned (outside every count). All claims 575.5m (Dec 2023), 559.0m (Dec 2024), 547.0m (Dec 2025), 547.0m (Sep 2026). Cash per share actually removed: $24 in 2024, $33 in 2025; none removed in 9M 2026 for $349.6m. Unearned awards outside the count: 27.7m (2020), 36.4m, 50.2m, 63.3m, 59.6m, 59.1m, 63.5m at Sep 2026 (13% of the count, $747m at $11.77).
- dilution_adjustment.py: unvested RSUs 80.6m, 19.3m dividend-eligible and already counted, so 61.3m outside the count (contingent acquisition shares left out). $574.3m grant-date value, $292.5m not yet expensed, so 49% already expensed. Expected to vest: 1.9% a year forfeitures (gross_dilution.py) over 3.34 years = 93.7%. 61.3m x 49% x 93.7% = 28.2m shares: valuation count 520.4m, value per share x 0.946.
- robustness_energy.py: acquired energy revenue at 1.43x, 1.0x and 0.67x of consideration (deals at 0.7x, 1.0x, 1.5x revenue): weights 34/34/31, 34/31/34, 26/35/39; expected value $10.33, $10.44, $10.84; probability above price 32%, 35%, 40%; SELL, HOLD, HOLD.
- owner_cash_bridge.py: owner earnings to owner cash flow for 2023, 2024 and 2025: $26.1m / $87.2m / $224.6m to $88.6m / -$87.7m / -$74.0m, -$73.1m over three years. Only one line has the same sign every year: cash tax paid above adjusted tax, -$38.8m / -$74.1m / -$85.3m. Stock pay (expense vs cash to hold the count) swings +$92.4m / +$33.8m / -$75.3m and nets to +$50.9m, so the cash cost is about the expense. Loans swing (-$42.2m net), working capital swings (-$217.5m net, mostly 2024). Owner earnings less the tax gap: $140m over three years.
- gross_dilution.py: RSUs granted 22.5m (2024), 20.7m (2025), 18.2m (9M 2026); net of forfeitures 4.0%, 3.8% and 3.4% of counted shares (4.6% a year in 2026). Forfeiture rate 2.1%, 1.8%, 1.9%. Buyback plus award-tax cash 2024 to 9M 2026 $1,141m: offsetting new grants $541m (47%), net reduction in total claims $249m (22%), other issuance and timing $352m (31%).
- peer_bridge.py: one basis for all three, end-2023 to end-2025. Total claims = shares outstanding (less treasury and trust shares) + awards not yet delivered. Total pay as % of revenue: BGC 66.8%, TP ICAP 62.7%, Tradition 70.1% (2026 so far: BGC 63.6% for nine months, TP ICAP 63.5% for the half). Grants 4.3% / 2.9% / 1.8% of shares a year. Total claims -5.0% / -1.8% (-3.4% without the 12.9m awards TP ICAP moved from cash to share settlement in 2024) / +0.1%. Spent on own shares 138% / 39% / 23% of free cash flow; cost to hold claims flat 95% / 29% / 24%. Owner cash flow $29m / £327m / CHF 155m = 0.6% / 7.1% / 7.2% of revenue. Cash tax 4.8% / 2.1% / 3.0% of revenue. Unvested awards at end-2025 12.1% / 6.5% / 4.9% of shares. 2026: BGC nine months free cash flow $348m, spent $350m, claims unchanged, owner cash -$1m; TP ICAP shares outstanding -1.9% in the first half on £81m of buybacks and trust purchases.
- tax_gap.py: cash tax over adjusted tax, 2023-2025, $198m: $157m (79%) structural (current tax owed above the adjusted charge; $229m of $281m current tax is foreign; US pre-tax losses of $1.0bn; $145m of deferred benefits booked) and $41m timing (all in 2025). The structural part was $48m, $90m and $19m, so it is shrinking.
- pair_trade.py: BGC 12.1x vs TP ICAP 9.9x 2027 earnings after stock pay (BGC +21%); on 2027 consensus adjusted EPS BGC 7.5x vs TP ICAP 8.7x (BGC -14%). Owner cash yield 0.2% vs 6.8%.
- pair_history.py: daily adjusted closes 2019-2026 (TP ICAP in USD). Long TP ICAP / short BGC: -52% since January 2019, worst drawdown -83%; volatility 50% since 2019, 37% since January 2025 (sterling hedged); daily correlation 0.21. Year-end trailing P/E after stock pay: BGC 27.0x, 26.9x, 138.8x, 51.5x, 19.8x (2021-2025) vs TP ICAP 7.7x-9.3x. 12-month scenarios: carry +4.0% (5.0% TP ICAP yield - 0.7% BGC yield - 0.4% borrow), growth gap -2.4%; gap unchanged +1.5%, half closes +9.4%, all closes +17.3%, widens by half -6.3%. BGC short interest 10.3m shares, 2.9% of float, 3.6 days (30 Nov 2026).
- buyback_anatomy.py: other issuances 9.0m (2024), 9.9m (2025), 5.3m (9M 2026); with RSU vesting and contingent shares they tie to the equity statement's equity-based compensation share count within 0.1m in 9M 2026 and 2.0m-4.9m in 2024-2025. No at-the-market sales. Related-party purchases: 0% (2024), 54% (2025, Howard Lutnick 16.45m shares at $9.2082 = $151.5m), 3% (9M 2026) of buyback dollars. About 31m shares to absorb a year: each $1 on the price would add about $31m a year if grants were fixed in shares. grants_in_dollars.py shows they are closer to fixed in dollars, so only about 11m shares a year scale with the price (about $11m per $1). The larger figure is withdrawn.
- treadmill_history.py: 2020 to September 2026, $2,078m on buybacks, unit redemptions and award-tax cash (36% of today's market value); total claims 574.5m -> 547.0m (-4.8%), with the pre-2023 count on BGC's diluted average.
- standard_metrics.py: free cash flow minus stock pay as % of revenue: BGC -0.5%, -5.6%, 0.0%, +4.4% (2023, 2024, 2025, 9M 2026); TP ICAP +10.7%, +12.7%, +4.0%; Tradition +11.7%, +9.6%, +8.8%. 2024-2025: BGC -2.4%, TP ICAP 8.3%, Tradition 9.2%. Diluted shares 2023-2025: BGC -1.4%, TP ICAP -3.3%, Tradition +4.1%. BGC 9M 2026: owner earnings $281m, FCF $348m, FCF minus stock pay $118m, $350m spent on own shares ($119m above the stock pay expense), claims unchanged. RSU grant value $176m (2024), $191m (2025), $228m a year (2026) against RSU amortization of $102m and $164m.
- stress_test.py: new claims a year 31.8m (2024), 29.9m (2025), 41.0m (2026 pace). Standing still at $11.77 costs $363m (2024-25 pace) to $483m (2026 pace) a year. Spend $466m / $300m / $200m / $100m / none -> claims -1.6%/+0.3%, +1.0%/+2.8%, +2.5%/+4.4%, +4.1%/+5.9%, +5.6%/+7.5% a year. 2027: owner earnings $451m vs owner cash $223m (2024-25 pace) or $103m (2026 pace) on $586m of free cash flow; owner cash equals owner earnings only if new claims fall to 11.4m a year (2.1% of claims). Three cases: gains stop $8.27 (34%), slow $10.39 (31%), continue $12.50 (34%). Street: BofA and Piper Sandler, Buy, $16 = 10.2x 2027 consensus adjusted EPS, 17.0x my earnings after stock pay. The article uses Seeking Alpha's Wall St. average instead, $16.50 from two analysts (one Strong Buy, one Buy) on 10 Dec 2026, which is about 17.5x my earnings after stock pay once FMX's $1.29 is taken out (data/street_view.csv, last row).
- grants_in_dollars.py: 9M is 81% (2024) and 75% (2025) of the year's RSU units, 78% and 74% of grant dollars, so 2026 is about 23.4m units and $226m, not 24.2m and $228m. Units fell (22.5m -> 20.7m) as the grant price rose ($7.82 -> $9.20) and dollars rose 8% ($176m -> $191m): grants look sized in dollars. Cost of standing still in dollars: $270m (2024), $285m (2025), $262m (9M 2026), against the cash-based $264m, $279m, $350m. The 9M 2026 gap ($87m) is cash that bought no reduction in claims the share tables explain: of the $113.5m 'payments for tax obligations related to equity awards', the 10-Q discloses $41.9m of RSU shares withheld and $8.4m of RSU Tax Accounts; $63.2m isn't broken out (data/award_tax_breakdown_9m2026.csv). Only about 11m shares a year (other issuance, contingent and acquisition shares) scale with the price: about $11m a year per $1. Nine-month free cash flow $9m, $166m, $348m against RSU grants $137m, $141m, $171m. 2027: standing still about $360m, owner cash $226m (3.9%) or $108m (1.9%) if the gap repeats, against owner earnings $451m.
- valuation_peers.py: EV/EBITDA as reported BGC 7.3x (12 months to Sep 2026 adjusted EBITDA $922m), TP ICAP 5.3x, Tradition 9.5x; after stock pay BGC 11.4x. P/E 7.5x / 8.7x (2027 consensus) / 13.9x (Tradition, 2025 actual); after stock pay 12.1x / 9.9x / 13.9x.
- estimates_table.py: quarterly revenue and adjusted EPS vs the Street (4Q 2026 $856m / $0.36 vs $847m / $0.345; 2027 $3,743m / $1.57 vs $3,694m / $1.565); revenue by product 2025A, 2026E, 2027E.
- grant_tracker.py: 9M 2026 grants 18.2m = 5.0% of the count a year, total claims unchanged since year-end: RUNNING.
- receivables_fails.py: the rise in receivables from broker-dealers ($468m to $1,686m) is gross fails on matched-principal trades, offset in payables; quarter-ends carry $0.8bn-$1.7bn and year-ends $0.2bn-$0.3bn; net $10m-$209m; settled at contracted amounts (Q3 2026 10-Q Note 10).
- score_calls.py: the pre-registered calls (data/calls_register.csv) with thresholds set on 10 Dec 2026. Misses stay in.
- clearing_tracker.py: FICC DVP and GCF repo volumes and SOFR volume from the OFR API, monthly, to watch the SEC clearing mandate (cash 31 Dec 2026, repo 30 Jun 2027). DVP repo averaged about $3.2tn a day in December 2026, +2% on a year earlier.
- data/broker_moves_template.csv: an empty log for reported broker hires and departures, to be filled from trade press.
- valuation_summary.py: the value range and rating from history_distribution.py, plus whether the label survives robustness_energy.py (it doesn't: 32%-40%, HOLD or SELL).
- stock_pay_history.py: 2020-2022 stock pay rose every year ($169.5m -> $237.8m) while adjusted EPS rose $0.577 -> $0.688 and owner EPS fell $0.201 -> $0.140. Cleaner test without insurance (sold Nov 2021): 2019 to 2022 brokerage revenue -9.1%, equity-based comp +51.6% (it fell 2.0% in 2022 including allocations, rose 7.2% excluding them). Stock pay fell 10.4% in 2025 while revenue rose 30%.
- shareholder_yield.py: dividend yield plus net share-count reduction: BGC 0.4%, TP ICAP 7.7%, Tradition 3.5%. BGC spent $349.6m on buybacks and equity-award redemptions in 9M 2026, 8.0% of market value a year, and its fully diluted count rose 0.3% in 2025.
- scenario_history.py: CME interest rate ADV from CME 10-Ks 2008-2025. The three-case bear needs a 16.3% fall, which happened in 3 of 17 years (2009, 2012, 2020); that set the 20% bear weight in peer_valuation.py. history_distribution.py replaces that approach. Also BGC's adjusted P/E at year-ends: 8.5x on average in normal years since 2019, 7.0x (2020) and 5.5x (2022) in soft ones, so no trough premium in its own history.
- quarterly_vs_street.py: Q4 2026 $856m and $0.36 vs Street $847m and $0.345; 2027 probability-weighted $3,743m and $1.57 vs $3,694m and $1.565; Q1 2027 $939m vs Street $927m vs Q1 2026 actual $955.5m.
- downside_2022.py: a 2022 repeat (-2.6% revenue) cuts adjusted EPS 3% and owner EPS 6%; -10% revenue cuts them 11% and 23%; -15% cuts them 16% and 34%.
- growth_economics.py: is the growth bought? 2025 growth by product, BGC vs TP ICAP constant currency (relative growth, not market share): rates +15.9% vs +11.8%, FX +19.4% vs +2.2%, equities +20.5% vs +12.2%, credit +2.9% vs +15.2%, energy ex OTC +17.7% vs -1.8%. H1 2026, both constant currency: rates +15.9% vs +10.0%, FX +13.6% vs +2.0%, equities +14.8% vs +25.0%, credit +3.3% vs +12.0%, energy ex OTC +18.4% vs +2.0%; written to results/relative_growth_tracker.csv. Front-office headcount 1,985 (2022) to 2,161 (2024), +8.9%, while revenue rose 26.0%. Net cash lent to brokers shown next to organic revenue for scale only; nothing ties one to the other. Headcount check: revenue per employee across all staff +14.3% in 2025.
- relative_growth.py: the same tracker against CME futures volume as an outside measure of activity. 2025: rates +15.9% vs CME +3.6%, FX +19.4% vs -4.9%, equities +20.5% vs +8.2%, energy +17.7% vs +8.3%. H1 2026: rates +15.9% vs +8.9%, FX +13.6% vs -2.8%, equities +14.8% vs +10.4%, energy +18.4% vs +11.1%. Relative growth only: CME is listed futures, not the OTC markets brokers serve.
- share_gain_persistence.py: BGC's lead over TP ICAP by product (2022 to H1 2026) and over CME volume by product (2012-2025). Energy is taken net of acquired revenue (Trident and Open Energy Group 2023, Sage Q4 2024; data/energy_acquisitions.csv), assumed equal to each deal's consideration and phased in by closing date: organic energy growth about +14.1% (2023), +14.9% (2024), +4.2% (2025) against reported +32.4%, +25.1%, +17.7%. After a lead BGC led again in 19 of 29 year-pairs (66%), as big or bigger in 53% of those; it also led in 70% of years after lagging. Weights: stop 34%, smaller 31%, full 34%. Robustness: energy as reported 26/35/39; without energy 40/30/30; without rates 36/32/32. Correlation of BGC's lead over CME with the VIX change -0.17.
- buyback_insiders.py: insiders' sales to BGC by year. 2025: Howard Lutnick's 16.45m shares at $9.2082 ($151.5m) were 54% of the shares and dollars BGC bought back. The price matched BGC's $9.21 close on 16 May 2025, when it was agreed; 16.1m shares closed on 19 May when BGC closed at $10.03. Q1 2026: the whole 246k-share buyback was Sean Windeatt's sale. 9M 2026: insiders 3%.
- loan_vintage.py: 14.9% to 24.7% of the loan book expensed a year (2023-26), 18.8% on average; at the average, today's $505.6m book means roughly $95m of expense in 2027, $77m in 2028, $63m in 2029, an order of magnitude rather than a forecast. 9M 2026: $127m lent vs $68m expensed.
- tax_reconciliation.py: 2025 GAAP tax $67.2m on $213.9m (31.4%, Pillar 2 +1.5 points); adjusted tax $62.8m on $650.3m (9.7%); the gap is deductions kept for $436m of added-back costs, mostly stock pay. Shifting $50m of pay from stock to cash: adjusted pre-tax $600.3m, same tax, rate 10.5%, adjusted EPS -$0.10 (the cash itself); owner earnings unchanged.
- required_return.py: implied return r = E/P + g with each company's own 2027 consensus revenue growth: BGC 12.1x and +5.8% -> 14.1%; TP ICAP 10.0x and +2.3% -> 12.3%; Tradition 12.4x and +5.1% -> 13.2%. BGC needs 4.0% (TP ICAP) to 4.9% (Tradition) growth forever to earn the peers' implied returns.
- drift_sensitivity.py: expected value at each drift choice: none $9.39 (SELL), 9.3% (used) $10.44, 10.2% $10.55, 10.6% $10.60, 11.1% $10.65.
- build_excel_model.py: the Excel model (Inputs, Peers, Scenarios, Multiple grid, Quarterly, Distribution, Valuation, Statements, Sensitivity, Estimate history), The Distribution sheet has the 51 outcomes with the data weights, path multiples and dilution factor ($10.44, 34% above the price, without the model error); Valuation shows the 816-outcome results and the probability rule (HOLD, target $11.29).
- nowcast_q4_2026.py: Q4 2026 revenue from October and November CME volumes and quarter-to-date VIX and OVX: $856m, band +/- $79m from the measured total error, against guidance of $805m-$865m. Pre-tax AE about $197m vs guidance $178m-$196m.
- buyback_treadmill.py: buybacks against adjusted earnings and the fully diluted share count, 2020 to 9M 2026. 2023-2025: $1,024m spent, 69% of adjusted earnings, share count down 0.6%. 9M 2026: 20.8m shares bought, 15.6m issued for equity pay.
- cantor_leased_staff.py: Cantor's charge for Cantor staff deemed BGC's leased employees, which sits in BGC's compensation line. $75.1m in 2024, $103.6m in 2025 (+38%), the step first showing in Q1 2025; nine months 2026 $78.4m vs $79.0m, so it held and didn't grow.
- peers_stock_pay.py: two tests. Total pay (cash + stock) as % of revenue: BGC 63.6% (9M 2026), TP ICAP 63.1% (2025), Tradition 70.8% (H1 2026), so BGC doesn't pay more in total. Stock is 14% of BGC's pay, 3% of TP ICAP's and under 1% of Tradition's. Also stock pay vs pre-stock-pay earnings and P/E on reported earnings plus acquired amortization for BGC, Virtu, StoneX, Marex, TP ICAP and Tradition. Excluding data businesses: BGC 66.3%, TP ICAP 68.7%, Tradition 70.8%. Stock pay reconciles: GAAP line $329.6m (2025) - $233.7m (9M 2025) + $232.2m (9M 2026) = $328.1m trailing, equal to the adjusted add-back.

## Sources

- SEC Schedule 13G filings on BGC: BlackRock 13G/A (17 Oct 2025, 14.2% at 30 Sep 2025) https://www.sec.gov/Archives/edgar/data/1094831/000201238325001770/ ; Rubric Capital 13G (13 Feb 2026, 5.84% at 31 Dec 2025) https://www.sec.gov/Archives/edgar/data/1094831/000110465926015203/
- BGC 2026 proxy statement (DEF 14A, 8 Oct 2026): https://www.sec.gov/Archives/edgar/data/1094831/000121390026107974/ea0307609-01.htm
- BGC earnings releases (8-K exhibit 99.1): Q4 2025 https://www.sec.gov/Archives/edgar/data/1094831/000162828026007499/bgc-20251231xexx991.htm ; Q3 2026 https://www.sec.gov/Archives/edgar/data/1094831/000162828026070614/bgc-20260930xexx991.htm
- BGC 10-Qs 2024-2026 RSU tables (quarterly grants), via https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001094831
- Daily prices: Yahoo Finance chart API (BGC, TCAP.L, GBPUSD=X), adjusted closes, downloaded 10 Dec 2026 into data/pair_prices.csv
- BGC short interest: https://www.marketbeat.com/stocks/NASDAQ/BGC/short-interest and https://equibles.com/stocks/bgc/short-interest ; borrow fee: https://curvedtrading.com/stocks/bgc/borrow-fee/
- BGC FY2025 10-K: https://www.sec.gov/Archives/edgar/data/1094831/000162828026013162/bgcg-20251231.htm ; Q3 2026 10-Q: https://www.sec.gov/Archives/edgar/data/1094831/000162828026072118/bgcg-20260930.htm
- TP ICAP 2025 final results RNS (12 Mar 2026), used to cross-check the annual report: https://www.rns-pdf.londonstockexchange.com/rns/3680W_1-2026-3-12.pdf
- TP ICAP H1 2026 interim results (6 Aug 2026): https://www.rns-pdf.londonstockexchange.com/rns/4818P_1-2026-8-5.pdf
- BGC XBRL company facts (tax note, compensation): https://data.sec.gov/api/xbrl/companyfacts/CIK0001094831.json
- TP ICAP Annual Report and Accounts 2024: https://tpicap.com/tpicap/sites/g/files/escbpb106/files/2025-04/Full_ARA_2024.pdf
- TP ICAP Annual Report and Accounts 2025 (ESEF): https://reports.ticker.app/2138006YAA7IRVKKGE63/2026-04-09/2138006YAA7IRVKKGE63-2025-12-31-T01.xhtml
- Compagnie Financière Tradition Annual Report 2024: https://tradition.com/media/363044/CFT_RA_2024_ANG_web.pdf
- Compagnie Financière Tradition Annual Report 2025: https://www.tradition.com/media/366169/Annual_report_ang_final.pdf
- FMX daily trade reports (final versions): https://www.fmxfutures.com/trading-protocols/daily-trade-report/historical-trade-data/
- FMX report definitions: https://www.fmxfutures.com/wp-content/uploads/2025/06/Web-Report-Data-Element-Definitions_Final_June_2025.pdf
- FMX fee schedule: https://www.fmxfutures.com/trading-protocols/fee-schedule/
- CFTC Commitments of Traders: https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm (data via https://publicreporting.cftc.gov, dataset gpe5-46if)
- BGC Q3 2026 10-Q: https://www.sec.gov/Archives/edgar/data/1094831/000162828026072118/bgcg-20260930.htm
- BGC quarterly press releases (8-K exhibit 99.1), Q4 2025 to Q3 2026, and the full-year releases for 2020 to 2025, all on SEC EDGAR under CIK 1094831
- CME Q3 2026 10-Q: https://www.sec.gov/Archives/edgar/data/1156375/000115637526000068/cme-20260930.htm
- CME Rates Recap, October 2026: https://www.cmegroup.com/news/2026/2026-10-rates-recap.html
- US Treasury daily par yield curve (10-year 5.01% on 8 Dec 2026)
- US Department of Justice comments to Treasury on futures clearing (2008): https://www.justice.gov/sites/default/files/atr/legacy/2008/02/06/229911.pdf
- CFTC rule enforcement review of ELX Futures (6 Sep 2013) and the CFTC DCM register entry for ELX (dormant, last trade June 2016)
- CME 10-Ks (interest rate ADV by year): https://www.sec.gov/Archives/edgar/data/1156375/000119312510043180/d10k.htm , https://www.sec.gov/Archives/edgar/data/1156375/000115637515000014/cme-2014123110k.htm , https://www.sec.gov/Archives/edgar/data/1156375/000115637521000020/cme-20201231.htm and the 2019, 2022, 2023, 2024 and 2025 10-Ks in the same EDGAR folder (CIK 1156375)
- BGC 4Q2019 release (2019 post-tax adjusted EPS $0.61): https://www.sec.gov/Archives/edgar/data/1094831/000156459020003599/bgcp-ex991_15.htm
- BGC FY2025 10-K (control and voting power): https://www.sec.gov/Archives/edgar/data/1094831/000162828026013162/bgcg-20251231.htm
- BGC 2026 proxy statement (voting agreement, 75.5% at 22 Sep 2026): https://www.sec.gov/Archives/edgar/data/1094831/000121390026107974/ea0307609-01.htm
- BGC 2012 10-K (ELX ownership): https://www.sec.gov/Archives/edgar/data/1094831/000119312513101758/d444114d10k.htm
- FMX market maker incentive program filings with the CFTC (July 2026, SOFR, SOFR packs and bundles, 10-year)
- TP ICAP trailing GAAP P/E from Seeking Alpha (9 Dec 2026)
- Damodaran implied equity risk premium, 1 Dec 2026 (4.62%): https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm

- BGC 10-Qs and 10-Ks on EDGAR, one per row in data/uk_tax_disclosures.csv: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001094831&type=10-Q
- BGC Q3 2026 10-Q (UK tax matter, Fanatics sale, software impairment): https://www.sec.gov/Archives/edgar/data/1094831/000162828026072118/bgcg-20260930.htm
- BGC Q2 2026 10-Q: https://www.sec.gov/Archives/edgar/data/1094831/000162828026055187/bgcg-20260630.htm
- Grant Thornton on BlueCrest: https://www.grantthornton.co.uk/insights/salaried-member-rules-bluecrest-supreme-court/
- KPMG on BlueCrest: https://kpmg.com/uk/en/insights/tax/tmd-uk-supreme-court-issues-judgment.html
- LCH Listed Rates essentials (who gets margin offsets): https://www.lseg.com/en/post-trade/clearing/lch-services/listed-rates/essentials

- BGC earnings releases (Exhibit 99.1 to the 8-Ks) for the GAAP to adjusted earnings reconciliations, one per row in data/other_comp_charges.csv. Q4 2025: https://www.sec.gov/Archives/edgar/data/1094831/000162828026007499/bgc-20251231xexx991.htm and Q3 2025 (definition before the change): https://www.sec.gov/Archives/edgar/data/1094831/000162828025049883/bgc-2025930xexx991.htm
- BGC FY2021 10-K (the $168.6m of Insurance-sale charges): https://www.sec.gov/Archives/edgar/data/1094831/000162828022004275/bgcp-20211231.htm
- Annual revenue from SEC XBRL: https://data.sec.gov/api/xbrl/companyconcept/CIK0001094831/us-gaap/Revenues.json
- BGC FY2025 10-K (loan note, cash flow statement): https://www.sec.gov/Archives/edgar/data/1094831/000162828026013162/bgcg-20251231.htm

- Seeking Alpha consensus and peer multiples (10 Dec 2026): data/forecast_inputs.csv
- FMX Investor Day transcript (13 Oct 2026), COO Sean Windeatt on FMX's adjusted loss; Q4 2025 call, CFO Jason Hauf on fee changes. Both from Seeking Alpha transcripts.

- CME quarterly ADV from CME Group earnings releases (Exhibit 99.1), data/cme_adv.csv; VIX, OVX, 10-year yield and EUR/USD from FRED (fredgraph.csv), data/vol_quarterly.csv

- Cantor leased-employee charges, related party note in each 10-Q and 10-K: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001094831&type=10-Q
- Peer stock pay and earnings, SEC XBRL company facts: https://data.sec.gov/api/xbrl/companyfacts/CIK0001592386.json (Virtu), https://data.sec.gov/api/xbrl/companyfacts/CIK0000913760.json (StoneX), https://data.sec.gov/api/xbrl/companyfacts/CIK0001997464.json (Marex), https://data.sec.gov/api/xbrl/companyfacts/CIK0001094831.json (BGC)
- Tradition H1 2026 report: https://www.tradition.com/media/368397/CFT_HY2026_EN.pdf
- BGC quarterly guidance, earnings release exhibits 99.1: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001094831&type=8-K
- BGC and US peer consensus: Seeking Alpha estimates (S&P Global), pulled 10 Dec 2026
- TP ICAP company-compiled consensus, 11 Jun 2026: https://tpicap.com/tpicap/sites/g/files/escbpb106/files/2026-06/TP%20ICAP%20consensus_110626.pdf
- Tradition and TP ICAP forecasts: https://stockanalysis.com/quote/swx/CFT/forecast/ and https://stockanalysis.com/quote/lon/TCAP/forecast/
- TP ICAP H1 2026 interim results: https://tpicap.com/tpicap/sites/g/files/escbpb106/files/2026-08/TP%20ICAP%20H1%202026%20Interim%20results.pdf
- BGC 10-Ks FY2021-FY2025 (front-office and total headcount, loans, tax note, repurchases) and the Q3 2026 10-Q related-party note, on EDGAR
- TP ICAP FY2025 preliminary results: http://www.rns-pdf.londonstockexchange.com/rns/3680W_1-2026-3-12.pdf
- Compagnie Financiere Tradition FY2025 results release: https://tradition.com/media/365910/cft-ad_hoc_announcement_pursuant_art_53_lr-communique_des_resultats_fy_2025-en_vf.pdf
- Share prices: Nasdaq and Yahoo Finance closes for 9 Dec 2026

## Things to be careful with

- FMX's website blocks scripts, so data/fmx_weekly.csv, the snapshots and the period totals were added up in a browser from the daily CSV files. The 8 Dec contract file has every contract that had volume or open interest that day. If you want to check a day, download that day's final file (the one listed first for each date) and compare.
- FMX posts files for some US holidays. Dividing by US trading days instead of by files is what makes my totals match BGC's.
- FMX Treasury futures are not in the CFTC report at all, so I can't tell you who trades them. The 20-trader rule is the CFTC's, quoted on its COT page.
- CME's September Treasury futures volume (7.7m a day) comes from CME's rates newsletter, not a filing.
- Owner earnings use the tax rate implied by BGC's own pre- and post-tax adjusted earnings. I use $14.5m of Charity Day for every year, which is this year's number. Earlier years were a bit lower, it moves owner EPS by about a cent.
- 3% growth forever is my assumption and the value is very sensitive to it. The grid shows 2% to 4%.
- The valuation gives the futures exchange no option value. FMX's current earnings, mostly the cash Treasury platform, are already inside BGC's numbers.
- The discretion flag count reads the settlement column of each final report for 2026 (1 Jan to 8 Dec). I couldn't read FMX's rulebook, so I don't say how discretionary prices are set.
- TP ICAP's GAAP earnings include amortisation; my owner earnings don't, so the peer method flatters BGC a little.
- The FMX loss assumes the partners' share is split pro rata and that nothing else large sits in minority interest. BGC doesn't say. Hence the range.
- CME only shows its last five days of settlements, so the price comparison covers 2 to 8 Dec 2026. I converted CME's 32nds notation myself (data/cme_settlements_dec2026.csv has decimals).
- BGC's price is the Nasdaq close on 9 Dec 2026 ($11.77). Peer prices are 9-10 Dec 2026.

- The HMRC search is a plain text search of each filing's main document for "HMRC". I didn't search exhibits. The Q3 2025 "audit and litigation matters" wording and the Q3 2026 re-description are quoted from the two 10-Qs, and I'm not claiming the whole Q3 2025 reserve was the UK matter, only what the Q3 2026 10-Q says.
- The per-year figure for the UK accrual is just the total divided by eight tax years. BGC doesn't split it by year, and it doesn't disclose UK member pay, so I can't size the cost going forward.

- The other compensation charges are lumpy. I deduct the 2020-2025 average and leave out the $168.6m of 2021 charges that BGC's FY2021 10-K ties to the Insurance sale (its FY2021 release lists $116.6m of that as one-time loan forgiveness on its own line; I go with the 10-K). That's a judgement call. The script prints the stock-pay-only and actual-charges versions too, so you can pick.
- Not all of the loan book is forgivable. Some of it is advances that get repaid, and BGC doesn't split it, so I don't treat the whole book as future pay.

- The segment model is small: 23 quarters, and the trend terms include past acquisitions (especially in ECS). Credit and equities barely fit. OTC Global revenue for Q2 and Q3 2026 isn't disclosed, so I use $120m a quarter, the average of the four disclosed quarters.
- The scenario choices (driver paths, how much trend carries on, FMX multiples, probabilities) are my judgement. They're all in one CSV and one dictionary at the top of forecast_and_scenarios.py so you can change them.
- Management's $18m FMX loss is from a spoken answer at the Investor Day. I couldn't open the slide behind it, and the period it covers isn't stated in the transcript.

- peers_stock_pay.py mixes fiscal years (StoneX's ends in September) and currencies, and uses each company's last full year, not trailing numbers. BGC's 2025 GAAP earnings carry $119m of loan forgiveness and restructuring, which is why I also print its trailing figure. Virtu, StoneX and Marex aren't pure interdealer brokers; TP ICAP is the closest peer. I couldn't read Tradition's stock pay, and TP ICAP's 2024 share-based charge is 33 in its equity statement (I use the 2025 figure, 49).
- My earlier drafts scaled 2027 rates volume to Treasury debt. rates_robustness.py shows that link doesn't survive in changes, so the valuation no longer uses it.
- The segment model has been too low in every out-of-sample quarter. Read the 2027 cases as conservative on revenue.
- Peer multiples are on 2027 consensus. TP ICAP's consensus is company-compiled as at 3 November 2026 (7 analysts; FY2027 adjusted EPS 38.3p); Tradition's has three analysts. TP ICAP's adjusted EPS is put on BGC's basis with its FY2025 ratio of reported-plus-amortization to adjusted earnings (0.874). US peers' multiples are on their own adjusted EPS and aren't adjusted.
- Seeking Alpha's BGC consensus is two analysts.
- Applying the out-of-sample drift assumes BGC keeps beating its own trend as it did in 2025 and 2026; the bear case drops it.
- The drift I carry into 2027 (9.3%) is the last two out-of-sample quarters with currency taken out. BGC gives no constant-currency figures for 2025, so the 2025 misses still include currency. Using all seven quarters ex currency (10.6%) or with currency (11.1%) would raise the target to about $11.47 at most.
- The share-gain weights come from a small sample (31 year-pairs after a lead), and TP ICAP's 2023 growth is reported, not constant currency, because its constant-currency comparatives didn't extract reliably. BGC's ECS line includes acquisitions in 2023-2024.
- The model-error blocks are in-sample (sd 3.1% a year), smaller than the out-of-sample misses, most of which the drift absorbs.
- The rating label is not robust: across plausible acquired-revenue assumptions the probability that value exceeds the price runs 32%-40%, either side of the 35% SELL line. The Excel Distribution sheet, without the model error, gives 34%. Read the range, not the label.
- TP ICAP's FY2022, FY2023 and FY2024 product tables were checked line by line against the company's PDFs.
- Acquired energy revenue isn't disclosed. I assume revenue equal to each deal's consideration (OTC Global sold for about 0.7x revenue), and treat all of 2023's $71m as energy although ContiCap is emerging-markets credit. Participating RSUs in the share bridge are the period's anti-dilutive count, not a period-end figure.
- The distribution applies each historical year's change to 2026, a record year. Years that followed a 10%+ rise in rates volume give almost the same answer ($11.03). The share-gain weights (25/50/25) are my judgement and the input that moves the answer most. 2008 energy volume is the first year after the NYMEX merger. Later CME 10-Ks can restate earlier years.
- The three-statement projection holds working capital and broker-dealer balances flat; they swing by hundreds of millions with settlement timing, so projected cash is cash before working capital.
- Peer shareholder yields use basic share counts from stockanalysis.com; BGC's uses its fully diluted count.
- BGC's own soft-year multiples (2020, 2022) were also broad market sell-offs, so I show the bear at that multiple but don't use it.
- Relative growth against TP ICAP and CME is not market share. TP ICAP leans London, BGC leans US, Tradition and the rest of the market are missing, and CME is listed futures.
- The 2027 consensus revenue growth used in required_return.py is one year, not a long-run rate. That's why the script also solves for the long-run growth BGC's price needs.
- The Q4 nowcast uses two of the quarter's three months of CME volume and assumes OTC Global at $120m a quarter.

- The peer bridge compares three accounting regimes (US GAAP, IFRS, Swiss IFRS). TP ICAP's free cash flow is its own measure, less lease payments. Counts for TP ICAP and Tradition are shares in issue less treasury, with trust-held shares left in, so trust purchases count as spend. TP ICAP's 9.4m cash-settled phantom awards in 2023 are not counted as dilution.
- The tax gap repeated three years, but the structural part fell to $19m in 2025, so I don't lean on it.
- TP ICAP's 2025 share-plan grants and year-end award balances come from its annual report only (the results announcement doesn't carry them). Its cash-flow lines, revenue, pay and EPS were checked against the results announcement and the H1 2026 report.
- TP ICAP's pay ratio excluding Parameta is a range (64.2% to 66.8%) because Parameta's share of employment cost isn't disclosed.
- The 2020-2022 claims in treadmill_history.py use the diluted weighted average, not year-end counts, so the 2020 start is approximate.
- The borrow fee (0.4%) is single-sourced from the IBKR public feed as relayed by curvedtrading.com on 10 Dec 2026.
- Total pay uses each company's reported compensation line. BGC's includes broker loan amortization; TP ICAP and Tradition don't break out sign-on payments.

## Who controls BGC

Governance (data/governance_control.csv): since 6 Oct 2025 the voting shares of CFGM, Cantor's managing general partner, belong to trusts controlled by Brandon Lutnick as controlling investment trustee (bought from Howard Lutnick for $200,000). Cantor and CFGM hold about 72.5% of BGC's votes; with Brandon Lutnick and another family member 75.5% at 22 Sep 2026 (proxy). Sources: BGC Q3 2026 10-Q, FY2025 10-K, 2026 proxy statement.

## Corrections

None so far.

