# -*- coding: utf-8 -*-
import os
import pandas as pd
from bigquant import dai

SQL = ("SELECT date, instrument, close, total_market_cap, float_market_cap, "
       "net_cffoa_ttm, net_profit_ttm, pe_ttm, "
       "inventory_turnover_ttm, accounts_receivable_turnover_ttm, fcff_ttm "
       "FROM cn_stock_prefactors "
       "WHERE date IN ('2020-12-31','2021-01-29') "
       "AND st_status = 0 AND is_risk_warning = 0 AND suspended = 0 "
       "AND list_days > 365 AND close > 0 AND line_price_limit = 0 "
       "AND total_market_cap IS NOT NULL")

df = dai.query(SQL, filters={"date": ["2020-12-01", "2021-02-01"]}).df()
df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
OUT = "/home/aiuser/work/ext_panel.csv"
df.to_csv(OUT, index=False, encoding="utf-8-sig", float_format="%.6f")

NEW5 = ["float_market_cap", "pe_ttm", "inventory_turnover_ttm",
        "accounts_receivable_turnover_ttm", "fcff_ttm"]
print("COLUMNS:", list(df.columns))
print("ROWS:", len(df))
print("BY_DATE:", df.groupby("date").size().to_dict())
print("STOCKS:", df["instrument"].nunique())
print("CLOSE_NONNULL_2021-01-29:", int(df.loc[df["date"] == "2021-01-29", "close"].notna().sum()))
print("BYTES:", os.path.getsize(OUT))
print("CLOSE_MIN_MED_MAX:", df["close"].min(), df["close"].median(), df["close"].max())
for d, sub in df.groupby("date"):
    for c in NEW5:
        print("COV", d, c, int(sub[c].notna().sum()), "/", len(sub), "=", round(float(sub[c].notna().mean()), 4))
