"""Independently reconstruct the published concept-map input. Never run external scripts."""
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
from itertools import starmap
from fractions import Fraction
from math import perm,prod,log10
import lxml.html
import json,os,re,gzip
P=Path(__file__).resolve().parent
C=Path(os.environ.get('VM_ASC',P))
D=Path(os.environ.get('VOY_MARG_DATA',P))
R=Path(os.environ.get('VM_ROOT',P.parent))
SOURCES=json.loads((P/'SOURCES.json').read_text())
SHOW=('f75r','f75v','f76r','f78r')
FACES=['f%d%s'%(j,s) for j in range(75,85) for s in 'rv']
def blob(name):
    p=C if name.startswith('42j') else D if name.startswith('text16') else R
    b=(p/name).read_bytes()
    assert sha256(b).hexdigest()==SOURCES[name]['sha256'],name
    return b
def pub(h):
    """Read section, line heading and body. No use of explanatory glosses."""
    s=lxml.html.fromstring(h)
    rows={};other=[];fields=[];f=n=None
    for el in s.xpath('//h2|//h3|//li[strong]'):
        text=el.text_content().strip()
        if el.tag=='h2':
            m=re.search(r'\bf7\d[rv]\b',text)
            f=m.group() if m else None;n=None
        elif el.tag=='h3':
            m=re.fullmatch(r'Line\s*(\d+)',text)
            n=int(m[1]) if m else None
        elif text.startswith('EVA原本:'):
            fields.append((f,n,text[len('EVA原本:'):].strip()))
        elif text.startswith('概念マッピング:'):
            assert f in SHOW and n is not None and (f,n) not in rows
            items=[t.strip('*') for t in text[len('概念マッピング:'):].split()]
            for t in items:
                if not re.fullmatch(r'\[[a-z]+\]|【[^】]+】',t):other.append((f,n,t))
            rows[f,n]=items
    return rows,other,fields
def obtain():
    art=json.loads(blob('42japi.json'))['article']
    h=art['body_html']
    assert sha256(h.encode()).hexdigest()==SOURCES['42japi.json']['body_sha256']
    assert art['path']=='/unizho/articles/70b267c87d4c9b'
    a=pub(h); b=pub(blob('42j.htm').decode('utf8'))
    assert a==b
    rec=a[0];layout={f:[n for g,n in rec if f==g] for f in SHOW}
    meta=dict(id=art['id'],path=art['path'],published_at=art['published_at'],body_updated_at=art['body_updated_at'],
            rows=len(rec),n_EVA_fields=len(a[2]),nonempty_EVA=[[f,n,len(t)] for f,n,t in a[2] if t],
            unclassified=[[f,n,len(t)] for f,n,t in a[1]],layout=layout,
            html_api_identical=True)
    return rec,meta
def tokens(payload,labels=True):
    if labels: payload=re.sub(r'{label:([^{}]*)}',r'.\1.',payload)
    b=re.sub(r'{[^{}]*}','',payload)
    return [w for w in re.split('[.,= -]+',re.sub('[^a-z.,= -]','',b)) if w]
def source(lines=None):
    if lines is None: lines=gzip.decompress(blob('text16e6.evt.gz')).decode('latin-1').splitlines()
    out=[]
    for i,line in enumerate(lines,1):
        m=re.match(r'^<(f\d+[rv])\.(\w+)\.(\d+);(\w+)>\s*(.*)',line)
        if not m or m[1] not in FACES:continue
        f,seg,n,wit,b=m.groups()
        out.append((i,f,seg,int(n),wit,b))
    return out
MODES=['index','H','P','raw','no_embed']
def merged(src,mode='index'):
    out=defaultdict(list);seen=set();assert mode in MODES
    for i,f,g,n,r,b in src:
        if mode in ('P','H') and g!='P':continue
        if mode=='H' and r!='H':continue
        words=tokens(b,labels=(mode!='no_embed'))
        for j,w in enumerate(words,1):
            key=(f,n,j,w)
            if key in seen and mode!='raw':continue
            seen.add(key)
            out[f,n].append((w,g,r,j,i))
    return out
def learn(ref,rows):
    d={}
    for n in range(1,7):
        data=rows['f75r',n];literal=ref['f75r',n]
        assert len(data)==len(literal)
        for (w,*other),ans in zip(data,literal):
            assert not ans.startswith('[') or ans=='['+w+']'
            assert w not in d or d[w]==ans
            d[w]=ans
    return d
def toy():
    lines=['<f75r.P.1;H> aa.bb.aa','<f75r.P.1;C> aa.cc.dd',
           '<f75r.P.1;F> aa.bb.dd','<f75r.L.1;U> ee.ff',
           '<f75r.P.2;H> g!g-{figure}{label:nn.mm}hh.ii']
    rows=merged(source(lines))
    assert [p[0] for p in rows['f75r',1]]=='aa bb aa cc dd ee ff'.split()
    assert [p[0] for p in rows['f75r',2]]=='gg nn mm hh ii'.split()
    assert [p[0] for p in merged(source(lines),'H')['f75r',1]]==['aa','bb','aa']
    return True
def digest(t):
    return sha256(t.encode()).hexdigest()
def freeze():
    ref,meta=obtain()
    src=source(); rows=merged(src)
    key=learn(ref,rows)
    assert len(key)==81
    return dict(positive=toy(),meta=meta,source_count=len(src),pilot_n=len(key),
        hashed_key={w:digest(t) for w,t in sorted(key.items())},
        code_points={str(n):len(ref['f75r',n]) for n in range(1,7)})
if __name__=='__main__':
    print(json.dumps(freeze(),indent=1,ensure_ascii=False))
