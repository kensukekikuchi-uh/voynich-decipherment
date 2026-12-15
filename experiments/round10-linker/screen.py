"""Locus-internal synonym markers. An opportunity screen; no role assigned without independent evidence."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
import os,hashlib,json,itertools,re,random
H=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs')).resolve()
meta=json.loads((H/'transcription_sources.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(H/'PLAN-linker.md')=='09307f10899e30c3fcc5cc10d025336b1d4cfc19900cdcdbe1486607bb148e30'
def findfile(b):
 for root in (D,H.parent,H.parent/'structure'):
  f=root/b['source']
  if f.is_file():
   assert sha(f)==b['sha256']
   return f
 raise FileNotFoundError(b['source'])
def units(w):
 return len(re.findall('c[ktpf]h|ch|sh|[a-z]|@[0-9]+;',w))
families={'herbal':'cfp','person_and_tube':'nt','astronomical':'asz'}
def base(raw):
 return re.sub(r'<(?:![^>]*|%|\$)>','',raw).translate(str.maketrans('','','{} ')).strip()
def valid(x,special=False):return bool(re.fullmatch(r'(?:[a-z]|@[0-9]+;)+' if special else '[a-z]+',x))
def read(src):
 txt=findfile(meta[src]).read_text(encoding='latin1').splitlines()
 labels=[];body=[];nL=0
 # every physical line of a non-image-adjacent type breaks the relevant group
 last=None
 for s in txt:
  if not s.startswith('<f'):continue
  a=re.fullmatch(r'<(f[^.>]+)\.([^,>]+),(.)([A-Z][a-z0-9])>\s*(.*)',s.strip())
  if not a:last=None;continue
  k,n,sep,t,v=a.groups();rid=k+'.'+n;v=base(v)
  if t=='P0':
   r=[]
   for w in re.split(r'\.|<->|<~>',v):
    if valid(w):r.append(w)
    else:
     if r:body.append(r)
     r=[]
   if r:body.append(r)
  if t[0]!='L' or t[1] not in 'cfpntasz':last=None;continue
  nL+=1
  if sep=='+' and last==(k,t):labels[-1][-1].append(v)
  else:labels.append([rid,int(re.findall('[0-9]+',k)[0]),sep,t[1],[v]])
  last=(k,t)
 return nL,labels,body
def seg(M,letters,policy):
 r=[]
 for rid,fn,sep,t,vs in M:
  if t not in letters:continue
  if policy in ('main','special'):
   if sep!='@' or len(vs)!=1:continue
   words=vs[0].split('.')
  else:
   words='.'.join(vs).replace(',','.').split('.')
  r.append((rid,fn,tuple(words)))
 return r
def cmp(l,freq,denom,nmin=3,cap=2):
 # At most two possible positions in each 3..6-token group.
 out=defaultdict(list);opportunities=0;rare=0
 for key,fn,ws in l:
  if not 3<=len(ws)<=6:continue
  for j in (1,2):
   if not (1<=len(ws)-j-1<=3):continue
   lft,rgt=ws[:j],ws[j+1:]
   if lft==rgt or min(sum(map(units,lft)),sum(map(units,rgt)))<nmin:continue
   opportunities+=1
   mid=ws[j]
   if units(mid)>cap or 100*freq[mid]>denom:continue
   out[mid].append((key,fn,lft,rgt));rare+=1
 return out,opportunities,rare
def disjoint(a,b):
 return a[1]!=b[1] and a[2]!=b[2] and a[3]!=b[3]
def train_test(out):
 cand={}
 for m,rows in out.items():
  pairs=[];triples=[]
  for a,b in combinations((e for e in rows if e[1]%2),2):
   if not disjoint(a,b):continue
   pairs.append([a[0],b[0]])
   for c in rows:
    if c[1]%2==0 and disjoint(a,c) and disjoint(b,c):triples.append([a[0],b[0],c[0]])
  if pairs:cand[m]=dict(odd=pairs,triples=triples)
 return cand
def max_hit(out):
 cand=train_test(out)
 return max([0]+[len(y['triples']) for y in cand.values()])
def run(src):
 nL,M,body=read(src)
 freq=Counter(w for a in body for w in a);denom=sum(freq.values())
 allres=dict(body=denom,labeled_lines=nL,groups=len(M),checks={})
 for group,letters in [*families.items(),('all','cfpntasz')]:
  for policy in (['main'] if group!='all' else ['special','wide']):
   raw=seg(M,letters,policy)
   filt=[a for a in raw if all(valid(w,policy!='main') for w in a[-1])]
   cfg=dict(nmin=1 if policy=='wide' else 3)
   out,opp,n=cmp(filt,freq,denom,**cfg)
   cand=train_test(out);v=max_hit(out)
   res=dict(selected=len(raw),clean=len(filt),unread=len(raw)-len(filt),
    all_slots_by_length=Counter(len(a[-1]) for a in raw),clean_by_length=Counter(len(a[-1]) for a in filt),
    rule_slots=opp,short_rare=n,strict_1=sum(len(z) for x,z in out.items() if units(x)==1),
    distinct=len(out),max_count=max([0]+list(map(len,out.values()))),odd_pairs=cand,max_valid_triples=v,
    audit={mid:dict(p0=freq[mid],ids=[r[0] for r in rows]) for mid,rows in sorted(out.items())},
    null_shuffled_p=1.0,null_prose_p=1.0,null_reason='maximum=0, all null results are >= 0')
   if v:
    rng=random.Random(204171)
    pools={i:[p[q:q+i] for p in body for q in range(len(p)-i+1)] for i in range(3,7)}
    permutation=[w for a in filt for w in a[-1]]
    hits=[0,0]
    for i in range(10000):
     rng.shuffle(permutation);idx=iter(permutation)
     aa=[(r,f,tuple(itertools.islice(idx,len(ws)))) for r,f,ws in filt]
     bb=[(r,f,tuple(rng.choice(pools[len(ws)]))) for r,f,ws in filt if 3<=len(ws)<=6]
     for j,xx in enumerate([aa,bb]):hits[j]+=max_hit(cmp(xx,freq,denom,**cfg)[0])>=v
    res.update(null_shuffled_p=(1+hits[0])/10001,null_prose_p=(1+hits[1])/10001,null_reason='plus-one tail, both against max per group')
   allres['checks'][group+'_'+policy]=res
 return allres
if __name__=='__main__':
 data={s:run(s) for s in meta}
 target=H/'screen.json'
 target.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n');print(sha(target))
 for s,r in data.items():
  print(s,r['body'],r['labeled_lines'])
  for j,a in r['checks'].items():print(j,a['selected'],a['clean'],a['clean_by_length'],a['rule_slots'],a['short_rare'],a['distinct'],a['max_count'],a['max_valid_triples'])

