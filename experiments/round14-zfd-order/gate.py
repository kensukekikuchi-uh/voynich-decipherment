# frozen eight-role order screen; never import any downloaded code
from pathlib import Path
from collections import Counter
from itertools import permutations, product
from functools import lru_cache
from bisect import bisect_left
from hashlib import sha256
import unicodedata as ud
import re,json,subprocess,sys
SLOTS={
 'A':('lešnaki','lupinji'),
 'B':('stlci','muntare','prah'),
 'C':('žafrana',),
 'D':('trikrat','3 krat','prsteh'),
 'E':('belim vinom',),
 'F':('ognju','vre'),
 'G':('devet krat','9 krat'),
 'H':('devet jutar','9 jutar')}
ORDER=''.join(SLOTS)
W=80
def check():
 for line in Path('LOCK').read_text().splitlines():
  h,p=line.split(None,1)
  assert sha256(Path(p).read_bytes()).hexdigest()==h,p
def words(s):
 s=ud.normalize('NFC',s.lower())
 s=re.sub(r'(?<=[^\W\d_])[\-\u00ad\u2010][ \t]*\n[ \t]*(?=[^\W\d_])','',s)
 s=re.sub(r'(?<=[^\W\d_])\d+','',s)
 return re.findall(r'[^\W\d_]+|\d+',s)
def pdf(path):
 return subprocess.check_output(['pdftotext','-layout',str(path),'-']).decode().split('\f')
@lru_cache(None)
def near(a,b):
 if a==b:return True
 if min(len(a),len(b))<4 or abs(len(a)-len(b))>1:return False
 if len(a)==len(b):return sum(x!=y for x,y in zip(a,b))==1
 if len(a)<len(b):a,b=b,a
 return any(a[:i]+a[i+1:]==b for i in range(len(a)))
alts={k:tuple(tuple(s.split())for s in vs)for k,vs in SLOTS.items()}
@lru_cache(None)
def matches(s,soft):
 return tuple((k,r)for k,vs in alts.items()for r in vs if s is None or s==r[0]or (soft and near(s,r[0])))
def events(ws,soft=True,wild=False):
 hits={k:[] for k in ORDER}
 for i,w in enumerate(ws):
  if w is None and not wild:continue
  for k,r in matches(w,soft):
   if len(r)==2 and (i+1>=len(ws) or (not (wild and ws[i+1] is None) and
        (ws[i+1] is None or not (ws[i+1]==r[1] or (soft and near(ws[i+1],r[1])))))):continue
   span=(i,i+len(r))
   if not hits[k] or hits[k][-1]!=span:hits[k].append(span)
 return {k:sorted(set(v)) for k,v in hits.items()}
def good(order):
 return all(k in order for k in 'CEF')and any(k in order for k in 'GH')
def chain(hits,order=ORDER,minroles=False):
 # Iterate admissible left boundaries. For each order subsequence an earlier ending never hurts.
 # Non-overlapping, in increasing order, no repeat of a slot. No data-dependent gap concessions.
 starts=sorted({x for vs in hits.values() for x,y in vs})
 if not starts:return ()
 if max(y for v in hits.values()for x,y in v)-starts[0]<=W:starts=starts[:1]
 ans=()
 for i in starts:
  # keyed by length AND bitmask of covered roles if selection depends on coverage
  state={(0,0):(i,())}
  for k in order:
   q=hits[k];tokenbit={'C':1,'E':2,'F':4,'G':8,'H':8}.get(k,0)if minroles else 0
   if not q:continue
   for (n,mask),(pos,a) in tuple(state.items()):
    j=bisect_left(q,(pos,))
    if j==len(q) or q[j][1]>i+W:continue
    u,v=q[j];key=(n+1,mask|tokenbit)
    if key not in state or state[key][0]>v:state[key]=(v,a+((k,u,v),))
  for (n,m),(end,a)in state.items():
   if n>len(ans) and (not minroles or m==15):ans=a
  if len(ans)==len(order):break
 return ans
def investigate(ws,soft,wild=False):
 ev=events(ws,soft,wild)
 plain=chain(ev)
 qual=chain(ev,minroles=True)
 return dict(n=len(ws),unknown=ws.count(None),score=len(plain),roles=len(qual),events=ev,
           pos=[(k,u+1,v)for k,u,v in (qual if qual and len(qual)==len(plain)else plain)])
def fixture():
 fs=[t[0].split()for t in SLOTS.values()]
 form=sum(fs,[])
 assert investigate(form,False)['score']==8
 assert investigate(form,False)['roles']==8
 assert investigate(sum(reversed(fs),[]),False)['score']==1
 assert investigate(fs[0]+['.']*W+sum(fs[1:],[]),False)['score']==7
 assert investigate([None]*12,True,True)['score']==8
 assert investigate([None]*100,True,False)['score']==0
 assert investigate([None]*5,True,True)['score']==5
 assert near('aaaa','aaab') and not near('aaa','aab') and not near('bbbb','baab')
 assert near('ogńju','ognju') and near('učenik','učenika') and not near('dva','dvač')
 assert words('riječi12 na-\nslov\n9')==['riječi','naslov','9']
def layout():
 p=pdf('karlobag.pdf')
 assert len(p)in (28,29)
 return {i:words(p[i-123])for i in range(131,148)}
def gate():
 check();fixture();r=layout()
 out={}
 for tag,soft in [('one',True),('exact',False)]:
  stats={p:investigate(ws,soft) for p,ws in r.items()}
  top=stats[135]
  d=Counter(len(chain(top['events'],perm))for perm in permutations(ORDER))
  rev=len(chain(top['events'],ORDER[::-1]))
  tail=sum(v for n,v in d.items()if n>=top['score'])
  other=max(s['score']for p,s in stats.items()if p!=135)
  out[tag]=dict(pass_gate=top['score']>other and top['score']>=5 and top['score']==top['roles']and rev<top['score'] and tail*20<=40320,
               other_best=other,reverse=rev,perm_distribution=dict(sorted(d.items())),tail=tail,N=sum(d.values()),pages=stats)
  assert sum(d.values())==40320
 return out
if __name__=='__main__':
 r=gate()
 Path('gate.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
 for k,e in r.items():
  print(k,{kk:v for kk,v in e.items()if kk!='pages'},'p135:',e['pages'][135])
  print('all scores',[(p,a['score'])for p,a in e['pages'].items()])

