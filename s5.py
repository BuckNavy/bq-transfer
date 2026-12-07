# -*- coding: utf-8 -*-
import glob
import json
import os

targets = ['20261129232452', '20261109202234', '20261012101845',
           '20261010165345', '20261105110323']
for t in targets:
    fs = glob.glob('/home/aiuser/work/*' + t + '*.ipynb')
    if not fs:
        print('##### MISSING', t)
        continue
    f = fs[0]
    nb = json.load(open(f, encoding='utf-8'))
    print('##### ' + os.path.basename(f))
    for c in nb['cells']:
        if c['cell_type'] != 'code':
            continue
        src = ''.join(c['source'])
        for line in src.splitlines():
            if ('factor' in line.lower() or 'SELECT' in line
                    or 'm_lag' in line or 'c_rank' in line):
                print(line)
    print()
