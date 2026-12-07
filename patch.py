p = '/tmp/builder.py'
s = open(p, encoding='utf-8').read()
old = '''    s = row.dropna().rank(method="first")
    grp_map[d] = pd.qcut(s, 5, labels=["G1", "G2", "G3", "G4", "G5"])'''
new = '''    s = row.dropna().rank(method="first")
    if len(s) >= 5:
        grp_map[d] = pd.qcut(s, 5, labels=["G1", "G2", "G3", "G4", "G5"])
    else:
        grp_map[d] = pd.Series(dtype=object)'''
assert old in s, 'old block not found'
open(p, 'w', encoding='utf-8').write(s.replace(old, new))
print('patched ok')
