# -*- coding: utf-8 -*-
import os
import warnings
warnings.filterwarnings("ignore")
import pandas as pd
from bigquant import dai

START = "2019-12-01"
END = "2020-11-30"

me_df = dai.query(
    "WITH td AS (SELECT date FROM trading_days WHERE market_code='CN' "
    "AND date >= DATE '2019-12-01' AND date <= DATE '2020-11-30'), "
    "lab AS (SELECT date, MAX(date) OVER (PARTITION BY strftime(date,'%Y-%m')) AS me FROM td) "
    "SELECT DISTINCT me AS date FROM lab WHERE date=me ORDER BY date",
    filters={"date": [START, END]},
).df()
me_list = sorted({str(pd.Timestamp(d))[:10] for d in me_df["date"]})

date_in = ", ".join("'" + d + "'" for d in me_list)
SQL = (
    "SELECT date, instrument, total_assets, total_owner_equity, pb, total_market_cap "
    "FROM cn_stock_prefactors WHERE date IN (\n" + date_in + "\n) "
    "AND st_status=0 AND is_risk_warning=0 AND suspended=0 AND list_days>365 "
    "AND close>0 AND line_price_limit=0 AND total_market_cap IS NOT NULL"
)
df = dai.query(SQL, filters={"date": [START, END]}).df()
df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")

OUT = "/home/aiuser/work/ff5_hist.csv.gz"
df.to_csv(OUT, index=False, encoding="utf-8-sig", float_format="%.6f", compression="gzip")

lines = []
def log(x):
    lines.append(str(x))

log("COLS " + repr(list(df.columns)))
log("ROWS %d" % len(df))
log("MONTH_N %d" % df["date"].nunique())
log("RANGE %s ~ %s" % (df["date"].min(), df["date"].max()))
log("STOCKS %d" % df["instrument"].nunique())
log("MONTHS " + repr(me_list))
vc = df.groupby("date").size()
for d, n in vc.items():
    log("MONTH_ROW %s %d" % (d, int(n)))

def cov(name, col):
    s = df[col]
    if getattr(s, "ndim", 1) > 1:
        rate = float(s.notna().mean().mean())
        cnt = int(s.notna().sum().sum())
    else:
        rate = float(s.notna().mean())
        cnt = int(s.notna().sum())
    log("COV_%s %d / %d = %.4f" % (name, cnt, len(df), rate))

cov("total_assets", "total_assets")
cov("total_owner_equity", "total_owner_equity")
cov("pb", "pb")
cov("total_market_cap", "total_market_cap")
log("BYTES %d" % os.path.getsize(OUT))

for x in lines:
    print(x)
with open("/home/aiuser/work/ff5_hist_summary.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
