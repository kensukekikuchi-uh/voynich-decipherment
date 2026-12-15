from pathlib import Path
import re,os,hashlib,itertools,json
from functools import lru_cache
from collections import Counter,defaultdict
from paper import rows,digest
here=Path('.')
opts=json.loads(Path('settings.json').read_text())
d=opts['digraphs']
abbr=''.join(map(str,range(1,len(d)+1)))
modes=['left','right']+[''.join(v)for v in itertools.permutations(abbr)]
duos=list(d.items())
def source_files():
    root=Path(os.environ.get('VM_ROOT','..')); alt=Path(os.environ.get('VM_LATIN','/tmp/voy_cipher'))
    paths={nm[:2]:((root if nm!='VT0e-n.txt' else alt)/nm)for nm in ('ZL3b-n.txt','VT0e-n.txt')}
    paths.update({'IT':root/'calendar/IT2a-n.txt','RF':root/'calendar/RF1b-er.txt'})
    return {n:paths[n]for n in ('ZL','IT','RF','VT')}
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def author():
    t=rows(Path(os.environ.get('VM_CON','../lstrong/conlan.html')))
    assert digest(t)==Path('PAPER').read_text().splitlines()[0].split()[1]
    return tuple(tuple(s.split())for s in t)
def feedrows(f):
    assert sha(f) in Path('LOCK').read_text()
    out=[]
    for l in f.read_text(encoding='latin1').splitlines():
        m=re.fullmatch(r'<f58r\.(\d+),.P0>\s*(.*)',l)
        if not m:continue
        n,s=m.groups()
        assert int(n)==len(out)+1
        # Remove explicit metatext, but no orthographic modernization.
        t=s.replace('<->','.')
        t=re.sub(r'<(?:!.*?|%|\$|@[^<>]*)>','',t)
        out.append(t)
    assert len(out)==41
    return out
def tokens(f,join):
    return tuple(tuple(w for w in t.replace(',', '' if join else '.').split('.')if w)for t in feedrows(f))
def get_sources():
    return {name+('join' if join else 'split'):tokens(f,join)for name,f in source_files().items() for join in (False,True)}
def left(word):
    i=0
    while i<len(word):
        z=word[i:i+2]
        if z in d:yield z;i+=2
        else:yield z[0];i+=1
def right(word):
    i=len(word)
    while i:
        z=word[max(i-2,0):i]
        if z in d:yield z;i-=2
        else:yield z[-1];i-=1
@lru_cache(maxsize=None)
def transform(w,mode):
    if mode=='left':return ''.join(d.get(u,u)for u in left(w))
    if mode=='right':return ''.join(d.get(u,u)for u in reversed(list(right(w))))
    for k in mode:
        a,b=duos[int(k)-1]
        w=w.replace(a,b)
    return w
def dec(a,mode):
    return tuple(tuple(transform(w,mode)for w in line)for line in a)
def edit(a,b):
    row=list(range(len(b)+1))
    for i,s in enumerate(a,1):
        old=row
        row=[i]
        for j,t in enumerate(b):
            row.append(min(old[j]+(s!=t),old[j+1]+1,row[-1]+1))
    return row[-1]
def score(p,t):
    assert len(p)==len(t)
    return (sum(a==b for a,b in zip(p,t)),-sum(edit(a,b)for a,b in zip(p,t)))
def textdigest(p):return digest([' '.join(x)for x in p])
def rank(sources,target):
    # Compress equivalent predictions only, keep all represented modes as ties.
    group=defaultdict(list); rows=[]
    for name,r in sources.items():
        for mode in modes:
            group[dec(r,mode)].append((name,mode))
    for p,ids in group.items():rows.append((score(p,target),ids,p))
    best=max(x[0]for x in rows)
    summary={'all_order_edition_combinations':sum(len(ids)for s,ids,p in rows),
      'distinct_outputs':len(rows),'distinct_winner_outputs':sum(s==best for s,ids,p in rows),
      'max_equal_lines':best[0],'min_distance_at_max':-best[1],
      'best_outputs':[textdigest(p) for s,ids,p in rows if s==best],
      'bands':[{'exact':s[0],'word_edits':-s[1],'combinations':ct} for s,ct in sorted(Counter(s for s,ids,p in rows for ident in ids).items(),reverse=True)]}
    winners=sorted(ident for s,ids,p in rows if s==best for ident in ids)
    summary['winner_counts']=dict(Counter(n for n,m in winners))
    summary['baseline']={n:{m:list(score(dec(r,m),target))for m in ('left','right',abbr)}for n,r in sources.items()}
    # List full successful mode numbers rather than assuming an order.
    summary['modes']={n:[m for a,m in winners if a==n]for n in sorted(set(n for n,m in winners))}
    return summary
def sub(dct,a,b):return {k:z[a:b]for k,z in dct.items()}
if __name__=='__main__':
    ss=sub(get_sources(),0,15)
    known=dec(ss['ITsplit'],'left')
    ans={'p1':rank(ss,author()[:15]),'planted_p1_ITsplit_left':rank(ss,known)}
    print(json.dumps(ans,indent=2))

