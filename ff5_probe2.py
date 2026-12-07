# -*- coding: utf-8 -*-
import warnings
warnings.filterwarnings("ignore")
import pandas as pd
from bigquant import dai

me_df = dai.query(
    "WITH td AS (SELECT date FROM trading_days WHERE market_code='CN' "
    "AND date >= DATE '2019-12-01' AND date <= DATE '2020-11-30'), "
    "lab AS (SELECT date, MAX(date) OVER (PARTITION BY strftime(date,'%Y-%m')) AS me FROM td) "
    "SELECT DISTINCT me AS date FROM lab WHERE date=me ORDER BY date",
    filters={"date": ["2019-12-01", "2020-11-30"]},
).df()
me_list = sorted({str(pd.Timestamp(d))[:10] for d in me_df["date"]})
print("MONTHS", len(me_list), me_list)

date_in = ", ".join("'" + d + "'" for d in me_list)
SQL = (
    "SELECT date, instrument, total_assets, total_owner_equity, pb, total_market_cap "
    "FROM cn_stock_prefactors WHERE date IN (\n" + date_in + "\n) "
    "AND st_status=0 AND is_risk_warning=0 AND suspended=0 AND list_days>365 "
    "AND close>0 AND line_price_limit=0 AND total_market_cap IS NOT NULL"
)
df = dai.query(SQL, filters={"date": ["2019-12-01", "2020-11-30"]}).df()
print("COLS", list(df.columns))
print("DTYPES_BEGIN")
print(df.dtypes.to_string())
print("HEAD_BEGIN")
print(df.head(3).to_string())
oe = df["total_owner_equity"]
print("OE_TYPE", type(oe).__name__, "NDIM", getattr(oe, "ndim", None), "SHAPE", getattr(oe, "shape", None))
print("OE_HEAD", repr(oe.head(3).tolist()))
ta = df["total_assets"]
print("TA_TYPE", type(ta).__name__, "NDIM", getattr(ta, "ndim", None))
