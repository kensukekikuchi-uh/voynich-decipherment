"""Public source readers and exactly invertible, visibly delimited run transcription."""
from pathlib import Path
import os,sys,hashlib,gzip,json,re,itertools,math
from collections import Counter,defaultdict
from typing import NamedTuple
from dataclasses import replace
D=Path(__file__).resolve().parent
R=Path(os.environ.get('VM_ROOT',D.parent))
W=R/'round4-word-coarsening'
def digest(b):return hashlib.sha256(b).hexdigest()
def lock(p,expected):
    assert digest(p.read_bytes())==expected,p.name
assert __debug__
lock(D/'PLAN.txt','710f2db25cf8831e2515c27ff54163afb5723fd59b7b32bf3002ebd60e3318fb')
lock(W/'SHA256SUMS','34c40daa6f9ed3e10a84079fc535a5e7dd90f40f00efdbef2365d3c60dea2214')
for line in (W/'SHA256SUMS').read_text().splitlines():
    h,p=line.split();lock(W/p,h)
sys.path.insert(0,str(W))
import donors as source
from donors import prepare,frame,lower,code
from codec import Line
from metrics import Layout,features,trial
def write(name,data,compress=False):
    if not compress:(D/name).write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    else:
        raw=(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n').encode()
        with (D/name).open('wb')as h:
            with gzip.GzipFile(filename='',fileobj=h,mode='wb',mtime=0)as f:f.write(raw)
    print(name,digest((D/name).read_bytes()),flush=True)
def load(name):
    data=(D/name).read_bytes()
    if name.endswith('.gz'):data=gzip.decompress(data)
    return json.loads(data)
class Run(NamedTuple):
    x:str
    d:int
    train:bool
    left:bool
    right:bool
    outgoing:bool
    follower:str
    page:str
    line:int
    j:int
    def loc(self):return f'{self.page}.{self.line}:{self.j+1}'
    def full(self):return self.left and self.right
def inflate(row,durations):
    assert len(durations)==len(row.words)
    words=[];marks=[]
    for i,(x,d) in enumerate(zip(row.words,durations)):
        assert d>0 and (x or d==1)
        if i:marks.append(row.marks[i-1])
        words.extend([x]*d);marks.extend(['.']*(d-1))
    return replace(row,words=tuple(words),marks=tuple(marks))
def scan(row):
    # mark '|' encodes a figure, not an ordinary dot. Unknown words are single placeholders.
    w=row.words;m=row.marks;n=len(w);i=0;words=[];marks=[];ds=[];runs=[]
    assert len(m)==n-1 and set(m)<=set('.|')
    while i<n:
        x=w[i];k=i+1
        while k<n and x and m[k-1]=='.'and w[k]==x:k+=1
        words.append(x);ds.append(k-i)
        if i:marks.append(m[i-1])
        if x:
            left=i==0 or m[i-1]=='|' or bool(w[i-1])
            right=k==n or m[k-1]=='|' or bool(w[k])
            opp=i+1<n and m[i]=='.' and bool(w[i+1])
            following=w[k]if k<n and m[k-1]=='.'else''
            runs.append(Run(x,k-i,lower(row),left,right,opp,following,row.page,row.no,i))
        i=k
    reduced=replace(row,words=tuple(words),marks=tuple(marks))
    assert inflate(reduced,ds)==row
    return reduced,tuple(ds),runs
def collapse(rows):
    labels=[];durations=[];events=[]
    for row in rows:
        r,d,s=scan(row);labels.append(r);durations.append(d);events+=s
    return labels,durations,events
def hist(events,part=None):
    return Counter((r.x,r.d)for r in events if r.full()and(part is None or part==r.train))
def group(counts):
    h=defaultdict(Counter)
    for (x,d),n in counts.items():h[x][d]=n
    return h
def key(tab):
    return {x:min(a,key=lambda d:(-a[d],d))for x,a in tab.items()}
def burden(tab):return sum(sum(hist.values())-max(hist.values())for hist in tab.values())
def witness(events):
    # no lexical content exported, just run locations and identity digests.
    z=group(hist(events));ma=key(group(hist(events,True)))
    first={};seen={}
    for r in events:
        if r.full() and r.x in z and len(z[r.x])>1:
            k=(r.x,r.d,r.train)
            if k not in first:first[k]=r.loc()
    for (x,d,t),v in first.items():
        h=seen.setdefault(code(x),{});h.setdefault('A' if t else 'B',{})[str(d)]=v
    sites=[]
    for r in events:
        if r.d==1 and (r.train or not r.left or not r.outgoing or ma.get(r.x,1)==1):continue
        sites.append(dict(loc=r.loc(),duration=r.d,censored=not r.full(),eligible=r.left and r.outgoing,
                known=r.x in ma,fromA=ma.get(r.x,1),A=r.train,id=code(r.x)))
    return dict(conflicts=seen,sites=sites)
def fit(events):
    allfreq=group(hist(events));train=group(hist(events,True));test=group(hist(events,False));model=key(train)
    preds={};whole={}
    for s in ('known','novel','all'):
        def keep(r):
            return not r.train and (s=='all'or (r.x in model)==(s=='known'))
        p=[r for r in events if keep(r) and r.left and r.outgoing]
        m=[r for r in events if keep(r) and r.full()]
        c=Counter((r.d>1,model.get(r.x,1)>1)for r in p)
        preds[s]=dict(n=len(p),tp=c[True,True],fn=c[True,False],fp=c[False,True],tn=c[False,False])
        whole[s]=dict(n=len(m),matches=sum(model.get(r.x,1)==r.d for r in m),repeat=sum(r.d>1 for r in m),
                     repeat_matches=sum(r.d>1 and model.get(r.x,1)==r.d for r in m))
    result=dict(predict=preds,whole=whole,all_table_min=burden(allfreq),A_table_min=burden(train),
                B_table_min=burden(test),cross_conflicts=sum(bool(set(d)-set(train[x]))for x,d in test.items()if x in train),
                codes=len(allfreq),A_codes=len(train),A_codes_repeat=sum(k>1 for k in model.values()),
                A_modes_digest=code(json.dumps(sorted(model.items()))),ambiguous_codes=sum(len(a)>1 for a in allfreq.values()))
    for label,a in [('A',[r for r in events if r.train]),('B',[r for r in events if not r.train])]:
        result[label]=dict(all_runs=len(a),slots=sum(r.d for r in a),complete=sum(r.full()for r in a),
            lengths=Counter(r.d for r in a),complete_lengths=Counter(r.d for r in a if r.full()))
    return result
def followers(events):
    train=[r for r in events if r.train]
    vocab=set(r.x for r in train)
    by_x=defaultdict(Counter);marg=Counter()
    for r in train:
        if r.full()and r.follower:
            by_x[r.x][r.follower]+=1;marg[r.follower]+=1
    frequent=sorted(marg,key=lambda y:(-marg[y],y))
    assert len(frequent)>1
    outcomes=[]
    for r in events:
        if r.train or not r.full() or not r.follower:continue
        x,y=r.x,r.follower
        baseline=next(t for t in frequent if t!=x)
        model=min(by_x[x],key=lambda f:(-by_x[x][f],f))if by_x[x]else baseline
        a=len(vocab)+1-int(x in vocab)
        null=(marg[y]+.5)/(marg.total()-marg[x]+a/2)
        alt=(by_x[x][y]+8*null)/(by_x[x].total()+8)
        outcomes.append((r,model==y,baseline==y,y in vocab,math.log2(alt/null),bool(by_x[x])))
    from_x=defaultdict(list)
    for r,hit,bh,seen,gain,trained in outcomes:from_x[r.x].append(gain)
    report={}
    for label,b in [('repeated',True),('single',False)]:
        block=[a for a in outcomes if (a[0].d>1)==b]
        gain=[a[4]for a in block]
        control=[sum(from_x[r.x])/len(from_x[r.x])for r,*_ in block]
        report[label]=dict(n=len(block),prior_x=sum(a[5]for a in block),prior_y=sum(a[3]for a in block),
                correct=sum(a[1]for a in block),baseline=sum(a[2]for a in block),
                gained=sum(a[1]and not a[2]for a in block),lost=sum(a[2]and not a[1]for a in block),
                bits=round(math.fsum(gain),9),expected_if_duration_exchanged_within_x=round(math.fsum(control),9),
                exact_locs=[r.loc()for r,hit,*_ in block if hit]if b else [])
    return report

