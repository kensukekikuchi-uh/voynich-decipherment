"""Input streams for context-free word-coarsening test. No code from inputs is evaluated."""
from collections import Counter,defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET
import sys,os,hashlib,json,re,unicodedata as U,zipfile,itertools
HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('VM_ROOT',HERE.parent))
E=Path(os.environ.get('VM_EDITION',ROOT/'editions'))
LAT=Path(os.environ.get('VM_LATIN',ROOT/'cipher'))
VIENNA=Path(os.environ.get('VM_VIENNA',E/'htr.zip'))
def sha(data):return hashlib.sha256(data).hexdigest()
def code(s):return sha(s.encode('utf8'))
def put(x,name):(HERE/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def fetch(name):return json.loads((HERE/name).read_text())
def ck(p,d):
    if sha(p.read_bytes())!=d:raise ValueError(f'wrong digest: {p.name}')
    return p
assert __debug__
ck(ROOT/'round3-q-marker'/'codec.py','42d52902d287843e8391d1768f51b154cfc0ab1703aa31bdf47031e5911c794c')
ck(ROOT/'round2-abbreviation'/'prepare.py','906dfc24286f9e35470d18acc1a195492d2c227a3bd8b056bbc0c7e11053d674')
sys.path[:0]=[str(ROOT/'round3-q-marker'),str(ROOT/'round2-abbreviation')]
from codec import read,replace
from prepare import norm,pages,germ_word
GER={'F120':'3eb0482fe320e8d6649c12ad6454cf6b0bde27010918d1c020fa55e0965a7c91',
 'F001':'0120ea8bebf44b371805150c9d48369641a77a43903ac642a7f09c386af698c9',
 'F167':'75cfc001be7c2fa1eaeddf78dc9324e76efd5d03e89076e136afc3c8c03a3563',
 'F292':'0210231ec110bc66593f0817fadf746c8925075c413036ca6eca249b4c0d1b49'}
UD={'udante':'6ae19fe68c46e359d2e9c8292af7f28da2cf9d0c4ad58f8e7460a5329d003fd7',
    'ittb':'d454ed570874c2194b4248de361d48a96ee7153eb76fdc00bdb35b1fcb83e228'}
REV='9838dd19ea3ed872412d7fd9d80bc232dfdcca9b'
HTR=f'https://codeload.github.com/HTR-School-Vienna/2024--late-medieval-latin/zip/{REV}'
def gtext(name):
    doc=ET.parse(ck(E/(name+'.xml'),GER[name]));loc=pages(doc);words=[]
    for token in doc.iter('token'):
        a,b=loc[token.get('id')]
        if name=='F120' and {a[0],b[0]}&{'055','056'}:continue
        for w in token.findall('tok_anno'):
            if name=='F120'and w.get('utf').lower()in('o','c\u0301'):continue
            z=germ_word(w)
            if z:words.append(z[1])
    return words
def ltext(name):
    words=[]
    for line in ck(LAT/(name+'.txt'),UD[name]).read_text().splitlines():
        if line.startswith('# text = '):words.extend(t for w in line[9:].split()if(t:=norm(w)))
    return words
def diplomatic(w):
    # Retain Unicode combining marks and abbreviation characters, incl. tironian et.
    # No guessed expansions or dehyphenation of cross-line fragments.
    x=U.normalize('NFD',w.lower())
    z=''.join(a for a in x if U.category(a)[0]in 'LM'or a=='⁊')
    if not any(U.category(a).startswith('L')or a=='⁊'for a in z):return ''
    return U.normalize('NFC',z)
def vtext(name):
    with zipfile.ZipFile(VIENNA)as z:
        assert z.comment.decode('ascii')==REV
        names=sorted(k for k in z.namelist()if f'/{name}/final/' in k and k.endswith('.xml'))
        assert len(names)=={'ONB_4135':11,'ONB_4680':10}[name]
        allwords=[];hashes={}
        for k in names:
            data=z.read(k);hashes[Path(k).name]=sha(data)
            lines=ET.fromstring(data).findall('.//{*}TextLine/{*}TextEquiv/{*}Unicode')
            for n in lines:allwords.extend(t for w in (n.text or '').split()if(t:=diplomatic(w)))
    return allwords,hashes
def corpus():
    data={n:gtext(n)for n in GER};data.update({n:ltext(n)for n in UD});files={}
    for name in ('ONB_4135','ONB_4680'):data[name],files[name]=vtext(name)
    return data,files
def fnum(p):return int(re.match(r'f(\d+)',p)[1])
def prepare():
    texts={s:[l for l in read(s)if l.block in('M','T')]for s in ('ZL','IT','RF')}
    alt=[{(l.page,l.no):l for l in texts[t]}for t in('IT','RF')]
    def consensus(l):
        others=[b.get((l.page,l.no))for b in alt]
        if not all(s and len(s.words)==len(l.words)and s.marks==l.marks for s in others):
            return replace(l,words=tuple(''for _ in l.words))
        return replace(l,words=tuple(w if all(s.words[j]==w for s in others)else''for j,w in enumerate(l.words)))
    texts['same']=[consensus(l)for l in texts['ZL']]
    return texts
def frame(rows):
    by=defaultdict(list)
    for l in rows:by[l.sheet].append(l)
    for n,ls in by.items():
        assert sorted(set(fnum(l.page)for l in ls))==sorted(set(fnum(l.page)for l in ls))[:2]
        assert len({fnum(l.page)for l in ls})==2
    return {**by,'M':[l for l in rows if l.block=='M'],'T':[l for l in rows if l.block=='T']}
def lower(l):
    k=fnum(l.page);return k<=79 if l.block=='M'else k<=108
def manifest(data,files,texts):
    out=dict(edition_files=files,words={s:dict(n=len(v),sha=code(' '.join(v)))for s,v in data.items()},frames={})
    for tag,q in texts.items():
        t=out['frames'][tag]={}
        for s,ls in frame(q).items():
            rec=dict(segments=len(ls),quota=sum(len(l.words)for l in ls),visible=sum(int(bool(w))for l in ls for w in l.words),
                  slots_key=code('\n'.join(f'{l.page}.{l.no}:'+''.join(l.marks)+':'+' '.join(l.words)for l in ls)))
            for ab,flag in (('A',True),('B',False)):
                sub=[l for l in ls if lower(l)==flag]
                rec[ab]=dict(pages=sorted(set(l.page for l in sub)),n=sum(int(bool(w))for l in sub for w in l.words))
            t[s]=rec
    return out
def start_at(name,s,d,n,qn):
    assert n>=qn
    return int(code(f'coarsen-20261215|{name}|{s}|{d}'),16)%(n-qn+1)
if __name__=='__main__':
    d,f=corpus();t=prepare();r=manifest(d,f,t);put(r,'masks.json')
    print([(k,len(v))for k,v in d.items()])
    for tag,g in r['frames'].items():print(tag,[(s,z['quota'],z['visible'])for s,z in g.items()if s in('M','T')])
