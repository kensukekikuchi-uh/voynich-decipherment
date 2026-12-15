"""Checksums + analytical invariants; run from package or its disposable copy."""
import hashlib,sys,json,math,zipfile
from pathlib import Path
for manifest in ['LOCK','SHA256SUMS']:
 if not Path(manifest).exists():continue
 for s in Path(manifest).read_text().splitlines():
  h,n=s.split('  ')
  assert Path(n).name==n and hashlib.sha256(Path(n).read_bytes()).hexdigest()==h,n
old=Path('historical.py').read_text().replace('for j,(p,y,s) in enumerate(fn())]','for p,y,s in fn()]').replace('str((p,y,j))','str((p,y))')
assert hashlib.sha256(old.encode()).hexdigest()=='23d1b177970240932488d692856a055278435347f9857375618505370111ba4c'
def j(n):return json.load(open(n+'.json'))
d=j('audit');v=j('transfer');p=j('positive');f=j('frequency');u=j('seams')
assert d['indistinguishable']['n_proved']==24
assert d['alignment']['no_mismatches'] and d['alignment']['total_printed_EVA_and_Italian_items']==38205
assert d['covers']['overall']['L1_joint']==26121 and d['covers']['paragraphs']['L1_joint']==23850
assert d['covers']['HP_extra']['tokens']==2102
for v0 in d['bootstrap_necessary'].values():
 assert v0['types']==42 and v0['dual_absent']==42 and all(r[3] not in 'BS' for t in v0['values'].values() for r in t['where'])
for g in ('ivtff','parallel'):
 assert f[g]['published']['rho']<f[g]['no_meaning']['rho']
assert p['Bergamo_IA']['observed']==39 and p['Bergamo_IA']['clears_gate']
assert not p['Bergamo_VI_IM_MI_VN']['clears_gate']
assert v['HP_ivtff']['IA']['observed']==14 and all(not x['IA']['clears_gate']for x in v.values())
assert sorted(u['n_correct'].values())==[12,13,14] and not any(t['also_stable_at_other_thresholds']for t in u['target'])
print('Frozen order, support, frequency, matching, permutation and boundary diagnostics OK')
