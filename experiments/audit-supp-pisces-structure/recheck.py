"""Independent counts of the 2017 printed fish-name example, and restricted sensitivity."""
import argparse
import collections
import gzip
import hashlib
import html
import itertools
import json
import pathlib
import re
import unicodedata

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--source-dir',required=True,type=pathlib.Path)
p.add_argument('--frozen-dir',default=pathlib.Path('../round59-pisces'),type=pathlib.Path)
opts=p.parse_args()
m=opts.frozen_dir/'SHA256SUMS'
sig=lambda data:hashlib.sha256(data).hexdigest()
assert sig(m.read_bytes())=='8994cec5b8473901e44f06f33a3ef7e12834753044978df7b831e24f6a509d67'
for l in m.read_text().splitlines():
    h,fn=l.split(maxsplit=1)
    assert sig((opts.frozen_dir/fn).read_bytes())==h
meta=json.loads((opts.frozen_dir/'sources.json').read_text())
src={}
for k,rec in meta.items():
    if rec.get("sha256"):
        data=(opts.source_dir/k).read_bytes()
        assert sig(data)==rec["sha256"],k
        src[k]=data
assert len(src)==14
known=['okoldody','oeeesary','daiiine','sary','saiino','otolsar','osary','otolal']
lat=['bacchus','allēc','garōs','gōbio','anōnyma','box','anōnymam']
old_ids=[f"f99v.L2.{i}" for i in range(7)]+["f70v2.C.1"]
new_ids=[f"f99v.{i}" for i in range(14,21)]+["f70v2.33"]
locus={x:i for i,x in enumerate(old_ids)}
old=collections.defaultdict(lambda:[None]*8)
for ln in gzip.decompress(src['text16e6.evt.gz']).decode('latin1').splitlines():
    if not ln.startswith('<f'):continue
    head,sep,body=ln[1:].partition('>')
    loc,semi,layer=head.partition(';')
    if not (sep and semi and loc in locus):continue
    ix=locus[loc]
    assert old[layer][ix] is None
    text=body.strip().rstrip('=');word=''.join(c for c in text if c not in '!%')
    assert not any(c in word for c in "., \t")
    old[layer][ix]=word
assert {k for k,v in old.items() if all(v[1:7])}=={'H','V','U'}
colmaj=[collections.Counter(column).most_common(1)[0] for column in zip(*(old[k][1:7] for k in 'HVU'))]
assert colmaj==list(zip(known[1:7],[3,2,2,2,3,3]))
new={}
for k in src:
    if meta[k]['kind']!='ivtff':continue
    v=[None]*8
    for ln in src[k].decode('latin1').splitlines():
        if not ln.startswith('<f'):continue
        head,sep,body=ln[1:].partition('>')
        loc,comma,role=head.partition(',')
        if not sep or not comma or loc not in new_ids:continue
        n=new_ids.index(loc)
        assert v[n] is None and role==('@Lc' if n==0 else '@Lz' if n==7 else '@Lf')
        w=body.strip()
        if w.startswith('<!'):_,_,w=w.partition('>')
        assert w and not any(c in w for c in ".,<> \t")
        v[n]=w
    assert None not in v
    new[k]=v
assert len(new)==4

def norm(x):
    return ''.join(c for c in unicodedata.normalize('NFD',x.casefold()) if not unicodedata.combining(c))
def consonants(x):
    return norm(x).translate(str.maketrans('','','aeiohj'))
targets=list(map(consonants,lat))
assert targets==['bccus','llc','grs','gb','nnym','bx','nnymm']

base_rules=dict(zip("odelrtsy",[
    ('b','v','u','y'),('l','ll'),('t','c'),('m','n'),('r','rr'),
    ('mm','mn','nm','nn'),('x','g','c'),('s','ss')]))
ends={'s':('m','n','um','un'),'y':('s','ss','us','uss')}
vowels=('aiiin','aiin','ain','aiii','aii','ai','an','a')
def parse_eva(word, escaped, base_as_word=False, truncate=None):
    if escaped:
        if not word.startswith('ot'):return None
        word=word[1:]
    if truncate:
        if not word.endswith(truncate):return frozenset()
        selected=word[:-len(truncate)]
    else:
        selected=word
    t=selected
    fields=[]
    while t:
        v=next((u for u in vowels if t.startswith(u)),None)
        if v:t=t[len(v):];continue
        sym,t=t[0],t[1:]
        if sym not in base_rules: return None
        last=not t and (not truncate or base_as_word)
        fields.append((ends if last and sym in ends else base_rules)[sym])
    return frozenset(map(''.join,itertools.product(*fields)))

def assess(words,variant="full"):
    admitted=0
    edges=[]
    for i,w in enumerate(words,1):
        whole=parse_eva(w, i==5)
        if whole is None:edges.append([]);continue
        admitted+=1
        fits=set(whole)
        if variant!="full":
            for suffix in ('ar','ary'):
                extra=parse_eva(w,i==5,variant=='stem_reparsed',suffix)
                if extra: fits.update(extra)
        edges.append([j for j,s in enumerate(targets[:6],1) if s in fits])
    nominal=[i for i,e in enumerate(edges,1) if i in e]
    h=collections.Counter(sum(j in edges[i] for i,j in enumerate(p)) for p in itertools.permutations(range(1,7)))
    assert sum(h.values())==720
    return dict(admitted=admitted, edges=edges, fixed_pairs=nominal, histogram=sorted(h.items()), max=max(h))
mix={"author":known,**old,**new}
checks={}
for k,row in mix.items():
    if any(x is None for x in row[1:7]):continue
    independent=[i for i in range(1,7) if row[i]==known[i]]
    assert len(independent)==(6 if k=="author" else 5)
    a={v:assess(row[1:7],v) for v in ("full","suffix_strip","stem_reparsed")}
    checks[k]=dict(literal=independent,**a)
    if k!="author":assert a["full"]["max"]==2 and a["suffix_strip"]["max"]==3
assert checks['author']['full']['fixed_pairs']==[2,3,4]
assert checks['author']['suffix_strip']['fixed_pairs']==[2,3,4,6]
assert checks['author']['stem_reparsed']['fixed_pairs']==[2,3,4]
assert checks['author']['full']['max']==3 and checks['author']['suffix_strip']['max']==4
assert [k for k,dct in checks.items() if dct['full']['admitted']!=6]==['m47fixzl.txt']

def has(word,e):
    return targets[-1] in (parse_eva(word,e) or frozenset())
transfer={k:{"word":v[7],"with_escape":has(v[7],True),"no_escape":has(v[7],False)} for k,v in mix.items()}
assert {k for k,e in transfer.items() if e['with_escape']}=={'author','V','m47fixzl.txt','RF1b-e.txt'}
assert not any(e['no_escape'] for e in transfer.values())
assert consonants('garus') in parse_eva('sary',False)
assert parse_eva('os',False,True) is not None and 'bx' not in parse_eva('os',False,True)

M=json.loads(src['m59pbase.json'])
leaf=M['sequences'][0]['canvases'][667]
assert leaf['label']=='[668]' and leaf['@id'].endswith('/20855844')
assert leaf['@id'] in next(r for r in M['structures'] if 'liber XXXII.' in r['label'])['canvases']
assert any('UBH Inc 390' in str(r.get('value')) for r in M['metadata'])
assert any('1470' in str(r.get('value')) for r in M['metadata'])
texts={}
for fn,fields in {
    "m59pn32.htm":[r'\bboca\s*,\s*batia\s*,\s*bacchus\b',r'\bchalcis\s*,\s*c\s*obio\b',r'\bgaleos\s*,\s*garos\b'],
    "m59pn32b.htm":[r'\bboca\s*,\s*batia\s*,\s*bacchus\b',r'\bchalcis\s*,\s*cobio\b',r'\bgaleos\s*,\s*garos\b'],
    "m59pn31.htm":[r'\bgraeci garon vocabant\b',r'\bvitium huius est allex\b'],
    "m59isi.htm":[r'\ballec pisciculus\b'],
    "m59als.htm":[r'\ballec piscis est maximae multitudinis\b',r'\bgobio parvus est pisciculus\b']
}.items():
    s=' '.join(html.unescape(re.sub('<[^>]+>',' ',src[fn].decode('utf8','replace'))).casefold().split())
    texts[fn]=[len(re.findall(regex,s)) for regex in fields]
    assert texts[fn]==[1]*len(fields)
facsimile=['Box','Bacchus','Gobio','Garus'] # earlier reading retained, not machine OCR
printed_exact = [ (lat[:6].index(v)+1,w) for w in facsimile for v in lat[:6] if norm(w)==norm(v)]
assert printed_exact==[(6,'Box'),(1,'Bacchus'),(4,'Gobio')]
control='oo?aoaoaaaao'
votes=['oo?aoa?aa?ao','oo?aoa?aaaao']
ratings=[dict(control_n=11,agree=sum(a==b and a!='?' for a,b in zip(x,control)),
              abstain=x.count('?')-1,target=x[2]) for x in votes]
assert [(x['agree'],x['abstain'],x['target']) for x in ratings]==[(9,2,'?'),(10,1,'?')]
print(json.dumps(dict(majority=colmaj,by_table=checks,transfer=transfer,printed_exact=printed_exact,
    current_texts=texts,reader_ratings=ratings),indent=2,ensure_ascii=False))
