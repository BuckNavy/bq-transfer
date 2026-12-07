# -*- coding: utf-8 -*-
import os
import pandas as pd
from bigquant import dai

SQL = ("SELECT date, instrument, close, total_market_cap, net_cffoa_ttm, net_profit_ttm "
       "FROM cn_stock_prefactors WHERE date IN ('2020-12-31','2021-01-29') "
       "AND st_status = 0 AND is_risk_warning = 0 AND suspended = 0 "
       "AND list_days > 365 AND close > 0 AND line_price_limit = 0 "
       "AND total_market_cap IS NOT NULL")
df = dai.query(SQL, filters={"date": ["2020-12-01", "2021-02-01"]}).df()
df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
out = "/home/aiuser/work/ext_panel.csv"
df.to_csv(out, index=False, encoding="utf-8-sig", float_format="%.6f")
print("rows:", len(df))
print("by date:", df.groupby("date").size().to_dict())
print("stocks:", df["instrument"].nunique())
print("close non-null 2021-01-29:", int(df.loc[df["date"] == "2021-01-29", "close"].notna().sum()))
print("bytes:", os.path.getsize(out))
print("close min/median/max:", df["close"].min(), df["close"].median(), df["close"].max())
