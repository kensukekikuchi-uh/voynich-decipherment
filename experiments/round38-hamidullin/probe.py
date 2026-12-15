"""Test the outputs on §4 cases, not a general Latin translation."""
import json,os,re,unicodedata
from pathlib import Path
from collections import Counter,defaultdict
root=Path(os.environ['VOY_MARG_DATA'])
def norm(s):return ''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('j','i')) if not unicodedata.combining(c))
def scorelatin(s,loose=False):
 s=norm(s).replace('h','')
 vowels='aeiouy' if loose else 'aeio'
 return s[-1] if re.fullmatch(f'[{vowels}]*ll?[{vowels}]*[io]',s) else None
def transcribe(p):
 out={}
 for row in p.read_text(encoding='latin-1').splitlines():
  m=re.fullmatch(r'<(f[0-9]+[rv][0-9]*\.[0-9]+),[^>]+>\s*(.+)',row)
  if m:
   k,s=m.groups()
   s=s.split('<!')[0].replace('<%>','').replace('<$>','').replace('<->','.').strip('. ')
   if k not in out:out[k]=s
   else:out[k]=None
 return {k:v for k,v in out.items() if v is not None}
editions={n[:2]:transcribe(root/n) for n in ['ZL3b-n.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt']}
# order counts (positive starting from the left, negative starting from the right) fixed by the anchors on either side.
# The unlabeled f37r.11 collation is right counted. Do NOT split on conjectural commas.
loc={'f36r':{20:(3,3),21:(3,4)},'f37r':{7:(1,7),25:(4,2),28:(4,-2),40:(6,-1),45:(7,-1),62:(9,-1),68:(10,-3),73:(11,2),75:(11,-2),76:(11,-1)},'f42r':{10:(17,-3)}}
# f37r.10 before plant break; kol,daiir keeps comma (uncertain), others kol.daiir.
def pull(f,j,book):
 line,pos=loc[f][j]
 t=editions[book][f+'.'+str(line)]
 if f=='f37r' and j==68:
  # immediately before the plant interruption in ZL RF IT; same left neighbor of ychey in VT
  assert t.count('.ychey.')==1
  return t.split('.ychey.')[0].split('.')[-1]
 w=t.split('.')
 return w[pos-1 if pos>0 else pos]
w=json.loads(Path('witness.json').read_text())
rows=[]
for f,data in w.items():
 for j,k,p,up in data['rows']:
  expected={'A':'daiin','B':'dain'}[k]
  gloss={'I':'aliī','H':'hālī','O':'aliō','V':'hālō'}[p] if not p.startswith('?') else p[1:]
  rule={'A':'i','B':'o'}[k]
  forms=[pull(f,j,e) for e in editions]
  rows.append(dict(f=f,no=j,line=loc[f][j][0],classID=k,reading=p,cap=up,agreement=[x==expected for x in forms],differences={a:t for a,t in zip(editions,forms) if t!=expected},sound_ok=scorelatin(gloss)==rule,marked_long=gloss.endswith('ī' if k=='A' else 'ō'),form_ok=norm(gloss) in ['ali'+rule,'hal'+rule],same_if_alt=all(x.replace('@152;','d')==expected for x in forms)))
def count(a):
 votes={k:Counter(r['reading'] for r in a if r['classID']==k) for k in 'AB'}
 return dict(n=len(a),hits={k:sum(r[k] for r in a) for k in ['sound_ok','marked_long','form_ok']},votes=votes,max_contextfree=sum(max(c.values(),default=0) for c in votes.values()))
new=[r for r in rows if r['f']!='f36r']
stats={k:count(a) for k,a in [('discovery',rows[:2]),('author_later',new),('strict_later',[r for r in new if all(r['agreement'])]),('any_later',[r for r in new if any(r['agreement'])]),('strict_w_alt_later',[r for r in new if r['same_if_alt']])]}
def alternate(first,second):
 # whole line identical (including boundaries and special signs), EXCEPT one @152; replaced by an alphabetic character
 cases=Counter()
 possible=0
 for l,t in editions[first].items():
  if t.count('@152;')!=1 or l not in editions[second]:continue
  possible+=1
  a,b=t.split('@152;')
  m=re.fullmatch(re.escape(a)+'([a-z])'+re.escape(b),editions[second][l])
  if m:cases[m[1]]+=1
 return dict(oneAltCommon=possible,exact_except=cases)
data=dict(exposed=24,new_total=sum(d['n'] for f,d in w.items() if f!='f36r'),rows=rows,stats=stats,order=list(editions),alt_checks={a+'_'+b:alternate(a,b) for a in ('RF','ZL') for b in editions if a!=b})
print(json.dumps(data,ensure_ascii=False,indent=1))
