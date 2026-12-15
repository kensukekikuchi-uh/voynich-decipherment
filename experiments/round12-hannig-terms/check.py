"""Audit the table, boundaries, masks and comparisons independently of the write-up."""
import study as st
import json,math
from itertools import product,combinations
from pathlib import Path
from fractions import Fraction
D=Path(__file__).resolve().parent
st.pin()
d=json.loads((D/'result.json').read_text())
meta=json.loads((D/'plates.json').read_text())
readers=json.loads((D/'visual.json').read_text())
assert meta['crop_sheet_sha256']==readers['sheet']
expected={'f1r.21':'4','f2v.5l':'4','f17r.11':'4','f27r.11l':'4','f2r.1':'3','f2v.2':'3','f2v.3':'3','f2v.5r':'3','f27r.3':'3','f1r.20':'2','f2r.5':'1','f27r.11r':'1'}
for r in ['r1','r2']:
 calls=readers[r]['observed']
 assert len(calls)==12 and calls.count('?')==1
 for i,c in enumerate(calls,1):
  place=meta['blind'][f'{i:02}']['location']
  assert c==('?' if place=='f1r.21'else expected[place])
assert st.physical('f3r')==st.physical('f3v') and not st.held('f2r') and st.held('f27r')
# All binary x/y arrangements in two 3-slot strata; brute-force tail vs hypergeometric convolution.
for scores in product((0,1),repeat=6):
 rows=[dict(page='f1r',s=i//3,x=int(i in (1,3,4)),y=y)for i,y in enumerate(scores)]
 draws=[scores[a]+scores[b]+scores[c]for a in range(3)for b,c in combinations(range(3,6),2)]
 t=st.exact(rows,['s'])
 assert Fraction(t['p_fraction'])==Fraction(sum(x>=scores[1]+scores[3]+scores[4]for x in draws),9)
 assert math.isclose(t['minp'],draws.count(max(draws))/9)
C=d['primary']['counts']
assert C['GC']['8aM']['P0']['total']==16 and C['GC']['8am']['P0']['total']==642
assert C['GC']['okoe.8aM']['kinds']=={'Pt':1}and C['GC']['1oe.8aM']['all']['loci']==['f17r.11:4','f27r.11:1']
assert C['GC']['1oe.8am']['P0']['new']==23 and C['GC']['8oeo89']['all']['loci']==['f2v.8:5']
assert C['GC']['1op']['P0']['total']==13
for ed in ('IT','ZL'):
 assert C[ed]['chol.daiiin']['P0']['loci']==['f17r.11:4','f27r.11:1']
 assert C[ed]['otchal.ypchaiin']['all']['loci']==['f2r.1:4^']
 assert C[ed]['otol.daiiin']['kinds']=={'Pt':1}
 assert C[ed]['shy.daiiin']['P0']['loci']==['f2v.5:2']
assert d['repetition']['page+position']['p_fraction']=='1/3' and d['repetition']['page+position']['varying']==1
F=d['primary']['flowers'];T=F['tests']
assert (F['n'],F['leaves'])==(96,48)
assert T['gc_all']['both']['joint']==[3,0,35,3] and T['gc_all']['both']['p_fraction']=='9/13'
assert T['stable_all']['both']['joint']==[2,0,35,3] and T['stable_all']['both']['p_fraction']=='54/65'
assert T['gc_one']['both']['p_fraction']=='15/28' and T['stable_one']['both']['p_fraction']=='9/14'
assert [r['page']for r in F['rows']if not r['stable']]==['f54r']
assert all(r['n']>0 and st.held(r['page'])for r in F['rows'])
# Confirm the two visual columns support the same positive faces and the heldout table never has power.
assert [r['page']for r in F['rows']if r['x']and r['both']=='Y']==['f18r','f44r','f54r']
for option in ('primary','commas_split'):
 for t in d[option]['flowers']['tests'].values():
  for target in ('A','B','both'):
   assert t[target]['minp']>.05/3 and not t[target]['eligible_margins']
H=json.loads((D/'historic.json').read_text())
assert H['descriptive']['test']=={'units':2124,'words':372768}
assert H['counts']['test']['ביון']==0 and H['counts']['test']['בערב']==49 and not any(e['after_said']for e in H['occurrences'])
print('passed: all 12 positions and 2 blinded calls, 64 stratified enumerations, P0 / Pt / figure breaks, physical leaf exclusions, flower counts and power, historical anchors.')
