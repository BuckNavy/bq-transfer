# -*- coding: utf-8 -*-
import warnings
warnings.filterwarnings("ignore")
from bigquant import dai

FLT = {"date": ["2021-01-01", "2021-02-01"]}

def run(tag, sql):
    try:
        d = dai.query(sql, filters=FLT).df()
        print("OK", tag, d.shape, list(d.columns)[:8])
    except Exception as e:
        print("ERR", tag, type(e).__name__, str(e)[:160])

run("A_multi_pref", "SELECT date, instrument, close, total_market_cap, net_profit_ttm, net_cffoa_ttm FROM cn_stock_prefactors WHERE date='2021-01-29' LIMIT 5")
run("B_one_col_pref", "SELECT close FROM cn_stock_prefactors WHERE date='2021-01-29' LIMIT 5")
run("C_val_pb", "SELECT date, instrument, pb FROM cn_stock_valuation WHERE date='2021-01-29' LIMIT 5")
run("D_bs_equity", "SELECT date, instrument, total_assets, total_owner_equity, total_equity_atoopc FROM cn_stock_balance_sheet WHERE date='2021-01-29' LIMIT 5")
