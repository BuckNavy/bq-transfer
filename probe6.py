# -*- coding: utf-8 -*-
import inspect
import warnings
warnings.filterwarnings("ignore")
from bigquant import dai

FLT = {"date": ["2019-12-01", "2020-12-01"]}

for name in ["metadata", "type", "read"]:
    fn = getattr(dai.DataSource, name, None)
    if fn is None:
        print("NO_METHOD", name)
        continue
    try:
        print("METHOD", name, "sig", inspect.signature(fn))
    except Exception as e:
        print("METHOD", name, "sig_err", str(e)[:80])

try:
    m = dai.DataSource.metadata("cn_stock_prefactors")
    print("META_TYPE", type(m))
    print("META", str(m)[:3000])
except Exception as e:
    print("META_ERR", type(e).__name__, str(e)[:200])

cands = ["total_equity_atoopc", "equity_atoopc", "shareholder_equity_atoopc",
         "total_shareholder_equity", "net_assets_atoopc", "total_parent_equity",
         "equity_parent", "parent_equity", "net_assets_parent", "total_equity_parent",
         "equity_atoop", "net_assets", "minority_equity"]
for c in cands:
    try:
        dai.query("SELECT " + c + " FROM cn_stock_prefactors WHERE date='2020-11-30' LIMIT 1", filters=FLT).df()
        print("COL_OK", c)
    except Exception as e:
        print("COL_NO", c, str(e)[:50])
