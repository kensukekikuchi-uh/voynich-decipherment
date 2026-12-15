"""Real-language calibration: manuscript glyphs are not input to this program."""
import xml.etree.ElementTree as ET,zipfile,unicodedata as ud
from collections import Counter
from pathlib import Path
import hashlib,re,os,json
from rank39 import PROVENANCE,BASE,digest,interval
ZSHA='6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1'
FORMS=('imtis','immitis','cimtis','cimmitis','imitis','inmitis')
def cleaned(x):
    for e in x.iter():e.tag=e.tag.split('}')[-1]
    return x
def plain(s):return re.findall(r'[^\W\d_]+',ud.normalize('NFKC',s).casefold())
def pieces(e):
    if e.tag in ('note','sic'):return
    if e.tag=='choice':
        item=e.find('corr')
        assert item is not None
        yield from pieces(item);return
    if e.tag=='lb':
        yield '\uffff' if e.get('break')=='no' else ' '
    if e.tag in ('head','p'):yield ' '
    if e.text:yield e.text
    for c in e:
        yield from pieces(c)
        if c.tail:yield c.tail
    if e.tag in ('head','p'):yield ' '
def canon():
    p=Path(os.environ.get('VOY_MARG_DATA',BASE))/'m26alc.zip'
    assert digest(p.read_bytes())==ZSHA
    with zipfile.ZipFile(p) as z:
        bb=z.read('alcorpus_0.4.0/Avic_Canon_la.xml')
    x=cleaned(ET.fromstring(bb))
    books=x.findall('.//body/div/div[@type="liber"]')
    assert len(books)==5 and b'\xef\xbf\xbf' not in bb
    return [plain(re.sub(r'\s*\uffff\s*','',''.join(pieces(e)))) for e in books]
def horace():
    h=(BASE/'a39_ho.html').read_bytes()
    assert digest(h)=='7e1059e360b8b80df56a7dd04c37929a12c11b4903a4c5c6196c17d935e45314'
    assert h.count(b'immitis uvae:')==1
    t=(BASE/'a39_ttc.xml').read_bytes()
    assert digest(t)=='ddac1805d6120b78db476ac94c4d88b066b1fcd7676cd520e6abd927360655dc'
    b=cleaned(ET.fromstring(t)).findall('.//div[@subtype="book"]')
    lines=[e for e in b[1].findall('div[@n="5"]//l') if e.get('n')=='10']
    assert len(lines)==1 and ''.join(lines[0].itertext()).startswith('inmitis uvae:')
    assert b[1].get('n')=='2'
    return [plain(' '.join(''.join(e.itertext()) for e in p.iter('l'))) for p in b]
def profile(ws):
    cc=Counter(''.join(ws))
    ss=Counter(ws)
    return dict(items=len(ws),characters=cc.total(),types=len(ss),unique_letters=len(cc),
               hits={w:ss[w] for w in FORMS},positions={w:[i for i,ww in enumerate(ws,1) if ww==w] for w in FORMS if ss[w]},
               ranks={t:interval(cc,t) for t,k in PROVENANCE.values()})
def encode(c):return {t:g for g,(t,k) in PROVENANCE.items()}.get(c,c.upper())
def power(test,reference):
    # All tokens casefolded in both data sets. Other lowercase morphs get
    # uppercase or an individually escaped symbol if the casefold is not unique.
    charset=set(test)
    enc={g:encode(g) if g in 'abcdefghijklmnopqrstuvwxyz' else '<'+hex(ord(g))+'>' for g in charset}
    assert len(set(enc.values()))==len(charset)
    cipher=Counter({enc[g]:v for g,v in test.items()})
    templates={}
    for g,(letter,k) in PROVENANCE.items():
        a=interval(cipher,g)
        b=interval(reference,letter)
        alternatives=sorted(x for x in reference if a and interval(reference,x)[0]<=a[1] and interval(reference,x)[1]>=a[0])
        result='missing' if not a or not b else 'incompatible' if letter not in alternatives else 'forced' if alternatives==[letter] and a[0]==a[1] else 'ambiguous'
        templates[g]=dict(plain=letter,cipher_rank=a,reference_rank=b,candidates=alternatives,outcome=result)
    return dict(pairs=templates,correct=sum(v['outcome']=='forced' for v in templates.values()),all_four_imtis=all(templates[c]['outcome']=='forced' for c in 'ok1e'))
def run():
    ca=canon()
    ho=horace()
    counts=lambda groups:[Counter(''.join(x)) for x in groups]
    c=counts(ca)
    h=counts(ho)
    reference=sum(c,Counter())
    title=['Canon'+str(i) for i in range(1,len(c)+1)]+['Carm'+str(i) for i in range(1,len(h)+1)]
    main={k:profile(w) for k,w in zip(title,ca+ho)}
    main.update(Canon=profile(sum(ca,[])),Carm=profile(sum(ho,[])))
    pos={n:power(q,q) for n,q in zip(title,c+h)}
    trials={n:power(q,(reference-q) if n.startswith('Canon') else reference) for n,q in zip(title,c+h)}
    p={n:{x:'literal' if row['ranks'][x]==(r,r) else 'other' for x,r in PROVENANCE.values()} for n,row in main.items()}
    return dict(LatinLibrary_II_5_10='immitis uvae',Perseus_II_5_10='inmitis uvae',actual=main,rank_only=p,spelling_recovery_by_reference=trials,own_frequency_sanity=pos)
if __name__=='__main__':print(json.dumps(run(),indent=1,ensure_ascii=False))

