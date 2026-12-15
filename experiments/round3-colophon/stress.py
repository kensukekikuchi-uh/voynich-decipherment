#!/usr/bin/env python3
"""Exploratory after exact test. One substitution OR insertion/deletion while keeping
word boundaries, and a separate no-spaces exact relabeling. Match counts, not a new key."""
import sys
sys.dont_write_bytecode=True
import rubrics as R
from collections import Counter,defaultdict
import itertools,re,json
def compatible(x,y):
    return R.signature(x)==R.signature(y)
def drop(a,i,j):
    return a[:i]+(a[i][:j]+a[i][j+1:],)+a[i+1:]
def near(a,b):
    if len(a)!=len(b):return None
    if '?' in a:return None
    da=[len(x)-len(y) for x,y in zip(a,b)]
    if sum(map(abs,da))>1:return None
    if sum(map(abs,da))==1:
        i=next(i for i,d in enumerate(da) if d)
        l,s=(a,b) if da[i]>0 else (b,a)
        for j in range(len(l[i])):
            if compatible(drop(l,i,j),s):return 'indel'
    elif compatible(a,b):return 'exact'
    else:
        for i,x in enumerate(a):
            for j in range(len(x)):
                if compatible(drop(a,i,j),drop(b,i,j)):return 'one_mismatch'
    return None
def stress_control(known):
    r=known['rows']
    output={}
    for f in ['216r','218v','230r']:
        o=[]
        for j in range(1,len(r[f])):
            a,b=r[f][j-1:j+1]
            if (f=='216r' and j==1) or (f=='230r' and j in (4,5)):continue # separated by uncoded words
            x=(a['word'],b['word']);y=(a['candidate'],b['candidate'])
            zz=(a['encoded'],b['encoded'])
            assert '?' not in ''.join(zz)
            assert near(zz,y)=='exact'
            o.append(dict(pair=x,prediction=y,error_result=near(x,y),
                 u_as_n=near(tuple(i.replace('u','n') for i in x),y)))
        output[f]=o
    return output
def score(A,kind,ts):
    hist=[];last=None
    totals=defaultdict(Counter);result=defaultdict(list)
    group=defaultdict(list)
    for y in ts:group[len(y)].append(y)
    for name,(p,begin,end,words) in A.items():
        if p!=last or begin:hist=[]
        last=p;hist+=[R.eva(w,kind) for w in words]
        if name.startswith('f116v.'):label='marginal'
        elif name=='f116r.50':label='last'
        else:label='paragraph' if end else 'other'
        totals[label]['lines']+=1
        flags=set()
        for n,ys in group.items():
            if len(hist)<n or '?' in hist[-n:]:continue
            x=tuple(hist[-n:])
            for y in ys:
                gap=sum(abs(len(x[i])-len(y[i])) for i in range(n))
                if gap==0:flags.add('word_lengths_exact')
                if gap<=1:flags.add('word_lengths_relaxed')
                if gap<=1:
                    t=near(x,y)
                    if t:
                        result[label].append((name,' '.join(x),' '.join(y),t))
                        flags.add(t);flags.add('any_edit')
        # space-free identity matching ending at this line, variable start can be mid-token
        contiguous=''.join(hist).split('?')[-1]
        for y in ts:
            z=''.join(y);N=len(z)
            if len(contiguous)>=N and compatible((contiguous[-N:],),(z,)):
                flags.add('no_spaces')
                result[label].append((name,contiguous[-N:],' '.join(y),'no_spaces'))
        totals[label].update(sorted(flags))
        if end:hist=[]
    return dict(totals=totals,hits=result)
def inventory(split=False):
    counts=Counter();locs=defaultdict(list)
    for line in (R.D/R.TRANS[0]).read_text(encoding='latin1').splitlines():
        m=re.match(r'^<(f[^.>]+\.\d+),[^>]*>\s*(.+)',line)
        if not m:continue
        x=re.sub(r'<[^>]*>','',m[2].replace('<->','?'))
        x=re.sub(r'\[([^:\]]+):[^\]]+\]',r'\1',x)
        x=re.sub(r'@\d+;','?',x)
        x=x.replace('{','').replace('}','').replace("'",'').replace(',','.' if split else '')
        words=x.split('.')
        for i,w in enumerate(words):
            if w in ['oraro','cheody','chedy']:
                counts[w]+=1
                if w!='chedy':locs[w].append((m[1],i+1,len(words)))
    return dict(all=counts,examples=locs)
def repeat_explore(A,n=1):
    base=R.signature_trial(A,n)
    out=[]
    for v,*_ in base['order']:
        v=tuple(v);rows=[]
        for name,(p,begin,end,words) in A.items():
            if p=='f116v' or len(words)<n or '?' in words[-n:]:continue
            if p in base['held_pages']:rows.append((p,end,tuple(words[-n:])))
        b=R.conditional(rows,v)
        out.append((v,{k:w for k,w in b.items() if k!='by_page'}))
    return out
def true_signatures(raw):
    phrases=[(k,R.clean(v)) for k,v in raw.items() if k.startswith(R.IDS[-1]+':') and R.clean(v)[-1]=='tenet']
    keys={'o':'t','r':'e','a':'n'}
    return dict(occurrences={k.split(':')[-1]:' '.join(v[-2:]) for k,v in phrases},
       fixed={k:' '.join(''.join(keys.get(c,'?') for c in w) for w in z) for k,z in
       {'f115r.3':['daar','oraro'],'f116v.1':['oror','sheey']}.items()})
def main():
    raw=R.xml();terms=R.dictionary(raw)[1]
    known=R.keycheck(raw);pairs=stress_control(known)
    print('observed control',Counter(str(t['error_result']) for L in pairs.values() for t in L))
    print('n/u alternative',Counter(str(t['u_as_n']) for L in pairs.values() for t in L))
    t=sorted(tuple(k.split()) for k,v in terms['sources'].items() if 'control' not in v)
    out=dict(actual_cipher=pairs,tenet=true_signatures(raw),sweep={})
    for split in [False,True]:
        A=R.parse(R.TRANS[0],split)
        store=out['sweep']['split' if split else 'merge']=dict(screen={},typecheck=inventory(split),supplementary=repeat_explore(A))
        print('split',split,store['typecheck']['all'])
        for kind in range(4):
            a=score(A,kind,t)
            print(kind, {k:dict(v) for k,v in a['totals'].items() if k in ['paragraph','other']},a['hits'].get('last',[]),a['hits'].get('marginal',[]))
            store['screen'][kind]=a
        store['others']={}
        for f in R.TRANS[1:]:
            z={k:v for k,v in R.parse(f,split).items() if k=='f116r.50'}
            store['others'][f]=[score(z,k,t) for k in range(4)]
    return out
if __name__=='__main__':
    (R.H/'stress.json').write_text(json.dumps(main(),indent=2)+'\n')

