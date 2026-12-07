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
ret_w = close_w.shift(-1) / close_w - 1
ret_w = ret_w.clip(-0.9, 3.0)
rn = ret_w.stack().rename("ret_next").reset_index()
rn["date"] = pd.to_datetime(rn["date"])
FC = ["f1_low_valuation", "f2_low_price", "f3_cash_content",
      "f4_oper_efficiency", "f5_fcf_yield"]
panel = raw[["date", "instrument"] + FC].merge(rn, on=["date", "instrument"], how="left")
panel = panel.sort_values(["date", "instrument"]).reset_index(drop=True)
print("panel shape:", panel.shape, " months:", panel["date"].nunique(),
      " range:", panel["date"].min().date(), "~", panel["date"].max().date(),
      " stocks:", panel["instrument"].nunique())

OUT = "/home/aiuser/work"
panel.to_csv(os.path.join(OUT, "fivefactor_panel.csv"), index=False, encoding="utf-8-sig")
sz = os.path.getsize(os.path.join(OUT, "fivefactor_panel.csv"))
print("CSV:", os.path.join(OUT, "fivefactor_panel.csv"), "bytes:", sz)
for c in FC + ["ret_next"]:
    print("cov", c, panel[c].notna().sum(), "/", len(panel),
          "=", round(panel[c].notna().mean(), 4))

readme = """# Five-factor monthly panel README

columns: date, instrument, f1_low_valuation, f2_low_price, f3_cash_content, f4_oper_efficiency, f5_fcf_yield, ret_next.

f1 = low PE strategy (latest nb 20261129232452): pe_ttm, pe_ttm>0 else NaN; lower cheaper.
f2 = low price strategy (latest nb 20261109202234): close; lower cheaper.
f3 = cash content strategy (latest nb 20261012101845): net_cffoa_ttm/net_profit_ttm, profit>0 else NaN; higher better.
f4 = operating efficiency strategy (20261010165345): mean of within-date pct ranks of inventory_turnover_ttm and accounts_receivable_turnover_ttm; equivalent approximation of platform c_rank; higher better.
f5 = FCF yield strategy (latest nb 20261105110323): fcff_ttm/total_market_cap, mcap>0 else NaN; higher better.

ret_next = close_{T+1}/close_T - 1, clipped [-0.9, 3.0]; NaN for last month.
Pool filters: st_status=0, is_risk_warning=0, suspended=0, list_days>365, close>0, line_price_limit=0, total_market_cap NOT NULL.
Original strategies used m_lag(...,1) for no-look-ahead; this panel uses current T month-end values without lag, per task spec.
No missing factor is filled with 0 or constant; coverage printed in notebook.
"""
open(os.path.join(OUT, "README_fivefactor.md"), "w", encoding="utf-8").write(readme)
print("README written")
'''

MD = """# Five-factor monthly panel export

- Data: cn_stock_prefactors / trading_days (CN); start 2021-02-01 to latest trading day.
- Pool filters: st_status=0, is_risk_warning=0, suspended=0, list_days>365, close>0, line_price_limit=0, total_market_cap NOT NULL.
- Factors are current T month-end values (no lag); ret_next is T->T+1 monthly return clipped [-0.9, 3.0].
"""

def code_cell(src):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": src.splitlines(keepends=True)}

def md_cell(src):
    return {"cell_type": "markdown", "metadata": {},
            "source": src.splitlines(keepends=True)}

nb = {
    "cells": [md_cell(MD), code_cell(CODE)],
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
