"""Local fixed records only. No external code, no writes."""
from pathlib import Path
from collections import Counter, defaultdict
from itertools import chain
from hashlib import sha256
from lxml import html
import os, re, json
C = Path(os.environ["VM_ASC"])
R = Path(os.environ.get("VM_ROOT", Path(__file__).resolve().parent.parent))
FILES = {
    "ZL": R/"ZL3b-n.txt", "IT":R/"calendar/IT2a-n.txt", "RF":R/"calendar/RF1b-er.txt",
    "paper":C/"47kh.htm", "glossary":C/"47D0.pdf", "dictionary":C/"47D2.pdf"}
def digest(p):return sha256(p.read_bytes()).hexdigest()
def dumps(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,indent=1)+'\n'
def store(name,x):Path(name).write_text(dumps(x),encoding='utf-8')
def verify():
    sources=json.loads(Path("SOURCES.json").read_text(encoding='utf-8'))
    for key,path in FILES.items():assert digest(path)==sources[key]["sha256"],key
def paper():
    el=html.fromstring(FILES['paper'].read_text(encoding='utf-8')).xpath('//div[@class="plain notranslate"]')
    assert len(el)==1
    t=el[0].text_content()
    assert sha256(t.encode()).hexdigest()=="444f22ed74ef9b8711b1b3bf275452dd1fa9e3cccd66abbfa6029bf2218f0f60"
    return t.split('\n')
faces=['f1r','f34v','f88v']
editions=['ZL','IT','RF']
ids=((2,8,5,1,7,9,6),(10,11,6,3,7,4,12),(1,2,3,4,5,6,7))
def source():
    t=paper()
    vocab={}
    for j,n in enumerate([205,212,224]):
        assert t[n-3].startswith('Folio '+faces[j]+' ')
        assert t[n-1].startswith('Voynich: ')
        for k,w in zip(ids[j],t[n-1].removesuffix('\u200b').split()[1:],strict=True):
            assert vocab.setdefault(k,w)==w and re.fullmatch('[a-z]+',w)
    assert len(set(vocab.values()))==12
    return [vocab[k]for k in range(1,13)]
def rows(v):
    groups=defaultdict(list)
    for l in FILES[v].read_text(encoding='latin1').splitlines():
        m=re.fullmatch(r'<((f\d+[rv]\d*|fRos)\.(\d+)),(.)([^>]+)>\s*(.*)',l)
        if not m:continue
        loc,panel,n,tag,kind,raw=m.groups()
        face=re.sub(r'\d+$','',panel)
        r=re.sub('<[^>]*>','',raw.replace('<->','|').replace('<!figure>','|'))
        # Escapes like @192; or an alternative between [...] are NOT discarded.
        if face in faces:
            assert not re.search(r'[\[{][^\]}]*[.,|]',r),r
            assert not re.search(r'\s',r),r
        groups[face].append((loc,kind,r))
    return groups
def sentences(records,join=False):
    for loc,kind,text in records:
        nt=0
        for part in text.split('|'):
            row=[]
            for word in re.split(r'[.\s]+',part.replace(',','' if join else '.')):
                if word:
                    nt+=1
                    row.append((loc,nt,word))
            if row:yield row
def streams(records,join=False):
    return list(chain.from_iterable(sentences(records,join)))
def simple(w):return bool(re.fullmatch('[a-z]+',w))
