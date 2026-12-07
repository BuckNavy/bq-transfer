# -*- coding: utf-8 -*-
import warnings
warnings.filterwarnings("ignore")
from bigquant import dai

FLT = {"date": ["2021-01-01", "2021-02-01"]}

def col_ok(col):
    try:
        dai.query("SELECT " + col + " FROM cn_stock_prefactors WHERE date='2021-01-29' LIMIT 3", filters=FLT).df()
        return "OK " + col
    except Exception as e:
        return "ERR " + col + " :: " + str(e)[:70]

for c in ["pb", "pb_lf", "pb_ttm", "operating_profit_ttm", "operating_profit",
          "total_assets", "total_equity", "total_owner_equity", "net_assets",
          "roe_ttm", "roa_ttm", "revenue_ttm", "operating_revenue_ttm"]:
    print(col_ok(c))

tables = ["cn_stock_income_sheet", "cn_stock_income", "cn_stock_profit",
          "cn_stock_finance_income", "cn_stock_financial_income", "cn_stock_pnl",
          "cn_stock_pl", "cn_stock_factors", "cn_stock_financial_pit_ttm",
          "cn_stock_pit_ttm", "cn_stock_ttm_finance", "cn_stock_finance_ttm"]
for t in tables:
    try:
        d = dai.query("SELECT * FROM " + t + " LIMIT 1", filters=FLT).df()
        print("TBL_OK", t, list(d.columns))
    except Exception as e:
        print("TBL_NO", t, str(e)[:70])
