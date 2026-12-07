# -*- coding: utf-8 -*-
import warnings
warnings.filterwarnings("ignore")
from bigquant import dai

print("DataSource_METHODS", [m for m in dir(dai.DataSource) if not m.startswith("_")])
print("DataSourceMount_METHODS", [m for m in dir(dai.DataSourceMount) if not m.startswith("_")])
print("stream_factor_TYPE", type(dai.stream_factor))

FLT = {"date": ["2021-01-01", "2021-02-01"]}
rf = ["cn_macro_riskfree", "cn_stock_riskfree_rate", "cn_rf_monthly",
      "cn_macro_interest_rate", "cn_stock_rf_rate", "cn_index_yield",
      "cn_bond_yield", "cn_macro_discount_rate"]
for t in rf:
    try:
        d = dai.query("SELECT * FROM " + t + " LIMIT 1", filters=FLT).df()
        print("RF_OK", t, list(d.columns))
    except Exception as e:
        print("RF_NO", t, str(e)[:60])

# sample non-null on one cross-section
q = ("SELECT pb, operating_profit_ttm, total_assets, total_owner_equity, operating_revenue_ttm "
     "FROM cn_stock_prefactors WHERE date='2021-01-29' "
     "AND st_status=0 AND is_risk_warning=0 AND suspended=0 AND list_days>365 "
     "AND close>0 AND line_price_limit=0 AND total_market_cap IS NOT NULL")
d = dai.query(q, filters=FLT).df()
print("SAMPLE_ROWS", len(d))
for c in d.columns:
    print("SAMPLE_COV", c, int(d[c].notna().sum()), "/", len(d), round(float(d[c].notna().mean()), 4))
