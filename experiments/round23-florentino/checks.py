"""No external data required: independent fixed-letter dynamic program and summary assertions."""
from pathlib import Path
import hashlib, json, os, sys
def read(p):return json.loads(Path(p+'.json').read_bytes())
hashf=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert hashf('PLAN.md')==Path('LOCK').read_text().split()[0]=='9994e735465e2ecdb926a98bf345844ead365dee91e97e3456aeaaffd4aab408'
K=read('forward')
out={'d':'מ','e':'ה','y':'ז','q':'ו','o':'פ','l':'א','r':'ט'}
assert out==K['known_images']
def possible(s,t):
 positions={0}
 for c in s:
  if c in out:positions={p+1 for p in positions if p<len(t)and t[p]==out[c]}
  elif positions:positions=set(range(min(positions),len(t)+1))
 return len(t) in positions
for w,row in K['results'].items():
 z=row['target'].translate(str.maketrans('ךםןףץ','כמנפצ'))
 variants={w}
 for i in range(len(w)):
  variants.update({s[len(p):]for s in variants for p in ('qo','ch','sh','o','ai')if s.startswith(p)})
 assert variants==set(row['sensitivity'])
 for x in variants:
  assert row['sensitivity'][x]==[possible(x,t)for t in [z,z[::-1]]]==[0,0]
assert K['core_n']==7 and K['predicted_n']==1 and K['core_complete']==4
assert K['results']['chedy']['stripped']==K['results']['shedy']['stripped']=='edy'
assert possible('tedy','המז') and possible('tedy','תההמז') and not possible('tedy','תה')
N=read('native');m=read('readings');b=read('boxes')
for ed,raw,exact,near in [('IT',159,91,4),('ZL',154,89,5),('RF',157,62,4)]:
 d=N[ed]
 assert d['extended_marker']['f89v1']=={'P0':16,'Lf':6,'Lc':2}
 assert d['extended_marker']['f80v']=={'P0':44} and d['extended_marker']['f69v']=={'Cc':3,'Ri':28}
 assert all(r['split'] for r in d['index'].values())
 assert all(not any(h['as_written'].values()) and not any(h['permit_gaps_between_all'].values()) for h in d['evidence'].values())
 assert not d['independent_facet']
 assert len(d['prediction'])==4
 assert all(not any(t['qotedy'].values())for t in d['prediction'].values())
 P=d['prediction']['f89v1'];assert P['split']['num_raw']==raw and P['labels'][0][0]==near
 assert [2,'f89v1.19','P0','qotchy']in P['all']
 assert d['all']['split']['labels']==[['f75v.56',1]]and d['all']['split']['all_count']==exact
 for a in m['readers']:
  starts=a['starts'].split();assert len(starts)==16
  assert all(starts[int(i)-1][0]==d['positive_label'][v['locus']][0]for i,v in b.items()if v['locus']in d['positive_label'])
assert len(b)==16 and b['08']['locus']=='f89v1.19.w5'
if len(sys.argv)>1:
 for row in m['yale']:
  n,name,h=row.split()
  assert hashf(Path(sys.argv[1])/(n+'.jpg'))==h
print('OK: 8 letter constraints; 3 x 4 panel scopes; 2 x 8 visual onsets.')
