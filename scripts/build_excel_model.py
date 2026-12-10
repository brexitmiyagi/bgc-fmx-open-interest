# Builds the Excel model (results/BGC-model.xlsx) with live formulas. Needs openpyxl (pip install openpyxl);
# the scenario revenues are the segment_model.py outputs before drift. Open in Excel to recalculate.
import os, openpyxl
HERE = os.path.dirname(os.path.abspath(__file__))
import csv
WT = {r["case"]: float(r["weight"]) for r in csv.DictReader(open(os.path.join(HERE, "..", "results", "scenario_weights.csv")))}
_NROWS = sum(1 for _ in csv.DictReader(open(os.path.join(HERE, "..", "results", "history_distribution.csv"))))
EXPREV = f"Distribution!$B${10 + _NROWS + 8}"
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
wb = openpyxl.Workbook()
F = "Arial"
blue = Font(name=F, color="0000FF"); black = Font(name=F); bold = Font(name=F, bold=True); green = Font(name=F, color="008000")
hdr = Font(name=F, bold=True, color="FFFFFF"); hfill = PatternFill("solid", fgColor="1F4E5F"); yel = PatternFill("solid", fgColor="FFFF00")
def head(ws, r, vals):
    for i, v in enumerate(vals, 1):
        c = ws.cell(r, i, v); c.font = hdr; c.fill = hfill; c.alignment = Alignment(horizontal="center", wrap_text=True)
def put(ws, ref, v, font=black, fmt=None, note=None, fill=None):
    c = ws[ref]; c.value = v; c.font = font
    if fmt: c.number_format = fmt
    if note: c.comment = Comment(note, "Sameer Shahzad")
    if fill: c.fill = fill
    return c
M = '$#,##0.0;($#,##0.0);"-"'; E2 = '$0.00;($0.00);"-"'; E3 = '$0.000;($0.000);"-"'; P1 = '0.0%;(0.0%);"-"'; X = '0.0"x"'

# ---------- Inputs ----------
I = wb.active; I.title = "Inputs"
I["A1"] = "BGC Group model, 10 Dec 2026. Blue = input (edit these), black = formula, green = link to another sheet. Yellow = key judgement calls."; I["A1"].font = bold
head(I, 3, ["Input", "Value", "Source / note"])
rows = [
 ("Share price ($)", 11.77, "0.00", "Nasdaq close 9 Dec 2026"),
 ("Fully diluted shares (m)", 492.213, "0.0", "Q3 2026 release, adjusted-earnings share count"),
 ("Adjusted tax rate", 0.111, P1, "Trailing four quarters: post-tax $687.6m / pre-tax $773.8m"),
 ("Statutory tax for excluded items", 0.25, P1, "Items the adjusted tax line doesn't already deduct"),
 ("Operating leverage: intercept per quarter ($m)", -16.1269, M, "Fitted: quarterly pre-tax AE = a0 + a1 x revenue, 2022-2026 (segment_model.py)"),
 ("Operating leverage: incremental margin", 0.248957, P1, "Fitted 2022-2026"),
 ("Stock pay 2027 ($m)", 340, M, "My assumption: middle of the 2023-trailing range $325m-$365m"),
 ("Loan forgiveness, average ($m, gross)", 7.2, M, "2020-2025 average excluding Insurance-sale charges"),
 ("Charity Day ($m)", 14.5, M, "Q3 2026 release"),
 ("Restructuring, average ($m)", 23.7, M, "2020-2025 average of excluded comp charges less loan forgiveness"),
 ("Other revenue per quarter ($m)", 28.8, M, "2026 Q1-Q3 total less brokerage and data"),
 ("After-tax acquired amortization per share ($)", 0.065, E3, "Trailing four quarters $42.6m x 0.75 / shares"),
 ("FMX 2026 run-rate revenue ($m)", 122.0, M, "Q3 2026 FMX revenue $30.5m x 4"),
 ("FMX 2026 loss, adjusted basis ($m)", -18.0, M, "FMX Investor Day, 13 Oct 2026"),
 ("FMX partners' share", 0.2575, P1, "BGC 10-Q"),
 ("Out-of-sample drift (base and bull)", round(float(open(os.path.join(HERE, "..", "results", "model_drift.txt")).read()), 4), P1, "model_backtest.py: last two out-of-sample quarters ex currency (all seven with currency: 11.1%). Try 0% and 11.1%."),
 ("Peer multiple, 2027 comparable EPS", None, X, "Midpoint of TP ICAP and Tradition (Peers sheet)"),
 ("Dividend per year ($)", 0.08, E2, "$0.02 a quarter"),
 ("10-year Treasury", 0.0501, P1, "Treasury par curve 8 Dec 2026"),
 ("Beta", 0.837209, "0.00", "Seeking Alpha 24-month beta"),
 ("Equity risk premium", 0.0462, P1, "Damodaran implied ERP, 1 Dec 2026"),
 ("Long-run growth", 0.03, P1, "My assumption"),
 ("Weight: bear", WT["bear"], P1, "scenario_history.py: CME rates volume fell as far as the bear case in 3 of 17 years, rounded"),
 ("Weight: base", WT["base"], P1, "The remainder"),
 ("Weight: bull", WT["bull"], P1, "My judgement: needs share gains at full pace"),
]
for i, (n, v, fmt, note) in enumerate(rows, 4):
    I.cell(i, 1, n).font = black
    put(I, f"B{i}", v, blue, fmt); I.cell(i, 3, note).font = black
for r in (19, 20, 26, 27, 28): I[f"B{r}"].fill = yel
put(I, "B20", "=Peers!D8", green, X)
I["A30"] = "CAPM cost of equity"; put(I, "B30", "=B22+B23*B24", black, P1)
N = {n: f"Inputs!$B${i}" for i, (n, *_ ) in enumerate(rows, 4)}
nm = lambda k: N[k]
I.column_dimensions["A"].width = 44; I.column_dimensions["B"].width = 14; I.column_dimensions["C"].width = 90

# ---------- Peers ----------
Pe = wb.create_sheet("Peers")
head(Pe, 1, ["Company", "Price", "2027 consensus EPS", "2027 P/E", "Basis factor", "P/E on BGC's basis", "Group", "Source"])
peers = [
 ("TP ICAP", 334.438, 38.3, 0.874, "interdealer", "Price GBp 10 Dec; company-compiled consensus 3 Nov 2026, 7 analysts (adj. basic EPS, p); factor = FY2025 (reported + after-tax acq. amortization)/adjusted = (186+0.75*40)/247"),
 ("Compagnie Financiere Tradition", 245.0, 19.72, 1.0, "interdealer", "Price CHF 10 Dec; stockanalysis.com (S&P Global), 3 analysts"),
 ("Tradeweb", 129.29, 4.723, None, "US bracket", "Seeking Alpha consensus, 9 Dec price"),
 ("MarketAxess", 165.99, 8.66, None, "US bracket", "Seeking Alpha consensus"),
 ("Virtu Financial", 62.59, 7.389, None, "US bracket", "Seeking Alpha consensus"),
 ("Marex Group", 67.84, 7.214, None, "US bracket", "Seeking Alpha consensus"),
]
for i, (n, p, e, f, g, s) in enumerate(peers, 2):
    Pe.cell(i, 1, n).font = black
    put(Pe, f"B{i}", p, blue, "0.00"); put(Pe, f"C{i}", e, blue, "0.000")
    put(Pe, f"D{i}", f"=B{i}/C{i}", black, X)
    if f is not None:
        put(Pe, f"E{i}", f, blue, "0.000"); put(Pe, f"F{i}", f"=D{i}/E{i}", black, X)
    Pe.cell(i, 7, g).font = black; Pe.cell(i, 8, s).font = black
Pe["A8"] = "Interdealer midpoint (used)"; Pe["A8"].font = bold; put(Pe, "D8", "=AVERAGE(F2:F3)", black, X)
for c, w in zip("ABCDEFGH", (30, 10, 12, 10, 10, 12, 12, 110)): Pe.column_dimensions[c].width = w

# ---------- Scenarios ----------
S = wb.create_sheet("Scenarios")
head(S, 1, ["Line", "Bear", "Base", "Bull", "Note"])
lines = [
 ("Segment model brokerage + data revenue, no drift ($m)", [3058.5, 3251.1, 3459.0], M, "segment_model.py output before drift (bear 3,058.5; base 3,251.1; bull 3,459.0)"),
 ("Drift applied (1 = yes)", [0, 1, 1], "0", "Bear is the year share gains stop"),
 ("FMX fees ($m)", [0, 0, 10], M, "Bull assumes FMX starts charging"),
 ("FMX revenue growth", [0.10, 0.25, 0.40], P1, ""),
 ("FMX value multiple (x revenue)", [2.0, 3.9, 11.3], X, "2x; partners' effective entry price; Tradeweb"),
 ("BGC's FMX stake", [0.7425, 0.6395, 0.6395], P1, "Partners earn up to 10.3% more in base and bull"),
]
for i, (n, vals, fmt, note) in enumerate(lines, 2):
    S.cell(i, 1, n).font = black
    for j, v in enumerate(vals): put(S, f"{'BCD'[j]}{i}", v, blue, fmt)
    S.cell(i, 5, note).font = black
f = {}
calc = [
 ("2027 revenue ($m)", "={c}2*(1+{c}3*" + nm("Out-of-sample drift (base and bull)") + ")+4*" + nm("Other revenue per quarter ($m)") + "+{c}4", M),
 ("Pre-tax adjusted earnings ($m)", "=4*" + nm("Operating leverage: intercept per quarter ($m)") + "+" + nm("Operating leverage: incremental margin") + "*({c}8-{c}4)+0.6*{c}4", M),
 ("FMX revenue ($m)", "=" + nm("FMX 2026 run-rate revenue ($m)") + "*(1+{c}5)+{c}4", M),
 ("FMX pre-tax result ($m)", "=" + nm("FMX 2026 loss, adjusted basis ($m)") + "+0.6*({c}10-" + nm("FMX 2026 run-rate revenue ($m)") + ")", M),
 ("Post-tax adjusted earnings ($m)", "=({c}9-" + nm("FMX partners' share") + "*{c}11)*(1-" + nm("Adjusted tax rate") + ")", M),
 ("Adjusted EPS ($)", "={c}12/" + nm("Fully diluted shares (m)"), E2),
 ("Owner earnings ($m)", "={c}12-" + nm("Stock pay 2027 ($m)") + "-" + nm("Loan forgiveness, average ($m, gross)") + "-(" + nm("Charity Day ($m)") + "+" + nm("Restructuring, average ($m)") + ")*(1-" + nm("Statutory tax for excluded items") + ")", M),
 ("Owner earnings ex FMX ($m)", "={c}14-(1-" + nm("FMX partners' share") + ")*{c}11*(1-" + nm("Adjusted tax rate") + ")", M),
 ("Comparable EPS ($)", "={c}15/" + nm("Fully diluted shares (m)") + "+" + nm("After-tax acquired amortization per share ($)"), E3),
 ("Broker value at peer multiple ($)", "={c}16*" + nm("Peer multiple, 2027 comparable EPS"), E2),
 ("FMX value ($)", "={c}6*{c}10*{c}7/" + nm("Fully diluted shares (m)"), E2),
 ("Value per share ($)", "={c}17+{c}18", E2),
]
for i, (n, frm, fmt) in enumerate(calc, 8):
    S.cell(i, 1, n).font = bold if n.startswith("Value") else black
    for c in "BCD": put(S, f"{c}{i}", frm.format(c=c), black, fmt)
S["A21"] = "Weighted value ($)"; put(S, "B21", "=" + nm("Weight: bear") + "*B19+" + nm("Weight: base") + "*C19+" + nm("Weight: bull") + "*D19", black, E2)
S["A22"] = "12-month target ($)"; S["A22"].font = bold; put(S, "B22", "=B21*(1+Inputs!$B$30)-" + nm("Dividend per year ($)"), black, E2, fill=yel)
S["A23"] = "Weighted value vs price (three-case view only; the rating comes from the probability rule on Valuation)"; put(S, "B23", "=B21/" + nm("Share price ($)") + "-1", black, P1)
S["A24"] = "Price vs target"; put(S, "B24", "=" + nm("Share price ($)") + "/B22-1", black, P1)
S["A25"] = "Downside to bear / upside to bull"; put(S, "B25", "=B19/" + nm("Share price ($)") + "-1", black, P1); put(S, "D25", "=D19/" + nm("Share price ($)") + "-1", black, P1)
S["A26"] = "Multiple implied by the price (base, ex FMX)"; put(S, "B26", "=(" + nm("Share price ($)") + "-C18)/C16", black, X)
S["A27"] = "Implied return at the price (base, 3% growth)"; put(S, "B27", "=1/B26+" + nm("Long-run growth"), black, P1)
S["A28"] = "CAPM cross-check: owner earnings ex FMX at 1/(r-g), weighted target ($)"
put(S, "B28", "=(" + nm("Weight: bear") + "*(B15/" + nm("Fully diluted shares (m)") + "/(Inputs!$B$30-" + nm("Long-run growth") + ")+B18)+" + nm("Weight: base") + "*(C15/" + nm("Fully diluted shares (m)") + "/(Inputs!$B$30-" + nm("Long-run growth") + ")+C18)+" + nm("Weight: bull") + "*(D15/" + nm("Fully diluted shares (m)") + "/(Inputs!$B$30-" + nm("Long-run growth") + ")+D18))*(1+Inputs!$B$30)-" + nm("Dividend per year ($)"), black, E2)
S.column_dimensions["A"].width = 52
for c in "BCD": S.column_dimensions[c].width = 13
S.column_dimensions["E"].width = 70

# ---------- Multiple grid ----------
G = wb.create_sheet("Multiple grid")
head(G, 1, ["Multiple of 2027 comparable EPS", "Base-case value ($)", "Target if all cases at this multiple ($)"])
for i, m in enumerate(range(9, 18), 2):
    put(G, f"A{i}", m, blue, X)
    put(G, f"B{i}", f"=Scenarios!$C$16*A{i}+Scenarios!$C$18", green, E2)
    put(G, f"C{i}", f"=(" + nm("Weight: bear") + f"*(Scenarios!$B$16*A{i}+Scenarios!$B$18)+" + nm("Weight: base") + f"*(Scenarios!$C$16*A{i}+Scenarios!$C$18)+" + nm("Weight: bull") + f"*(Scenarios!$D$16*A{i}+Scenarios!$D$18))*(1+Inputs!$B$30)-" + nm("Dividend per year ($)"), black, E2)
for c, w in zip("ABC", (32, 20, 36)): G.column_dimensions[c].width = w

# ---------- Quarterly ----------
Q = wb.create_sheet("Quarterly")
head(Q, 1, ["Quarter", "Revenue ($m)", "Pre-tax adj. earnings ($m)", "Post-tax adj. earnings ($m)", "Adj. EPS ($)", "Street revenue ($m)", "Street EPS ($)", "Mine vs Street (revenue)", "Note"])
act = [("1Q2026", 955.5, 232.1, 201.1, 0.41, 923.4, 0.405), ("2Q2026", 845.5, 192.9, 171.0, 0.35, 812.8, 0.335), ("3Q2026", 832.6, 187.5, 165.9, 0.34, 824.8, 0.335)]
for i, (q, r, p, pt, e, sr, se) in enumerate(act, 2):
    Q.cell(i, 1, q).font = black
    for col, v, fmt in (("B", r, M), ("C", p, M), ("D", pt, M), ("E", e, E2), ("F", sr, M), ("G", se, E3)): put(Q, f"{col}{i}", v, blue, fmt)
    put(Q, f"H{i}", f"=B{i}/F{i}-1", black, P1); Q.cell(i, 9, "Actual (BGC release); Street = Seeking Alpha consensus at the time").font = black
est = [("4Q2026", 846.6, 0.345), ("1Q2027", 926.8, 0.39), ("2Q2027", 918.4, 0.39), ("3Q2027", 910.6, 0.385), ("4Q2027", 937.9, 0.40)]
for i, (q, sr, se) in enumerate(est, 5):
    Q.cell(i, 1, q).font = black
    put(Q, f"F{i}", sr, blue, M); put(Q, f"G{i}", se, blue, E3)
    if q == "4Q2026":
        put(Q, f"B{i}", 856, blue, M, note="nowcast_q4_2026.py: October-November CME volumes, quarter-to-date VIX and OVX"); Q.cell(i, 9, "My estimate (model nowcast)").font = black
    else:
        put(Q, f"B{i}", f"=" + EXPREV + f"*F{i}/SUM($F$6:$F$9)", green, M); Q.cell(i, 9, "My probability-weighted year spread in the Street's quarterly pattern").font = black
    put(Q, f"C{i}", f"=" + nm("Operating leverage: intercept per quarter ($m)") + f"+" + nm("Operating leverage: incremental margin") + f"*B{i}", black, M)
    put(Q, f"D{i}", f"=C{i}*(1-" + nm("Adjusted tax rate") + ")", black, M)
    put(Q, f"E{i}", f"=D{i}/" + nm("Fully diluted shares (m)"), black, E3)
    put(Q, f"H{i}", f"=B{i}/F{i}-1", black, P1)
Q["A10"] = "2027"; Q["A10"].font = bold
for col, fmt in (("B", M), ("C", M), ("D", M), ("E", E3), ("F", M), ("G", E3)): put(Q, f"{col}10", f"=SUM({col}6:{col}9)", black, fmt)
put(Q, "H10", "=B10/F10-1", black, P1)
Q["A12"] = "Quarterly EPS excludes FMX's result (about zero in the base case)."; Q["A12"].font = black
for c, w in zip("ABCDEFGHI", (10, 13, 16, 16, 10, 14, 12, 14, 60)): Q.column_dimensions[c].width = w


# ---------- Distribution ----------
R_ = os.path.join(HERE, "..", "results"); D_ = os.path.join(HERE, "..", "data")
DI = wb.create_sheet("Distribution")
DI["A1"] = "2027 value from history: 17 years of activity changes (CME volumes, VIX, OVX) x 3 share-gain paths. Revenue and comparable EPS per row come from history_distribution.py."; DI["A1"].font = bold
SWX = {r["path"]: float(r["weight"]) for r in csv.DictReader(open(os.path.join(R_, "share_gain_weights.csv")))}
for r_, (lab, v, note) in enumerate([("Weight: gains stop", SWX["stop"], "share_gain_persistence.py: BGC failed to lead again in 26% of year-pairs after a lead"), ("Weight: half the trend + drift", SWX["half"], "Led again, by less"), ("Weight: full trend + drift", SWX["continue"], "Led again, by as much or more")], 3):
    DI.cell(r_, 1, lab).font = black; put(DI, f"B{r_}", v, blue, P1, fill=yel); DI.cell(r_, 3, note).font = black
DI["A6"] = "Multiple if gains stop (TP ICAP)"; put(DI, "B6", "=Peers!$F$2", green, X)
DI["A7"] = "Multiple if gains slow (midpoint)"; put(DI, "B7", "=Inputs!$B$20", green, X)
DI["A8"] = "Multiple if gains continue (Tradition)"; put(DI, "B8", "=Peers!$F$3", green, X)
DI["A9"] = "Value adjustment for already-expensed unearned awards (520m vs 492m shares)"; put(DI, "B9", round(float(open(os.path.join(R_, "dilution_factor.txt")).read()), 4), blue, "0.000", note="dilution_adjustment.py: 61.3m non-participating RSUs x 49% already expensed x 93.7% expected to vest (1.9% a year forfeitures over 3.34 years) = 28.2m shares; contingent acquisition shares excluded")
head(DI, 10, ["Activity year", "Share-gain path", "CME rates change", "Revenue 2027 ($m)", "Comparable EPS ($)", "FMX value ($)", "Value ($)", "Probability", "Above price?"])
FMXV = {r["case"]: float(r["fmx_value"]) for r in csv.DictReader(open(os.path.join(R_, "scenarios_2027.csv")))}
pmap = {"stop": ("B3", "bear", "B6"), "half": ("B4", "base", "B7"), "continue": ("B5", "bull", "B8")}
rows_ = list(csv.DictReader(open(os.path.join(R_, "history_distribution.csv"))))
for i, r in enumerate(rows_, 11):
    put(DI, f"A{i}", int(r["activity_year"]), black); DI.cell(i, 2, r["share_path"]).font = black
    put(DI, f"C{i}", float(r["cme_rates_change"]), blue, P1); put(DI, f"D{i}", float(r["revenue_2027_m"]), blue, M)
    put(DI, f"E{i}", float(r["comparable_eps_2027"]), blue, E3); put(DI, f"F{i}", FMXV[pmap[r["share_path"]][1]], blue, E2)
    mref = pmap[r["share_path"]][2]; put(DI, f"G{i}", f"=(E{i}*${mref[0]}${mref[1:]}+F{i})*$B$9", black, E2); put(DI, f"H{i}", f"=${pmap[r['share_path']][0][0]}${pmap[r['share_path']][0][1:]}/17", black, P1)
    put(DI, f"I{i}", f"=IF(G{i}>" + nm("Share price ($)") + ",1,0)", black, "0")
last = 10 + len(rows_)
DI[f"A{last + 2}"] = "Expected value ($)"; put(DI, f"B{last + 2}", f"=SUMPRODUCT(G11:G{last},H11:H{last})", black, E2, fill=yel)
DI[f"A{last + 3}"] = "Expected value vs price"; put(DI, f"B{last + 3}", f"=B{last + 2}/" + nm("Share price ($)") + "-1", black, P1)
DI[f"A{last + 4}"] = "Probability value above price"; put(DI, f"B{last + 4}", f"=SUMPRODUCT(I11:I{last},H11:H{last})", black, P1)
DI[f"A{last + 5}"] = "12-month target ($): expected value plus a year at cost of equity, less dividend"; put(DI, f"B{last + 5}", f"=B{last + 2}*(1+Inputs!$B$30)-" + nm("Dividend per year ($)"), black, E2, fill=yel)
DI[f"A{last + 6}"] = "Expected 12-month total return"; put(DI, f"B{last + 6}", f"=(B{last + 5}+" + nm("Dividend per year ($)") + ")/" + nm("Share price ($)") + "-1", black, P1)
DI[f"A{last + 7}"] = "Rating on these 51 outcomes (SELL below 35% probability, BUY above 65%); the rating with model error is on Valuation"; put(DI, f"B{last + 7}", f'=IF(B{last + 4}>0.65,"BUY",IF(B{last + 4}<0.35,"SELL","HOLD"))', black)
DI[f"A{last + 8}"] = "Probability-weighted 2027 revenue ($m)"; put(DI, f"B{last + 8}", f"=SUMPRODUCT(D11:D{last},H11:H{last})", black, M)
EVROW = last + 2; EXPREV = f"Distribution!$B${last + 8}"
for c, w in zip("ABCDEFGHI", (58, 16, 14, 16, 16, 12, 10, 11, 11)): DI.column_dimensions[c].width = w


# ---------- Valuation ----------
VA = wb.create_sheet("Valuation")
VS = {r["metric"]: r["value"] for r in csv.DictReader(open(os.path.join(R_, "distribution_summary.csv")))}
VA["A1"] = "Valuation and rating. The Distribution sheet has the 51 outcomes without the model's error; the Python run adds it (816 outcomes)."; VA["A1"].font = bold
VA["A3"] = "Expected value, 51 outcomes ($)"; put(VA, "B3", f"=Distribution!$B${EVROW}", green, E2)
VA["A4"] = "Probability value above price, 51 outcomes"; put(VA, "B4", f"=Distribution!$B${EVROW + 2}", green, P1)
VA["A6"] = "Expected value, 816 outcomes incl. model error ($)"; put(VA, "B6", float(VS["expected_value"]), blue, E2, note="results/distribution_summary.csv")
VA["A7"] = "Probability value above price, 816 outcomes"; put(VA, "B7", float(VS["p_above_price"]), blue, P1)
VA["A8"] = "10th / 90th percentile ($)"; put(VA, "B8", float(VS["p10"]), blue, E2); put(VA, "C8", float(VS["p90"]), blue, E2)
VA["A9"] = "Rating rule: SELL below 35%, BUY above 65%"; put(VA, "B9", '=IF(B7>0.65,"BUY",IF(B7<0.35,"SELL","HOLD"))', black, fill=yel)
VA["A10"] = "12-month target ($)"; put(VA, "B10", "=B6*(1+Inputs!$B$30)-" + nm("Dividend per year ($)"), black, E2)
VA["A11"] = "SELL above / BUY below ($)"; put(VA, "B11", float(VS["sell_above"]), blue, E2); put(VA, "C11", float(VS["buy_below"]), blue, E2)
VA.column_dimensions["A"].width = 56; VA.column_dimensions["B"].width = 14; VA.column_dimensions["C"].width = 12

# ---------- Statements ----------
STS = wb.create_sheet("Statements")
STS["A1"] = "Condensed three statements ($m). History from 10-K/10-Q (blue). 2027E from the assumptions below; working capital and broker-dealer balances held flat."; STS["A1"].font = bold
ass = [("2027 revenue ($m)", "=" + EXPREV, M, "Probability-weighted, Distribution sheet"),
       ("Equity-based comp ($m)", "=" + nm("Stock pay 2027 ($m)") if "Stock pay 2027 ($m)" in N else 340, M, "Held near the 2023-TTM range"),
       ("Acquired intangible amortization ($m)", 39.0, M, "FY2025 10-K: expected next 12 months"),
       ("Other excluded items ($m)", 45.4, M, "Charity Day 14.5 + restructuring avg 23.7 + loan forgiveness avg 7.2"),
       ("GAAP tax rate", 0.3144, P1, "FY2025: 67.2 / 213.7"),
       ("Other D&A ($m)", 67.8, M, "FY2025 D&A 103.3 less acquired amortization 35.5"),
       ("Employee loan amortization ($m)", 95.0, M, "loan_vintage.py: today's book at the 2023-26 average rate"),
       ("Net cash lent to employees ($m)", 161.5, M, "Average of 2025 and 9M 2026 annualized"),
       ("Capex: fixed assets + software ($m)", 97.9, M, "9M 2026 annualized"),
       ("Equity-award redemptions ($m)", 151.3, M, "9M 2026 annualized ('redemption and repurchase of equity awards')"),
       ("Buybacks ($m)", 314.8, M, "9M 2026 annualized"),
       ("Dividends ($m)", 39.0, M, "$0.08 a share; FY2025 paid $39.0m")]
head(STS, 3, ["Assumption (2027E)", "Value", "Source"])
for i, (n, v, fmt, note) in enumerate(ass, 4):
    STS.cell(i, 1, n).font = black; put(STS, f"B{i}", v, green if isinstance(v, str) else blue, fmt); STS.cell(i, 3, note).font = black
A_ = {n: f"$B${i}" for i, (n, *_r) in enumerate(ass, 4)}
STD = {r["line"]: r for r in csv.DictReader(open(os.path.join(D_, "bgc_statements.csv")))}
head(STS, 17, ["Income and cash flow", "FY2023", "FY2024", "FY2025", "9M2026", "2027E", "Source"])
lines_ = [("Revenue", "revenue", f"={A_['2027 revenue ($m)']}"),
          ("Adjusted pre-tax earnings", None, f"=4*" + nm("Operating leverage: intercept per quarter ($m)") + "+" + nm("Operating leverage: incremental margin") + f"*F18"),
          ("GAAP pre-tax income", "gaap_pretax", f"=F19-{A_['Equity-based comp ($m)']}-{A_['Acquired intangible amortization ($m)']}-{A_['Other excluded items ($m)']}"),
          ("Income tax", "income_tax", f"=F20*{A_['GAAP tax rate']}"),
          ("Consolidated net income", "consolidated_net_income", "=F20-F21"),
          ("Cash from operations (2027E before working capital)", "cfo", f"=F22+{A_['Equity-based comp ($m)']}+{A_['Other D&A ($m)']}+{A_['Acquired intangible amortization ($m)']}+{A_['Employee loan amortization ($m)']}-{A_['Net cash lent to employees ($m)']}"),
          ("Capex: fixed assets + software", None, f"={A_['Capex: fixed assets + software ($m)']}"),
          ("Free cash flow", None, "=F23-F24"),
          ("Dividends", "dividends", f"={A_['Dividends ($m)']}"),
          ("Buybacks", "buybacks", f"={A_['Buybacks ($m)']}"),
          ("Equity-award redemptions", "equity_award_redemptions", f"={A_['Equity-award redemptions ($m)']}"),
          ("Free cash flow less dividends, buybacks and award redemptions", None, "=F25-F26-F27-F28")]
adjh = {"FY2023": 442.9, "FY2024": 517.4, "FY2025": 650.3, "9M2026": 612.5}
for i, (lab, key, frm) in enumerate(lines_, 18):
    STS.cell(i, 1, lab).font = bold if lab in ("Free cash flow",) else black
    for j, col in enumerate(["FY2023", "FY2024", "FY2025", "9M2026"]):
        ref = f"{'BCDE'[j]}{i}"
        if key and STD[key][col]: put(STS, ref, float(STD[key][col]), blue, M)
        elif lab == "Adjusted pre-tax earnings": put(STS, ref, adjh[col], blue, M)
        elif lab.startswith("Capex"): put(STS, ref, float(STD["capex_fixed_assets"][col]) + float(STD["capex_software"][col]), blue, M)
        elif lab == "Free cash flow": put(STS, ref, f"={'BCDE'[j]}23-{'BCDE'[j]}24", black, M)
        elif lab.startswith("Free cash flow less"): put(STS, ref, f"={'BCDE'[j]}25-{'BCDE'[j]}26-{'BCDE'[j]}27-{'BCDE'[j]}28", black, M)
    put(STS, f"F{i}", frm, black, M)
    STS.cell(i, 7, (STD[key]["source"] if key else "")).font = black
BSD = {r["line"]: r for r in csv.DictReader(open(os.path.join(D_, "bgc_balance_sheet.csv")))}
head(STS, 31, ["Balance sheet", "2023-12-31", "2024-12-31", "2025-12-31", "2026-09-30", "", "Source"])
for i, key in enumerate(["cash", "receivables_from_broker_dealers", "employee_loans", "goodwill", "total_assets", "debt", "total_liabilities", "equity_incl_nci", "nci"], 32):
    STS.cell(i, 1, key.replace("_", " ")).font = black
    for j, col in enumerate(["2023-12-31", "2024-12-31", "2025-12-31", "2026-09-30"]): put(STS, f"{'BCDE'[j]}{i}", float(BSD[key][col]), blue, M)
    STS.cell(i, 7, BSD[key]["source"]).font = black
STS["A42"] = "Check: assets - liabilities - equity"; 
for c in "BCDE": put(STS, f"{c}42", f"={c}36-{c}38-{c}39", black, M)
STS["A44"] = "Debt (FY2025 10-K): revolver $240.0m drawn (Sep 2026), extended to 15 May 2030; 8.000% notes $347.6m May 2028; 6.600% $496.5m Jun 2029; 6.150% $693.8m Apr 2030."; STS["A44"].font = black
STS["A45"] = "three_statement_model.py rolls the balance sheet forward through Q4 2026 and 2027 and checks it balances."; STS["A45"].font = black
for c, w in zip("ABCDEFG", (52, 12, 12, 12, 12, 12, 80)): STS.column_dimensions[c].width = w

# ---------- Sensitivity ----------
SE = wb.create_sheet("Sensitivity")
head(SE, 1, ["Input moved (others held)", "Range", "Expected value at low ($)", "Expected value at high ($)", "Swing ($)"])
for i, r in enumerate(csv.DictReader(open(os.path.join(R_, "sensitivity_tornado.csv"))), 2):
    SE.cell(i, 1, r["input"]).font = black; SE.cell(i, 2, r["range"]).font = black
    put(SE, f"C{i}", float(r["low_value"]), blue, E2); put(SE, f"D{i}", float(r["high_value"]), blue, E2); put(SE, f"E{i}", f"=D{i}-C{i}", black, E2)
for c, w in zip("ABCDE", (52, 22, 22, 22, 12)): SE.column_dimensions[c].width = w

# ---------- Estimate history ----------
EH = wb.create_sheet("Estimate history")
head(EH, 1, ["Draft", "Date", "Rating", "12-month target ($)", "Value today ($)", "2027 revenue ($m)", "2027 adj. EPS ($)", "What changed"])
for i, r in enumerate(csv.DictReader(open(os.path.join(D_, "estimate_history.csv"))), 2):
    for j, k in enumerate(["draft", "date", "rating", "target_12m", "value_today", "base_or_expected_revenue_2027_m", "base_or_expected_adj_eps_2027", "method_change"], 1):
        v = r[k]; c = EH.cell(i, j, float(v) if v and k in ("target_12m", "value_today", "base_or_expected_revenue_2027_m", "base_or_expected_adj_eps_2027") else v); c.font = blue if j in (4, 5, 6, 7) else black
        if j in (4, 5, 7): c.number_format = E2
        if j == 6: c.number_format = M
EH.cell(10, 1, "None of these drafts was published; this is how my numbers moved while I built the piece.").font = black
for c, w in zip("ABCDEFGH", (8, 12, 8, 16, 14, 16, 14, 90)): EH.column_dimensions[c].width = w

# ---------- Notes ----------
Nt = wb.create_sheet("Read me")
for i, l in enumerate([
 "BGC Group (BGC) model behind my Seeking Alpha piece, 10 Dec 2026. Not investment advice.",
 "Edit blue cells on Inputs, Peers and Scenarios; everything else recalculates.",
 "Yellow cells are the judgement calls: drift, peer multiple, weights and the target.",
 "Revenue by case comes from the Python segment model (repo bgc-fmx-open-interest, scripts/segment_model.py); the drift is applied here so you can change it.",
 "Comparable EPS = owner earnings (after all stock pay and average excluded comp charges) excluding FMX, plus after-tax acquired amortization: the basis TP ICAP and Tradition report on.",
 "Sources for every input are in column C of Inputs and column H of Peers."], 1):
    Nt.cell(i, 1, l).font = bold if i == 1 else black
Nt.column_dimensions["A"].width = 140
wb.move_sheet("Read me", offset=-(len(wb.sheetnames) - 1))
wb.save(os.path.join(HERE, "..", "results", "BGC-model.xlsx"))
print("saved")
