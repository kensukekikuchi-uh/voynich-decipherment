"""A locked, out-of-leaf comparison of neighboring words, not a transliteration key."""
import os,sys,re,hashlib,json,random,subprocess
from pathlib import Path
from dataclasses import dataclass
from collections import Counter,defaultdict
from itertools import product
from fractions import Fraction as Fr
D=Path(__file__).resolve().parent
FILES={'ZL':'ZL3b-n.txt','IT':'IT2a-n.txt','GC':'GC2a-n.txt','RF':'RF1b-e.txt'}
HASH={'ZL':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc','IT':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5','RF':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782','GC':'b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f'}
PRE='e00c504f689c28ae5bf9ea230d907f3d4fc228ad1b1f0a165b51c9ee4a986e3a'
def digest(b):return hashlib.sha256(b).hexdigest()
def read(edition):
 f=FILES[edition]; h=HASH[edition]; cache=Path(os.environ.get('CONTEXT_CACHE','/tmp/voy_context'))
 for base in (cache,D.parent,D.parent/'structure',D.parent/'calendar'):
  p=base/f
  if p.is_file() and digest(p.read_bytes())==h:return p.read_bytes().decode('latin1')
 if '--fetch' not in sys.argv:raise FileNotFoundError(f)
 b=subprocess.check_output(['curl','-fsSL','--max-time','90','--retry','2','https://www.voynich.nu/data/'+f])
 assert digest(b)==h
 cache.mkdir(exist_ok=True,parents=True)
 with (cache/f).open('xb')as fh:fh.write(b)
 return b.decode('latin1')
def assigned(z):
 return {p:int(h) for p,h in re.findall(r'^<(f\d+[rv]\d*)>\s+<![^>]*?\$H=([12345])(?: |>).*?$',z,flags=re.M)}
def parse(data,hands):
 lines={}
 for line in data.splitlines():
  m=re.match(r'^<((f(\d+)[rv]\d*)\.\d+),.P0>\s*(.+)$',line)
  if not m:continue
  key,page,f,t=m.groups();f=int(f)
  if page not in hands or f in (67,68,88,99):continue
  assert key not in lines
  # A <-> is left in the affected token. It will not validate, preventing use as center or on either side.
  txt=re.sub(r'<![^>]*>|<%>|<\$>','',t).strip()
  # Do not convert commas, merge, strip ligature indicators or retain pieces of alternatives.
  lines[key]=(f,hands[page],txt.split('.'))
 return lines
@dataclass(frozen=True)
class Item:
 loc:str
 pos:int
 n:int
 leaf:int
 hand:int
 g:str
 cross:bool
 a:str
 b:str
 w:str
 left:str
 right:str
 @property
 def frame(self):return self.a+'_'+self.b
 @property
 def code(self):return self.loc+':'+str(self.pos)
def motif(w,gc=False):
 ms=list(re.finditer(r'(?=(H|K|h1|k1))' if gc else r'(?=(c[ktpf]h|[ktpf]ch))',w))
 if len(ms)!=1:return
 t=ms[0][1];i=ms[0].start();j=i+len(t)
 if not i or j==len(w):return
 if gc:
  g={'h1':'k','k1':'t','H':'k','K':'t'}[t];cross=len(t)==1
 else:
  cross=t[0]=='c';g=t[1] if cross else t[0]
  if g not in 'kt':return
 return g,cross,w[:i],w[j:]
def corpus(ed,hands):
 lines=parse(read(ed),hands)
 gc=ed=='GC'; valid=re.compile(r'[a-zA-Z0-9]+' if gc else r'[a-z]+').fullmatch
 ins=('oHosap','oh1osap','1coK9','1cok19') if gc else ('ockhosam','okchosam','cheocthy','cheotchy')
 d={k:[]for k in ins};ct=defaultdict(Counter);v=[]
 for loc,(f,h,words) in lines.items():
  z=ct['H'+str(h)];z['lines']+=1;z['slots']+=len(words)
  for i,w in enumerate(words):
   if not valid(w):continue
   z['clean']+=1
   if w in d:d[w].append(loc+':'+str(i+1))
   y=motif(w,gc)
   if y:z['words_with_motif']+=1
   if not (0<i<len(words)-1 and valid(words[i-1])and valid(words[i+1])):continue
   z['triples']+=1
   if not y:continue
   z['center_motif']+=1
   v.append(Item(loc,i+1,len(words),f,h,*y,w,words[i-1],words[i+1]))
 return v,dict(counts=dict(ct),queries=d)
def changes(z,x):
 d={(a.loc,a.n,a.pos,a.left,a.right):a for a in x}
 ct=Counter();moves=[]
 for a in z:
  b=d.get((a.loc,a.n,a.pos,a.left,a.right))
  if not b:continue
  ct['aligned_and_motif_both']+=1
  if a.w==b.w:ct['same']+=1
  elif a.g==b.g and a.frame==b.frame and a.cross!=b.cross:
   ct['opposite']+=1;moves.append([a.code,a.w,b.w,a.left,a.right])
  else:ct['other']+=1
 return dict(counts=ct,opposite=moves)
def score(a,pool):
 n=len(pool);l=[b for b in pool if b.left==a.left];r=[b for b in pool if b.right==a.right]
 j=[b for b in l if b.right==a.right]
 matches=[[b.code,b.w,b.left,b.right]for b in pool if b.left==a.left or b.right==a.right]
 return Fr(len(l)+len(r),2*n),Fr(len(j),n),[n,len(l),len(r),len(j)],matches
def donoridx(v):
 d=defaultdict(list)
 for a in v:d[a.frame,a.g,a.cross].append(a)
 return d
def test(testv,trainv,opp):
 idx=donoridx(trainv);ct=Counter();records=[]
 assert not set(x.leaf for x in testv)&set(x.leaf for x in trainv)
 for a in testv:
  v=not a.cross if opp else a.cross;b='t'if a.g=='k'else'k'
  same=idx.get((a.frame,a.g,v),[]);other=idx.get((a.frame,b,v),[])
  ct['targets']+=1
  if same:ct['same_available']+=1
  if other:ct['other_available']+=1
  if not(same and other):continue
  ct['eligible']+=1
  both=all((a.frame,g,not v)in idx for g in ('k','t'))
  if both:ct['four_way']+=1
  records.append((a,score(a,same),score(a,other),both))
 return ct,records
def flip(vals):
 # Exact integerized sign flip to avoid asymmetric ties.
 from math import lcm
 vals=[x for x in vals if x]
 if not vals:return dict(method='zero',p=1.0,draws=1)
 l=lcm(*(x.denominator for x in vals));weights=[int(x*l)for x in vals]
 obs=sum(weights)
 if len(vals)<=16:
  n=2**len(vals);ge=sum(sum(a*b for a,b in zip(weights,v))>=obs for v in product([1,-1],repeat=len(vals)))
  return dict(method='exact',draws=n,p=ge/n)
 rng=random.Random(887099)
 ge=sum(sum((1 if rng.getrandbits(1) else -1)*w for w in weights)>=obs for i in range(20000))
 return dict(method='MC',draws=20000,p=(1+ge)/20001)
def summarize(recs):
 cnt=Counter(a.leaf for a,*_ in recs)
 cols=[Fr(0)]*4;contrib=defaultdict(Fr);raw=Counter();details=[]
 for a,b,c,both in recs:
  weight=Fr(1,cnt[a.leaf]*len(cnt))
  for i,x in enumerate((b[0],c[0],b[1],c[1])):cols[i]+=x*weight
  contrib[a.frame]+=(b[0]-c[0])*weight
  for s,z in [('sameG',b),('diffG',c)]:
   for k,num in zip(('candidate_pairs','left_pairs','right_pairs','joint_pairs'),z[2]):
    raw[s+'_'+k]+=num
  details.append(dict(id=a.code,hand=a.hand,frame=a.frame,triple=[a.left,a.w,a.right],four=both,
               sameG=b[2],diffG=c[2],sameMatches=b[3],diffMatches=c[3]))
 assert sum(contrib.values(),Fr(0))==cols[0]-cols[1]
 return dict(n=len(recs),leaves=len(cnt),frames=len(contrib),informative=sum(v!=0 for v in contrib.values()),
             avg=[float(x)for x in cols] if recs else None,delta=float(cols[0]-cols[1])if recs else None,
             aggregate=raw,reference=flip(contrib.values()),by_frame={k:str(v)for k,v in contrib.items()},cases=details)
def tests(v,opp):
 odd=[x for x in v if x.hand in (1,2)and x.leaf%2==1]
 out={};pooled=[]
 for h in [1,2,3]:
  donors=[x for x in odd if x.hand==h or h==3]
  targets=[x for x in v if x.hand==h and (h==3 or x.leaf%2==0)]
  c,t=test(targets,donors,opp);four=[z for z in t if z[-1]]
  out['H'+str(h)]=dict(training=len(donors),coverage=c,result=summarize(t),all_four=summarize(four))
  if h<3:pooled+=t
 out['pooled']=dict(result=summarize(pooled),all_four=summarize([z for z in pooled if z[-1]]))
 return out
def check():
 for a,b in [('ockhy','okchy'),('cheocthy','cheotchy'),('qockhdy','qokchdy')]:
  m=motif(a);z=motif(b)
  assert m[1] and not z[1] and m[0]==z[0] and m[2:]==z[2:]
 assert motif('1coK9',True)==('t',True,'1co','9')
 assert motif('1cok19',True)==('t',False,'1co','9')
 for word in ['ckhy','ockh','okch','kche','okchockhy','okchophyckhy','okchcphy','opchy','ocfhy']:assert motif(word)is None
 def row(f,w,l,r):return Item(f'f{f}r.1',2,3,f,1,*motif(w),w,l,r)
 good=row(2,'ockhy','a','b');bad=row(4,'ockhy','c','d');don=[row(1,'okchy','a','b'),row(3,'otchy','c','d')]
 assert summarize(test([good],don,True)[1])['delta']==1
 assert summarize(test([bad],don,True)[1])['delta']==-1
 assert summarize(test([good,bad],don,True)[1])['informative']==0
 assert test([good],don[:1],True)[1]==[]
 assert test([good],don,False)[1]==[]
 assert flip([Fr(1)]*5)['p']==1/32
 assert digest((D/'before.md').read_bytes())==PRE
def run():
 check()
 hands=assigned(read('ZL'));editions={};eddata={}
 for ed in FILES:
  v,meta=corpus(ed,hands);eddata[ed]=v
  e=dict(**meta,transfer=tests(v,True),exact_control=tests(v,False));editions[ed]=e
  print(ed,meta['queries'])
  for task in ('transfer','exact_control'):
   for h in ('H1','H2','pooled','H3'):
    a=e[task][h];b=a['result']
    print(task,h,a.get('coverage',{}).get('targets'),b['n'],b['leaves'],b['frames'],b['informative'],b['delta'],b['reference']['p'],b['aggregate'].get('sameG_joint_pairs'))
 align={ed:changes(eddata['ZL'],eddata[ed]) for ed in ('IT','RF')}
 for ed,a in align.items():print('aligned',ed,a['counts'])
 result=dict(locked=PRE,source_hashes=HASH,editions=editions,concordance=align)
 raw=json.dumps(result,indent=1,sort_keys=True)+'\n'
 path=D/'scores.json'
 if '--make'in sys.argv:path.write_text(raw)
 else:assert path.read_text()==raw
if __name__=='__main__':run()
