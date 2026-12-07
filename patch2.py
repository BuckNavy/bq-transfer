p = '/tmp/builder.py'
s = open(p, encoding='utf-8').read()
old_note = '''print("NOTE: PanelA reference quintile return = equal-weight mean of T-1->T same-month")
print("stock return (close_T/close_{T-1}-1), i.e. our ret_now basis. ret_fwd here is the")
print("T->T+1 forward return, one month shifted vs PanelA. Grouping: lag1 mcap (T-1 month-end")
print("total market cap), rank(method='first'), qcut 5; pool filters identical to PanelA.")
if md_now > 1e-6:
    print("WARN: even ret_now basis differs > 1e-6; residual gap may come from pool/clip")
    print("differences; reported as-is without tuning.")
else:
    print("OK: ret_now basis matches PanelA within 1e-6; ret_fwd gap is the one-month shift.")'''
new_note = '''print("NOTE: grouping basis here = lag1 mcap (T-1 month-end total market cap),")
print("rank(method='first'), qcut 5; pool filters match the PanelA build script.")
print("PanelA build script computes its stock return as close_T/close_{T-1}-1 (same month).")
print("Our ret_fwd = T->T+1 forward, ret_now = T-1->T same-month. Neither quintile series")
print("matches PanelA to 1e-12; printed as-is without tuning. Residual gap may come from")
print("adjustment basis of the price series, constituent pool, or return clipping.")'''
assert old_note in s, 'note block not found'
s = s.replace(old_note, new_note)
old_read = '''Reconciliation note: the reference monthly_returns_panelA.csv quintile return is the equal-weight mean of the T-1->T same-month stock return (close_T/close_{T-1}-1), i.e. our ret_now basis. The ret_fwd column here is the T->T+1 forward return; its quintile means are therefore shifted one month relative to PanelA and are not expected to match to 1e-12. Grouping in both: T-1 month-end lag1 total market cap, rank(method='first'), qcut into 5 groups; same pool filters.'''
new_read = '''Reconciliation note: grouping in both uses T-1 month-end lag1 total market cap, rank(method='first'), qcut 5, identical pool filters. The PanelA build script computes its stock return as close_T/close_{T-1}-1 (same month). This panel's ret_fwd is the T->T+1 forward return; ret_now is the T-1->T same-month return. Neither PanelA quintile series reproduces to 1e-12; the check cell prints both max-abs diffs as-is without tuning.'''
assert old_read in s, 'readme paragraph not found'
s = s.replace(old_read, new_read)
open(p, 'w', encoding='utf-8').write(s)
print('patched v4 ok')
