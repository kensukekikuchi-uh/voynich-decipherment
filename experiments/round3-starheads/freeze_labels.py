"""Select ordered figures and match controls before looking at the target words."""
from collections import Counter
from pathlib import Path
import os, json, hashlib, re
B=Path(__file__).resolve().parent
meta=json.loads((B/'transcription_sources.json').read_text())
PANEL='f88r f88v f89r1 f89r2 f89v2 f89v1 f99r f99v f100r f100v f101r f101v f102r1 f102r2 f102v2 f102v1'.split()
STAR=['f'+str(i)+s for i in [*range(103,109),*range(111,117)] for s in 'rv' if not (i==116 and s=='v')]
IN={'f99r':[1,19,32,45],'f99v':[1,14,25,36],'f102r1':[1,7,12],'f102r2':[1],'f102v2':[24]}
def source(s):
    n=meta[s]['source']
    for p in [Path(os.environ.get('IVTFF_DIR',str(B)))/n,B.parent/n,B.parent/'structure'/n]:
        if p.exists():
            assert hashlib.sha256(p.read_bytes()).hexdigest()==meta[s]['sha256']
            return p.read_text(encoding='latin1').splitlines()
    raise FileNotFoundError(n)
def parse(row):
    m=re.fullmatch(r'<(f[^.>]+)\.(\d+),(.)(Lc|Lf|P0)>\s*(.*)',row)
    if m:
        k,n,sep,t,v=m.groups()
        return k,int(n),sep,t,v
def words(v):
    x=re.sub(r'<[^>]+>','',v.replace('<->','.').replace('<~>','?'))
    x=re.sub(r'\[[^\]]*\]','?',x)
    x=x.translate(str.maketrans('','',"{}', ")).strip()
    return [tok if re.fullmatch(r'[a-z]+',tok) else '' for tok in x.split('.')]
def glyphs(v): return tuple(re.findall('c[ktpf]h|ch|sh|[a-z]',v))
def fb(n):return 0 if n==0 else 1 if n==1 else 2 if n<5 else 3
def lb(n):return 0 if n<=3 else 1 if n<=5 else 2 if n<=7 else 3
def layout(s):
    bg=Counter()
    labels=[]
    for row in source(s):
        z=parse(row)
        if z is None or z[0] in STAR:continue
        k,n,sep,t,v=z
        if t=='P0' and k not in PANEL:
            bg.update(w for w in words(v) if w)
        elif t in ['Lc','Lf'] and k in PANEL:
            if sep=='+':
                assert k==labels[-1][0] and t==labels[-1][2];labels[-1][-1].append('')
            else:
                labels.append([k,n,t,words(v)])
    return [(k,n,t,x[0]) for k,n,t,x in labels if len(x)==1 and x[0]],bg
def match(C,F,bg,prefix=True):
    poss=[]
    for k,n,t,w in C:
        g=glyphs(w)
        a=[]
        for j,(l,m,u,v) in enumerate(F):
            h=glyphs(v)
            if fb(bg[w])!=fb(bg[v]) or abs(len(g)-len(h))>1 or (prefix and g[0]!=h[0]): continue
            a.append((abs(len(g)-len(h)),int(k!=l),j))
        poss.append([z for _,_,z in sorted(a)])
    used={}
    def add(i,visited):
        for j in poss[i]:
            if j in visited:continue
            visited.add(j)
            if j not in used or add(used[j],visited):
                used[j]=i
                return True
        return False
    for i in range(len(C)): add(i,set())
    return sorted([[i,j] for j,i in used.items()])
def desc(r,bg):
    k,n,t,w=r;g=glyphs(w)
    return [k,n,len(g),g[0],bg[w],hashlib.sha256(w.encode()).hexdigest()[:20]]
def individual(s):
    a,bg=layout(s)
    C=[r for r in a if r[2]=='Lc'];F=[r for r in a if r[2]=='Lf']
    P=[r for r in C if r[1] in IN.get(r[0],[])]
    info={name:[desc(z,bg) for z in group] for name,group in [('inside',P),('expanded',C),('plant',F)]}
    for name,group in [('inside',P),('expanded',C)]:
        for strong in [True,False]:
            info[name+('_strict' if strong else '_relaxed')]=match(group,F,bg,strong)
    return info
if __name__=='__main__':
    f={s:individual(s) for s in meta}
    assert [(r[0],r[1]) for r in f['ZL']['inside']]==[(k,n) for k,v in IN.items() for n in v]
    assert len(f['ZL']['expanded'])==30 and len(f['ZL']['plant'])==171
    Path('frozen_lists.json').write_text(json.dumps(f,separators=(',',':'))+'\n')
    for s,j in f.items():print(s,{k:len(z) for k,z in j.items()})
