# -*- coding: utf-8 -*-
import warnings
warnings.filterwarnings("ignore")
from bigquant import dai

print("DAI_METHODS:", [m for m in dir(dai) if not m.startswith("_")])

def q(sql, filters=None):
    return dai.query(sql, filters=filters).df()

try:
    d = q("SELECT * FROM cn_stock_prefactors WHERE date='2021-01-29' LIMIT 1", {"date": ["2021-01-01", "2021-02-01"]})
    cols = list(d.columns)
    print("PREFACTORS_NCOLS", len(cols))
    for x in sorted(cols):
        print("PCOL", x)
except Exception as e:
    print("PREFACTORS_ERR", type(e).__name__, str(e)[:300])

cand_tables = [
    "cn_stock_factors_valuation", "cn_stock_valuation",
    "cn_stock_finance_balance", "cn_stock_finance_income",
    "cn_stock_balance_sheet", "cn_stock_income_statement",
    "cn_stock_riskfree_rate", "cn_stock_risk_free_rate",
    "cn_stock_financial_balance", "cn_stock_financial_income",
]
for t in cand_tables:
    try:
        d = q("SELECT * FROM " + t + " LIMIT 1", {"date": ["2021-01-01", "2021-02-01"]})
        print("TABLE_OK", t, "NCOLS", len(d.columns))
        for x in sorted(d.columns):
            print("  TCOL", t, x)
    except Exception as e:
        print("TABLE_NO", t, type(e).__name__, str(e)[:120])
