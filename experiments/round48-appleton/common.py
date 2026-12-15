from pathlib import Path
import re,os,sys,math,json,hashlib
from collections import Counter,defaultdict
C=Path(os.environ["VM_ASC"]);R=Path(os.environ.get("VM_ROOT", Path(__file__).resolve().parent.parent))
D=Path(os.environ.get("VOY_MARG_DATA",R.parent/"voy_marginal"))
paths=dict(ZL=R/'ZL3b-n.txt',IT=R/'calendar/IT2a-n.txt',VT=R/'structure/VT0e-n.txt',RF=R/'calendar/RF1b-er.txt',
           LSI=Path(os.environ.get("VM_LSI",R.parent/"voy_language/burgos/LSI_ivtff_0d.txt")),
           paper=C/'48app.htm',yale=R/'calendar/yale-manifest.json',native=D/'1006078.jpg')
editions=('ZL','IT','VT','RF','LSI')
def verify():
    for k,item in json.loads(Path("SOURCES.json").read_text(encoding='utf-8')).items():
        assert hashlib.sha256(paths[k].read_bytes()).hexdigest()==item["sha256"],k
def store(name,data):Path(name).write_text(json.dumps(data,sort_keys=True,indent=1,ensure_ascii=False)+'\n',encoding='utf-8')
from lxml import html
from dataclasses import dataclass
from itertools import product,chain,permutations
from functools import lru_cache
@dataclass(frozen=True)
class Row:
    v:str; panel:str; face:str; number:str; kind:str; transcriber:str; begin:bool; end:bool; raw:str
    @property
    def loc(self):return self.panel+'.'+self.number+((';'+self.transcriber)if self.transcriber else '')
    @property
    def late(self):
        n=re.search(r'\d+',self.face)
        return bool(n and int(n[0])>16)
    def zones(self,join=False):
        for piece in self.raw.split('|'):
            sent=piece.replace(',',''if join else '.')
            # no dots/commas inside alternatives in these releases
            row=tuple(w for w in re.split(r'[.\s]+',sent) if w)
            if row:yield row
    def words(self,join=False):
        return tuple(chain.from_iterable(self.zones(join)))
    def blocks(self):
        return tuple(tuple(x for x in t.split(',')if x)for t in re.split(r'[.| \t]+',self.raw)if t.strip(','))
def article():
    div=html.fromstring(paths['paper'].read_text(encoding="utf-8")).xpath('//div[@class="plain notranslate"]')
    assert len(div)==1
    t=div[0].text_content()
    assert hashlib.sha256(t.encode()).hexdigest()=="5894487df1b470232cdfb66244fab57e8d98621f9c95ee7bc31a3ae95298e8e1"
    t=['']+[x.strip()for x in t.splitlines()]
    labels={};refs=[]
    for j,n in enumerate(range(1144,1225,10)):
        w=t[n]
        labels[w]=j+1
        assert t[n+8].startswith(w+' (')
        for f,i in re.findall(r'(f\d+[rv]) (\d+)',t[n+8]):
            refs.append((f,i,w))
    cls={}
    for j,n in enumerate(range(1313,1362,8),1):
        for s in t[n].split(', '):
            assert s not in cls
            cls[s]=j
    assert set(cls)==set(labels) and len(cls)==9 and len(refs)==17
    seq=tuple(t[1391].split())
    assert seq==('qokeedy','shol','daiin','chedy','chol')
    assert 'f2r line 4' in t[1389] and tuple(t[n]for n in range(1403,1436,8))==seq
    return labels,cls,seq,refs
@lru_cache(None)
def simple(w):return bool(re.fullmatch('[a-z]+',w))
@lru_cache(None)
def records(v):
    out=[]
    for l in paths[v].read_text(encoding='latin1').splitlines():
        if not l.startswith('<')or '.'not in l.partition('>')[0]:continue
        m=re.fullmatch(r'<(f\d+[rv]\d*|fRos)\.(\d+[a-z]?),(.)([^>;]+)(?:;([^>]*))?>\s*(.*)',l)
        assert m,l[:34]
        p,n,tag,k,tr,raw=m.groups()
        z=re.sub(r'<(?:-|~)>','|',raw)
        z=re.sub(r'<[^>]*>','',z)
        # LSI markup: ! absent, % no transcription. Keep a record of the
        # latter as missing information in the edition, never a silent vote.
        if v=='LSI':
            z=z.replace('!','').replace('%','')
        assert not re.search(r'[\[{][^}\]]*[,\.][^}\]]*[}\]]',z)
        out.append(Row(v,p,re.sub(r'\d+$','',p),n,k,tr or '','<%>'in raw,'<$>'in raw,z.strip()))
    return out
def frames(v):
    rr=defaultdict(list)
    for r in records(v):rr[(r.face,r.transcriber)].append(r)
    return rr
def counts(v):
    rr=records(v)
    def stats(join):
        words=list(chain.from_iterable(r.words(join)for r in rr))
        return dict(groups=len(words),lower=sum(map(simple,words)),labels=Counter(w for w in words if w in labels),
                  plainLetters=sum(len(w)for w in words if simple(w)),P0=sum(len(r.words(join))for r in rr if r.kind=='P0'))
    return dict(records=len(rr),distinctLoc=len({(r.panel,r.number)for r in rr}),scribe=Counter(r.transcriber for r in rr),
                split=stats(False),join=stats(True),rowsNoBody=sum(not r.words()for r in rr))
def contains(w,seq):
    n=len(seq);return any(tuple(w[x:x+n])==tuple(seq)for x in range(len(w)-n+1))
def maxsubseq(data,pattern):
    i=0
    for x in data:
        if i>=len(pattern):break
        if x==pattern[i]:i+=1
    return i
@lru_cache(None)
def options(block):
    # at most four internal commas in any block in these versions
    if len(block)<2:return (block,)
    return tuple(t for r in options(block[1:])for t in ((block[0],)+r,(block[0]+r[0],)+r[1:]))
def bestprefix(blocks,pattern,wild,phase=False):
    # In-order subsequence with ANY number of skipped intervening words.
    # Larger matched prefixes always dominate smaller ones for future suffixes.
    i=0
    for block in blocks:
        mx=i
        for variant in options(block):
            j=i
            for s in variant:
                if (wild and not simple(s))or (cls.get(s) if phase else s)==pattern[j]:
                    j+=1
                    if j==len(pattern):return j
            mx=max(mx,j)
        i=mx
    return i
def f2r(r,join):
    w=r.words(join)
    chars=''.join(w)
    return dict(row=r.loc,clusters=[list(s)for s in r.zones(join)],groups=len(w),q=chars.count('q'),
                common=sorted(set(w).intersection(seq)),same=w==seq,ordered=maxsubseq(w,seq),
                anyCommaWild=bestprefix(r.blocks(),seq,True),spaceless=(''.join(seq)in chars))
def position(v,f,i,w,join):
    rr=[r for r in records(v)if r.face==f]
    hit=[r for r in rr if r.number==i and w in r.words(join)]
    pos=[r.loc for r in rr if w in r.words(join)]
    poss=[r.loc for r in rr if r.number==i and bestprefix(r.blocks(),(w,),True)]
    any_commas=[r.loc for r in rr if r.number==i and bestprefix(r.blocks(),(w,),False)]
    bytrans=defaultdict(int)
    for r in rr:bytrans[r.transcriber]+=r.words(join).count(w)
    return dict(folio=f,n=i,word=w,attestedFace=bool(rr),attestedNumber=any(r.number==i for r in rr),
                lineHits=[r.loc for r in hit],allHits=pos,numberFrequencies=dict(bytrans),
                possibleRaw=poss,anyComma=any_commas,frequencyEqualsNumber=int(i)in bytrans.values())
def positions(v,join):
    records1=[position(v,f,i,w,join)for f,i,w in refs]
    a={k:sum(bool(r[k])for r in records1)for k in ('attestedFace','attestedNumber','lineHits','allHits','frequencyEqualsNumber','anyComma','possibleRaw')}
    a.update(rows=records1,referenceN=len(refs),distinctFaces=len(set(x[0]for x in refs)),line4=[f2r(r,join)for r in records(v)if r.face=='f2r'and r.number=='4'])
    return a
labels,cls,seq,refs=article()
