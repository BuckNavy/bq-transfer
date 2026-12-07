# -*- coding: utf-8 -*-
import glob
import json
import os

files = sorted(glob.glob('/home/aiuser/work/*精选策略*.ipynb'))
for f in files:
    nb = json.load(open(f, encoding='utf-8'))
    print('=' * 80)
    print(os.path.basename(f))
    for c in nb['cells']:
        if c['cell_type'] != 'code':
            continue
        src = ''.join(c['source'])
        for line in src.splitlines():
            if any(k in line for k in ['SELECT', 'factor', 'c_rank', 'm_lag',
                                       'pe_ttm', 'close', 'fcff', 'turnover',
                                       'accounts_receivable', 'net_cffoa', 'net_profit']):
                print('  ', line.strip())
