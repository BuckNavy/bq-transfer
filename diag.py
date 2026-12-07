# -*- coding: utf-8 -*-
import pandas as pd
from bigquant import dai

panel = pd.read_csv('/home/aiuser/work/fivefactor_panel.csv', parse_dates=['date'])
dates = sorted(panel['date'].dt.strftime('%Y-%m-%d').unique())
date_in = ", ".join("'" + d + "'" for d in dates)
MC_SQL = ("SELECT date, instrument, total_market_cap FROM cn_stock_prefactors WHERE date IN (\n "
          + date_in + "\n ) AND total_market_cap IS NOT NULL")
mc = dai.query(MC_SQL, filters={"date": ["2021-02-01", "2026-12-07"]}).df()
mc['date'] = pd.to_datetime(mc['date'])
mcap_w = mc.pivot_table(index='date', columns='instrument', values='total_market_cap')
lag1 = mcap_w.shift(1)
gm = {}
for d, row in lag1.iterrows():
    s = row.dropna().rank(method='first')
    gm[d] = pd.qcut(s, 5, labels=['G1', 'G2', 'G3', 'G4', 'G5']) if len(s) >= 5 else pd.Series(dtype=object)
mc['grp'] = [gm[d].get(i) for d, i in zip(mc['date'], mc['instrument'])]
ch = panel.merge(mc[['date', 'instrument', 'grp']], on=['date', 'instrument'], how='left')

def gret(col):
    return ch.groupby(['date', 'grp'])[col].mean().unstack()[['G1', 'G2', 'G3', 'G4', 'G5']]

rf = gret('ret_fwd')
rn = gret('ret_now')
ref = pd.read_csv('/home/aiuser/work/monthly_returns_panelA.csv', parse_dates=['date']).iloc[:-1]

def cmp(g, name):
    m = g.join(ref.set_index('date'), how='inner', lsuffix='_new')
    diff = {x: (m[x + '_new'] - m[x]).abs() for x in ['G1', 'G2', 'G3', 'G4', 'G5']}
    md = max(d.max() for d in diff.values())
    print(name, 'overlap', len(m), 'maxdiff {:.4e}'.format(md))
    mad = pd.DataFrame(diff).mean(axis=1).sort_values(ascending=False)
    print(mad.head(3).to_string())

cmp(rf, 'ret_fwd')
cmp(rn, 'ret_now')
