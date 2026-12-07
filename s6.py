# -*- coding: utf-8 -*-
import glob
import json
import os

targets = ['20261129232452', '20261109202234', '20261012101845',
           '20261010165345', '20261105110323']
for t in targets:
    f = glob.glob('/home/aiuser/work/*' + t + '*.ipynb')[0]
    nb = json.load(open(f, encoding='utf-8'))
    print('##### ' + os.path.basename(f))
    for c in nb['cells']:
        if c['cell_type'] != 'code':
            continue
        for line in ''.join(c['source']).splitlines():
            if 'AS factor' in line or 'pe_ttm' in line or ' close' in line:
                print(json.dumps(line, ensure_ascii=False))
    print()
