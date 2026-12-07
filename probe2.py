# -*- coding: utf-8 -*-
import warnings
warnings.filterwarnings("ignore")
from bigquant import dai

def probe_col(col):
    try:
        dai.query("SELECT " + col + " FROM cn_stock_prefactors WHERE date='2021-01-29' LIMIT 1", {"date": ["2021-01-01", "2021-02-01"]}).df()
        return "OK " + col
    except Exception as e:
        return "ERR " + col + " :: " + str(e)[:80]

for c in ["pb", "pb_lf", "pb_ttm", "operating_profit_ttm", "operating_profit",
          "total_assets", "total_equity", "total_owner_equity", "net_assets",
          "roe_ttm", "roa_ttm", "revenue_ttm", "operating_revenue_ttm",
          "net_profit_ttm", "net_cffoa_ttm", "close", "total_market_cap", "float_market_cap"]:
    print(probe_col(c))

inc = ["cn_stock_profit_statement", "cn_stock_income", "cn_stock_financial_income",
       "cn_stock_income_sheet", "cn_stock_profit", "cn_stock_earnings",
       "cn_stock_income_report", "cn_stock_operating_profit"]
for t in inc:
    try:
        d = dai.query("SELECT * FROM " + t + " LIMIT 1", {"date": ["2021-01-01", "2021-02-01"]}).df()
        print("INC_OK", t, list(d.columns))
    except Exception as e:
        print("INC_NO", t, str(e)[:60])

rf = ["cn_stock_riskfree", "cn_riskfree_rate", "cn_stock_rf", "macro_riskfree",
      "cn_stock_interest_rate", "cn_rf_rate", "cn_stock_discount_rate"]
for t in rf:
    try:
        d = dai.query("SELECT * FROM " + t + " LIMIT 1", {"date": ["2021-01-01", "2021-02-01"]}).df()
        print("RF_OK", t, list(d.columns))
    except Exception as e:
        print("RF_NO", t, str(e)[:60])

try:
    ds = dai.stream_datasources()
    print("STREAM_DS_TYPE", type(ds))
    print("STREAM_DS", str(ds)[:600])
except Exception as e:
    print("STREAM_DS_ERR", type(e).__name__, str(e)[:150])
