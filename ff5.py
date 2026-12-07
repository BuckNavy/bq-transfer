# -*- coding: utf-8 -*-
import os
import warnings
warnings.filterwarnings("ignore")
import pandas as pd
from bigquant import dai

START = "2020-12-01"
END = "2026-11-15"

me_df = dai.query(
    "WITH td AS (SELECT date FROM trading_days WHERE market_code='CN' "
    "AND date >= DATE '2020-12-01' AND date <= DATE '2026-11-15'), "
    "lab AS (SELECT date, MAX(date) OVER (PARTITION BY strftime(date,'%Y-%m')) AS me FROM td) "
    "SELECT DISTINCT me AS date FROM lab WHERE date=me ORDER BY date",
    filters={"date": [START, END]},
).df()
me_list = sorted({str(pd.Timestamp(d))[:10] for d in me_df["date"]})
print("MONTHS", len(me_list), me_list[0], me_list[-1])

date_in = ", ".join("'" + d + "'" for d in me_list)
SQL = (
    "SELECT date, instrument, close, total_market_cap, float_market_cap, net_profit_ttm, net_cffoa_ttm, "
    "pb, operating_profit_ttm, total_assets, total_owner_equity "
    "FROM cn_stock_prefactors WHERE date IN (\n" + date_in + "\n) "
    "AND st_status=0 AND is_risk_warning=0 AND suspended=0 AND list_days>365 "
    "AND close>0 AND line_price_limit=0 AND total_market_cap IS NOT NULL"
)
df = dai.query(SQL, filters={"date": [START, END]}).df()
df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
df = df[df["date"] <= "2026-10-30"].reset_index(drop=True)

OUT = "/home/aiuser/work/ff5_panel.csv.gz"
df.to_csv(OUT, index=False, encoding="utf-8-sig", float_format="%.6f", compression="gzip")

print("COLS", list(df.columns))
print("ROWS", len(df))
print("MONTH_N", df["date"].nunique())
print("RANGE", df["date"].min(), df["date"].max())
print("STOCKS", df["instrument"].nunique())
vc = df.groupby("date").size()
for d, n in vc.items():
    print("MONTH_ROW", d, int(n))
for c in df.columns:
    if c in ("date", "instrument"):
        continue
    print("COV", c, int(df[c].notna().sum()), "/", len(df), round(float(df[c].notna().mean()), 4))
print("BYTES", os.path.getsize(OUT))
