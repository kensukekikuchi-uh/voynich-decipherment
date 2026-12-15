"""Reference controls. Only whole words are moved; no alternate cipher keys are fitted."""
from geometry import *
import sys,random,math
CORPUS=Path(os.environ['VM_EDITION'])
sys.path.insert(0,str(ROOT/'round2-abbreviation'))
assert sha(ROOT/'round2-abbreviation'/'prepare.py')=='906dfc24286f9e35470d18acc1a195492d2c227a3bd8b056bbc0c7e11053d674'
from prepare import ET,germ_word,pages
FIXED={'F120':'3eb0482fe320e8d6649c12ad6454cf6b0bde27010918d1c020fa55e0965a7c91',
 'F001':'0120ea8bebf44b371805150c9d48369641a77a43903ac642a7f09c386af698c9',
 'F167':'75cfc001be7c2fa1eaeddf78dc9324e76efd5d03e89076e136afc3c8c03a3563',
 'F292':'0210231ec110bc66593f0817fadf746c8925075c413036ca6eca249b4c0d1b49'}
# The frozen XML digest is checked below independently of the content normalizer.
def lexical(src):
    p=CORPUS/(src+'.xml');assert sha(p)==FIXED[src],(src,sha(p))
    root=ET.parse(p);tm=pages(root);t=[]
    for e in root.iter('token'):
        a,b=tm[e.get('id')]
        if src=='F120'and ({a[0],b[0]}&{'055','056'}):continue
        for w in e.findall('tok_anno'):
            if src=='F120' and w.get('utf').lower() in ('o','c\u0301'):continue
            y=germ_word(w)
            if y:t.append(y[1])
    return t
PATHS=('row','back_row','x','back_x')
def order(strip,route):
    a=strip.zig if route.endswith('x')else list(range(len(strip.words)))
    return a[::-1]if route.startswith('back_')else a
def source(pool,rows,offset):
    out=[];i=offset
    for lane in rows:
        n=len(lane.words);seq=pool[i:i+n];assert len(seq)==n
        out.append(seq);i+=n
    return out
def plant(rows,source,route):
    result=[];rng=random.Random(6609158)
    for s,words in zip(rows,source):
        path=order(s,'row'if route=='scrambled'else route)
        if route=='scrambled':rng.shuffle(path)
        assert sorted(path)==list(range(len(words)))
        seq=[None]*len(words)
        for k,w in zip(path,words):seq[k]=w
        assert [seq[k]for k in path]==words and Counter(seq)==Counter(words)
        result.append(seq)
    return result
def fixtures(rows):
    refs={src:lexical(src)for src in FIXED}
    n=sum(len(v.words)for v in rows)
    yield 'manuscript','real',[list(r.words)for r in rows]
    for src,v in refs.items():
        seq=source(v,rows,0)
        for route in ['row','x','scrambled']:yield src,route,plant(rows,seq,route)
    mixed={z:source(refs[k],rows,n)for z,k in zip('HBS',['F120','F292','F167'])}
    seq=[mixed[r.section][j]for j,r in enumerate(rows)]
    for route in ['row','x','scrambled']:yield 'mixed',route,plant(rows,seq,route)
def check(rows):
    assert sha(D/'geometry.json')=='0a349539a2cb7d2e97d0d60dd29ecbc7d2035a49b63581fe05ce8d7aa6401d22'
    baseline=json.loads((D/'geometry.json').read_text())
    assert hash_obj([r.layout()for r in rows])==baseline['geometry_hash']
    assert [sum(len(v.words)for v in rows if v.section==s)for s in 'HBS']==[1125,1254,5316]

