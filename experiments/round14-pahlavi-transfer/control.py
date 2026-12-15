"""Positive-control paired TITUS manuscript edition alignment; output aggregate checks only."""
import html,hashlib,json,os,re,sys,unicodedata
from collections import defaultdict, Counter
from pathlib import Path
from urllib.request import urlopen,Request
H=Path(__file__).resolve().parent;D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'))
D.mkdir(parents=True,exist_ok=True)
sources={
'm14-snlt.htm':('https://titus.uni-frankfurt.de/texte/etcs/iran/miran/mpers/snstrl/snstrt.htm','348df8e3534bc7898f05da140159654efff645a5bc01d63fbf1e5ba25837e586'),
'm14-snst.htm':('https://titus.uni-frankfurt.de/texte/etcs/iran/miran/mpers/snstrs/snstrt.htm','506b2b719e272ae6bec0439cb46959720d5ac1d341266a912672f3a3702bc040')}
for line in (H/'locked-control.txt').read_text().splitlines():
 d,p=line.split();assert hashlib.sha256((H/p).read_bytes()).hexdigest()==d

def get(fn):
 f=D/fn;url,dig=sources[fn]
 if not f.exists() and '--fetch' in sys.argv:
  with urlopen(Request(url,headers={'User-Agent':'VoynichControl/1.0'}),timeout=100)as r:b=r.read()
  assert hashlib.sha256(b).hexdigest()==dig;f.write_bytes(b)
 assert hashlib.sha256(f.read_bytes()).hexdigest()==dig
 return f.read_text('utf8',errors='replace')

def norm(x):
 x=unicodedata.normalize('NFC',html.unescape(x)).replace('-','').replace('\\','')
 return x if x and all(unicodedata.category(c)[0] in 'LM' or c in "'՚" for c in x) else None
def extract(h,kind):
 x=re.split(r'<A NAME="(Sns_[^"]+)"',h)
 names=x[1::2];blocks=[]
 for s in x[2::2]:
  a=[norm(t) if k==kind else None for k,t in re.findall(r'<a id=mipht([ls])16 [^>]*>(.*?)</a>',s,re.I|re.S)]
  blocks.append(a)
 return names,blocks
names,L=extract(get('m14-snlt.htm'),'l');names2,S=extract(get('m14-snst.htm'),'s')
# Equal anchor counts, 17 mismatched names (numeric 10 vs digit + capital O in two §§).
# Skip the interval where EITHER delimiter differs; keep the corresponding paragraph as an empty gap.
assert len(names)==len(names2)==2565
bad={i for i,(a,b) in enumerate(zip(names,names2)) if a!=b}
assert len(bad)==17 and all(names2[j].replace('_1O','_10')==names[j] for j in bad)
rejected={i for j in bad for i in (j-1,j)}
assert all(i>=0 for i in rejected)
T='dyn';Y='dēn'
def mv(v,by=1):return v[by:]+v[:by]
def test(rows,before,after,head,limit):
 ctrl=Counter();nb=len(rows)
 for k,x,y in rows:
  s=k.split('_')[1]
  if not s==head:continue
  if len(x)<limit:continue
  ctrl['blocks']+=1
  for i,(a,b) in enumerate(zip(x,y)):
   if not a or not b:continue
   ctrl['all']+=1
   if a not in before:continue
   ctrl['covered']+=1
   ctrl['correct']+=int(before[a]==b)
   if limit==1:continue
   if y[i-1] and y[(i+1)%len(y)]:
    ctrl['control_n']+=1;ctrl['zero']+=int(before[a]==b)
    ctrl['prev']+=int(before[a]==y[i-1]);ctrl['next']+=int(before[a]==y[(i+1)%len(y)])
 return dict(ctrl)
rows=[];stats=defaultdict(Counter);chapters=defaultdict(list);p=None
for i,(k,x,y) in enumerate(zip(names,L,S)):
 m=re.fullmatch(r'Sns_(MT|ST)_(\d+)_([^_]+)',k)
 if m:
  p=[k,[],[]];chapters[m.group(1)+'_'+m.group(2)].append(p)
 elif re.fullmatch(r'Sns_(MT|ST)(?:_\d+)?',k):p=None
 if i in rejected:continue
 if p is not None:p[1].extend(x);p[2].extend(y)
 if not x and not y:continue
 a=stats[k.split('_')[1]]
 a['nonempty']+=1;a['links_L']+=len(x);a['links_S']+=len(y)
 a['T_total']+=x.count(T);a['Y_total']+=y.count(Y)
 if len(x)!=len(y):a['unequal']+=1;continue
 a['equal']+=1;rows.append((k,x,y));a['equal_slots']+=len(x)
 for q,w in zip(x,y):
  if not q or not w:continue
  a['kept']+=1;a['T']+=(q==T);a['Y']+=(w==Y);a['correct']+=(q==T and w==Y)
learn=defaultdict(Counter)
for k,x,y in rows:
 if not k.startswith('Sns_MT_'):continue
 for q,w in zip(x,y):
  if q and w:learn[q][w]+=1
model={}
for a,c in learn.items():
 w,n=c.most_common(1)[0];z=sum(c.values())
 if z>=2 and 2*n>z:model[a]=w
B=Counter();flags={}
for h,ps in chapters.items():
 a=[int(T in q) for k,q,w in ps];b=[int(Y in w) for k,q,w in ps]
 B['paragraphs']+=len(ps);B['T']+=sum(a);B['Y']+=sum(b)
 B['both']+=sum(i*j for i,j in zip(a,b))
 if len(ps)<2:continue
 B['multi']+=len(ps)
 B['unshifted']+=sum(i*j for i,j in zip(a,b));B['prev']+=sum(i*j for i,j in zip(a,mv(b,-1)));B['next']+=sum(i*j for i,j in zip(a,mv(b,1)))
 for j,(k,q,w)in enumerate(ps):
  if a[j] or b[j]:flags[k]=[a[j],b[j]]
out={'source':sources,'anchors':len(names),'rejected_intervals':len(rejected),'by_section':dict(stats),'all':dict(sum(stats.values(),Counter())),
     'train_types':len(learn),'learned':len(model),'T_prediction_equals_Y':model.get(T)==Y,
     'held':test(rows,model,None,'ST',1),'controls':test(rows,model,None,'ST',2),
     'paragraphs':dict(B),'locations_L_S':flags}
print({k:v for k,v in out.items()if k not in ('source','locations_L_S')})
(H/'control-result.json').write_text(json.dumps(out,indent=1,ensure_ascii=False)+'\n')
