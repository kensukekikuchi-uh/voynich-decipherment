"""Only locus verification: no inference of a reading or a plant."""
import re,os,hashlib,json,sys,csv,io,itertools
from collections import defaultdict,Counter
from pathlib import Path
R=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
K=Path(os.environ.get('VM_KOV',R/'kov'))
def get(p,h):
 b=p.read_bytes()
 assert hashlib.sha256(b).hexdigest()==h,p
 return b
public={}
for row in Path(__file__).with_name('INPUT.sha256').read_text().strip().splitlines():
 h,p=row.split()
 public[p]=get(K/p,h)
L=public['eva_ivtff.txt'];guide=public['README_TRANSLATION.md']
for f in ['README_TRANSLATION.md','eva_ivtff.txt']:assert public['early-'+f]==public[f]
assert b'context-dependent connector'in public['final_report_v10.md'].lower()and b'starting many recipes'in public['VOYNICH_DECODED_FINAL_REPORT.md'].lower()
assert all(x in guide for x in [b'f71r',b'f114r.29',b'almost every recipe'])
q=re.search(r'f114r\.29.*?\n> \x60([^\n]+)\x60',guide.decode())[1].replace('...',' ').split()
assert q==['daiin','ordaiin','oeedy','cheodeey']
z=json.loads(public['zodiac_plants.json'])['f71r']
a=[v['voynich_word'] for v in z['matches']];assert a==['ald','choly'] and z['sign']=='Aries'
st=public['recipe_starters.csv'].decode()
assert b'**f114r.29**: leaf/foliage' in public['f114r.md']
M=R/'round28-montiel'
get(M/'packet.py','8088da2b91e9e97fa76f3356e5a65171f69e6c61ac880d4e3bd4de7bac80b46f')
get(M/'endings.py','72c2085194e2eb9eab676e70504c780d27eabec5f646cfe27aa0ce912c6264d0')
held=json.loads(get(M/'endings.json','97d9714a8974ca36bdd33274b78e971bb779035aafdfda1371a0badea0df54d6'))['held']
sys.path.insert(0,str(M))
from endings import iv,assign,lines,read,uncertain,clean,capacity
def author():
 D=defaultdict(lambda:defaultdict(dict))
 for raw in L.decode('latin1').splitlines():
  m=re.match(r'^<((f[^.>]+)\.\d+),[^>;]+;(\w)>\s*(.*)$',raw)
  if not m:continue
  k,p,e,s=m.groups()
  if p not in {'f114r','f71r'} and not (e=='H' and re.match(r'^f1(?:0[3-8]|1[1-6])[rv]$',p)):continue
  assert k not in D[e][p],k
  D[e][p][k]=re.sub('<[^>]*>','',s.lower().replace('<->','.').replace('<~>','.'))
 return D
def norm(D):return {k:s.replace('!','').strip()for k,s in D.items()}
def tok(s):return [w for w in s.split('.')if w]
def reaches(D,groups,wild):
 # At group boundaries skip any number of symbols, including none, never between symbols of a group.
 S={(0,0)}
 for raw in D:
  out=set()
  for stream in raw:
   starts=S
   for c in stream:
    nxt={(0,0)}
    for g,i in starts:
     if i==0:nxt.add((g,0))
     if (wild and c=='?')or c==groups[g][i]:
      g,i=(g+1,0)if i+1==len(groups[g])else(g,i+1)
      if g==len(groups):return True
      nxt.add((g,i))
    starts=nxt
   out|=starts
  S=out
 return False
def hit(D,terms=q,flex=False,ordered=True):
 groups=[terms[:2],*[[x]for x in terms[2:]]]if ordered and len(terms)>1 else [[x]for x in terms]
 if flex:return reaches(([clean(s)for s in iv.variants(raw)] for raw in D.values()),[''.join(g)for g in groups],True)
 return reaches(([tok(raw)]for raw in D.values()),groups,False)
def trace(D,terms=q):
 def mode(flex):
  return dict(words={w:[k for k,s in D.items()if hit({k:s},[w],flex)]for w in terms},adjacent=hit(D,terms[:2],flex),ordered=hit(D,terms,flex),all_gaps_allowed=hit(D,terms,flex,False))
 return dict(exact=mode(False),relaxed=mode(True))
def pair(D):
 return {w:{'hard':[[k,i]for k,v in D.items()for i,x in enumerate(tok(v),1)if x==w],'inside_or_whole':[[k,x]for k,v in D.items()for x in tok(v)if w in x],'anywhere_within_location':[k for k,v in D.items()if hit({k:v},[w],True)],'continuous_panel':hit(D,[w],True)}for w in a}
def checks():
 assert not hit({1:'a.b.c.d'},['b','c','a','d'])
 assert not hit({1:'a.b.c.d'},['a','c','d'])
 assert hit({1:'a.b.c.d'},['a','b','d'])
 assert not hit({1:'[ab:zz].xx',2:'[uv:rr]'},['ab','zz','uv'],True)
 assert hit({1:'[ab:zz].xx',2:'[uv:rr]'},['ab','x','uv'],True)
 n=0
 for X in itertools.product(['','a','a.b','bb','ab?','[a:b]?','[a:b]b', '[aa:?]'],repeat=3):
  forms=[''.join(map(clean,s))for s in itertools.product(*(iv.variants(t)for t in X))]
  for Q in [['a','b','a'],['a','a','a','b'],['ab','b','b'],['ba']]:
   gs=[''.join(Q[:2]),*Q[2:]]
   direct=any(re.search('.*'.join(''.join('['+x+'?]'for x in g)for g in gs),s)for s in forms)
   assert direct==hit(dict(enumerate(X)),Q,True),(X,Q)
   n+=1
 return n
def verify():
 rows={}
 for e,panels in list(('Guide_'+n,D)for n,D in author().items())+[(e,iv.sample(e))for e in iv.files]:
  out={}
  if 'f114r' in panels:
   D=norm(panels['f114r']);k='f114r.29';assert k in D
   T=tok(D[k])
   first=[i for i,x in enumerate(T)if iv.clear(x)];ii=next(i for i in first if i+1 in first and sum(j>i+2 for j in first)>=2)
   later=[j for j in first if j>=ii+3]
   ctrl=[T[i] for i in (ii,ii+1,later[0],later[-1])]
   assert hit({k:D[k]},ctrl)and hit({k:D[k]},ctrl,True)
   out['procedure']=dict(locations=len(D),raw_line=D[k],same_pattern_control=ctrl,claimed_line=trace({k:D[k]}),full_page=trace(D))
  if 'f71r'in panels:
   D=norm(panels['f71r']);out['zodiac']=dict(locations=len(D),end_first=D.get('f71r.1','')[-71:],matches=pair(D))
  rows[e]=out
 return dict(author_commit='646580b9f4d563230691a05a71cd9dc7ba83e8b1',introduction_commit='8e0f7b83bc32fe7431cfc4a24b787761dbeddf99',introduction_same_bytes=True,controls=checks(),procedure=q,zodiac=a,editions=rows)
if __name__=='__main__':print(json.dumps(verify(),indent=2))

