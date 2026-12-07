# -*- coding: utf-8 -*-
# ASCII-only builder: writes the five-factor notebook to the remote workspace.
import json, os

CODE = r'''
import datetime, os, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from bigquant import dai

START_DATE = "2021-02-01"
_today = datetime.date.today().isoformat()
_latest = dai.query("SELECT MAX(date) AS date FROM trading_days WHERE market_code='CN'",
    filters={"date": ["2015-01-01", _today]}).df()["date"][0]
END_DATE = str(_latest)[:10]

ME_SQL = ("WITH td AS (SELECT date FROM trading_days WHERE market_code='CN' AND date >= DATE '" + START_DATE + "' AND date <= DATE '" + END_DATE + "'),"
 " lab AS (SELECT date, MAX(date) OVER (PARTITION BY strftime(date,'%Y-%m')) AS me FROM td)"
 " SELECT DISTINCT me AS date FROM lab WHERE date=me ORDER BY date")
me_df = dai.query(ME_SQL, filters={"date": [START_DATE, END_DATE]}).df()
me_list = sorted({str(pd.Timestamp(d))[:10] for d in me_df["date"]})
print("months:", len(me_list), me_list[:3], "...", me_list[-2:])

date_in = ",\n      ".join("'" + d + "'" for d in me_list)
PANEL_SQL = ("SELECT date, instrument, close, pe_ttm, net_cffoa_ttm, net_profit_ttm,"
 " inventory_turnover_ttm, accounts_receivable_turnover_ttm, fcff_ttm, total_market_cap"
 " FROM cn_stock_prefactors WHERE date IN (\n      " + date_in + "\n )"
 " AND st_status=0 AND is_risk_warning=0 AND suspended=0 AND list_days>365"
 " AND close>0 AND line_price_limit=0 AND total_market_cap IS NOT NULL")
raw = dai.query(PANEL_SQL, filters={"date": [START_DATE, END_DATE]}).df()
raw["date"] = pd.to_datetime(raw["date"])
print("raw rows:", len(raw), " stocks:", raw["instrument"].nunique(), " months:", raw["date"].nunique())

def stats(s, name, n):
    s = pd.to_numeric(s, errors="coerce").dropna()
    print(name, "n=", len(s), "miss=", round(1 - len(s) / n, 4),
          "mean=", round(s.mean(), 4), "median=", round(s.median(), 4),
          "std=", round(s.std(ddof=1), 4), "p1=", round(s.quantile(0.01), 4),
          "p99=", round(s.quantile(0.99), 4))

raw["f1_low_valuation"] = np.where(raw["pe_ttm"] > 0, raw["pe_ttm"], np.nan)
stats(raw["f1_low_valuation"], "f1_low_valuation(PE_TTM)", len(raw))
raw["f2_low_price"] = pd.to_numeric(raw["close"], errors="coerce")
stats(raw["f2_low_price"], "f2_low_price(close)", len(raw))
_np = pd.to_numeric(raw["net_profit_ttm"], errors="coerce")
_cf = pd.to_numeric(raw["net_cffoa_ttm"], errors="coerce")
raw["f3_cash_content"] = np.where(_np > 0, _cf / _np.replace(0, np.nan), np.nan)
stats(raw["f3_cash_content"], "f3_cash_content(cfoa/profit)", len(raw))
_inv = pd.to_numeric(raw["inventory_turnover_ttm"], errors="coerce")
_rec = pd.to_numeric(raw["accounts_receivable_turnover_ttm"], errors="coerce")
raw["_ir"] = _inv.groupby(raw["date"]).rank(pct=True)
raw["_rr"] = _rec.groupby(raw["date"]).rank(pct=True)
raw["f4_oper_efficiency"] = (raw["_ir"] + raw["_rr"]) / 2
stats(raw["f4_oper_efficiency"], "f4_oper_efficiency(rank avg)", len(raw))
_mc = pd.to_numeric(raw["total_market_cap"], errors="coerce")
_fcf = pd.to_numeric(raw["fcff_ttm"], errors="coerce")
raw["f5_fcf_yield"] = np.where(_mc > 0, _fcf / _mc.replace(0, np.nan), np.nan)
stats(raw["f5_fcf_yield"], "f5_fcf_yield(FCFF/mcap)", len(raw))

close_w = raw.pivot_table(index="date", columns="instrument", values="close")
ret_fwd_w = (close_w.shift(-1) / close_w - 1).clip(-0.9, 3.0)
ret_now_w = (close_w / close_w.shift(1) - 1).clip(-0.9, 3.0)
rn = ret_fwd_w.stack().rename("ret_fwd").reset_index()
rn["date"] = pd.to_datetime(rn["date"])
rn2 = ret_now_w.stack().rename("ret_now").reset_index()
rn2["date"] = pd.to_datetime(rn2["date"])

FC = ["f1_low_valuation", "f2_low_price", "f3_cash_content",
      "f4_oper_efficiency", "f5_fcf_yield"]
panel = raw[["date", "instrument"] + FC].merge(rn, on=["date", "instrument"], how="left")
panel = panel.merge(rn2, on=["date", "instrument"], how="left")
panel = panel.sort_values(["date", "instrument"]).reset_index(drop=True)
print("panel shape:", panel.shape, " months:", panel["date"].nunique(),
      " range:", panel["date"].min().date(), "~", panel["date"].max().date(),
      " stocks:", panel["instrument"].nunique())

OUT = "/home/aiuser/work"
CSV_PATH = os.path.join(OUT, "fivefactor_panel.csv")
panel.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")
sz = os.path.getsize(CSV_PATH)
print("CSV:", CSV_PATH, "bytes:", sz)
for c in FC + ["ret_fwd", "ret_now"]:
    print("cov", c, panel[c].notna().sum(), "/", len(panel),
          "=", round(panel[c].notna().mean(), 4))

readme = """# Five-factor monthly panel README

Columns: date, instrument, f1_low_valuation, f2_low_price, f3_cash_content, f4_oper_efficiency, f5_fcf_yield, ret_fwd, ret_now.

date=T is the rebalance month. ret_fwd is the T->T+1 monthly return. ret_now is the T-1->T monthly return (one month shifted relative to ret_fwd).
Factor columns are current T month-end values; any lagged factor column would be named *_lag1 and cannot replace the main column.

f1 = low PE strategy (nb 20261129232452): pe_ttm, pe_ttm>0 else NaN; lower cheaper.
f2 = low price strategy (nb 20261109202234): close; lower cheaper.
f3 = cash content strategy (nb 20261012101845): net_cffoa_ttm/net_profit_ttm, profit>0 else NaN; higher better.
f4 = operating efficiency strategy (nb 20261010165345): mean of within-date pct ranks of inventory_turnover_ttm and accounts_receivable_turnover_ttm; equivalent approximation of platform c_rank; higher better.
f5 = FCF yield strategy (nb 20261105110323): fcff_ttm/total_market_cap, mcap>0 else NaN; higher better.

Returns are clipped to [-0.9, 3.0]; NaN for the last month (no next month yet).
Pool filters: st_status=0, is_risk_warning=0, suspended=0, list_days>365, close>0, line_price_limit=0, total_market_cap NOT NULL.
Original strategies wrapped the factor in m_lag(...,1) for no-look-ahead; this panel uses current T month-end values without lag, per task spec.
No missing factor is filled with 0 or constant; coverage is printed in the notebook.

Reconciliation note: the reference monthly_returns_panelA.csv quintile return is the equal-weight mean of the T-1->T same-month stock return (close_T/close_{T-1}-1), i.e. our ret_now basis. The ret_fwd column here is the T->T+1 forward return; its quintile means are therefore shifted one month relative to PanelA and are not expected to match to 1e-12. Grouping in both: T-1 month-end lag1 total market cap, rank(method='first'), qcut into 5 groups; same pool filters.
"""
open(os.path.join(OUT, "README_fivefactor.md"), "w", encoding="utf-8").write(readme)
print("README written")
'''

CHECK = r'''
# Self-check: panel summary + lag1-mcap quintile equal-weight returns, reconciled
# against the existing monthly_returns_panelA.csv (its last incomplete-month row dropped).
import os, numpy as np, pandas as pd
OUT = "/home/aiuser/work"
panel = pd.read_csv(os.path.join(OUT, "fivefactor_panel.csv"), parse_dates=["date"])
FC = ["f1_low_valuation", "f2_low_price", "f3_cash_content",
      "f4_oper_efficiency", "f5_fcf_yield"]
n = len(panel)
print("rows:", n)
print("months:", panel["date"].nunique())
print("avg stocks per month:", round(panel.groupby("date")["instrument"].nunique().mean(), 2))
for c in FC:
    k = int(panel[c].notna().sum())
    print("cov", c, k, "/", n, "=", round(k / n, 4))
kf = int(panel["ret_fwd"].notna().sum())
print("cov ret_fwd", kf, "/", n, "=", round(kf / n, 4))
print("CSV bytes:", os.path.getsize(os.path.join(OUT, "fivefactor_panel.csv")))

# Grouping basis: T-1 month-end total market cap (lag1 mcap), matching PanelA construction.
MC_SQL = ("SELECT date, instrument, total_market_cap FROM cn_stock_prefactors WHERE date IN (\n      "
          + date_in + "\n ) AND total_market_cap IS NOT NULL")
mc = dai.query(MC_SQL, filters={"date": [START_DATE, END_DATE]}).df()
mc["date"] = pd.to_datetime(mc["date"])
mcap_w = mc.pivot_table(index="date", columns="instrument", values="total_market_cap")
mcap_lag1 = mcap_w.shift(1)
grp_map = {}
for d, row in mcap_lag1.iterrows():
    s = row.dropna().rank(method="first")
    if len(s) >= 5:
        grp_map[d] = pd.qcut(s, 5, labels=["G1", "G2", "G3", "G4", "G5"])
    else:
        grp_map[d] = pd.Series(dtype=object)
mc["grp"] = [grp_map[d].get(i) for d, i in zip(mc["date"], mc["instrument"])]
ch = panel.merge(mc[["date", "instrument", "grp"]], on=["date", "instrument"], how="left")

GL = ["G1", "G2", "G3", "G4", "G5"]
def gret(col):
    return ch.groupby(["date", "grp"])[col].mean().unstack()[GL]

g_fwd = gret("ret_fwd")
g_now = gret("ret_now")

ref = pd.read_csv("/home/aiuser/work/monthly_returns_panelA.csv", parse_dates=["date"])
print("ref rows before drop:", len(ref), " last date:", ref["date"].max().date())
ref = ref.iloc[:-1]  # drop the 2026-11-30 row: 4 trading days, not a complete month

def cmp(g, label):
    m = g.join(ref.set_index("date"), how="inner", lsuffix="_new")
    diff = {x: (m[x + "_new"] - m[x]).abs() for x in GL}
    md = max(d.max() for d in diff.values())
    print(label, "overlap months:", len(m))
    print(label, "max abs diff: {:.4e}".format(md))
    mad = pd.DataFrame(diff).mean(axis=1).sort_values(ascending=False)
    print(label, "top3 diff months:")
    print(mad.head(3).to_string())
    return md

md_fwd = cmp(g_fwd, "ret_fwd")
md_now = cmp(g_now, "ret_now")
print("NOTE: PanelA reference quintile return = equal-weight mean of T-1->T same-month")
print("stock return (close_T/close_{T-1}-1), i.e. our ret_now basis. ret_fwd here is the")
print("T->T+1 forward return, one month shifted vs PanelA. Grouping: lag1 mcap (T-1 month-end")
print("total market cap), rank(method='first'), qcut 5; pool filters identical to PanelA.")
if md_now > 1e-6:
    print("WARN: even ret_now basis differs > 1e-6; residual gap may come from pool/clip")
    print("differences; reported as-is without tuning.")
else:
    print("OK: ret_now basis matches PanelA within 1e-6; ret_fwd gap is the one-month shift.")
'''

MD = """# Five-factor monthly panel export

- Data: cn_stock_prefactors / trading_days (CN); start 2021-02-01 to latest trading day.
- Pool filters: st_status=0, is_risk_warning=0, suspended=0, list_days>365, close>0, line_price_limit=0, total_market_cap NOT NULL.
- date=T is the rebalance month; ret_fwd is the T->T+1 return; ret_now is the T-1->T return.
- Factors are current T month-end values (no lag); any lagged factor column would be named *_lag1.
"""

def code_cell(src):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": src.splitlines(keepends=True)}

def md_cell(src):
    return {"cell_type": "markdown", "metadata": {},
            "source": src.splitlines(keepends=True)}

nb = {
    "cells": [md_cell(MD), code_cell(CODE), code_cell(CHECK)],
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.11.8"},
    },
    "nbformat": 4, "nbformat_minor": 5,
}

# Chinese notebook name carried as unicode escape so this builder stays ASCII-only.
NB_NAME = ("\\u4e94\\u56e0\\u5b50\\u6570\\u636e\\u5bfc\\u51fa.ipynb"
           ).encode("utf-8").decode("unicode_escape")
out_path = os.path.join("/home/aiuser/work", NB_NAME)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print("notebook written:", out_path)
