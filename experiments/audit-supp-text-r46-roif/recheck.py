"""R46 independent: fixed public variants/locations and concatenated glyph upper bound."""
import gzip, hashlib, json, math, re, sys
from collections import Counter, defaultdict
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

ZIP, INTERLINEAR = map(Path,sys.argv[1:3])
HASH=lambda b:hashlib.sha256(b).hexdigest()
assert HASH(ZIP.read_bytes())=='19f8fd1c04f36cc2b2ded74665238c51c3b61f31d9574254502d39823c445870'
assert HASH(INTERLINEAR.read_bytes())=='d29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da'
z = ZipFile(BytesIO(ZIP.read_bytes()))

# Independently read public Roif, "Example Decoding Table", then retained fixed.
targets = {'f1r':'qokey dair chedy','f3v':'chol chor otchy',
           'f16r':'qokeedy dair shedy','f25r':'dar dal otchy',
           'f33r':'shedy dair otchy','f51r':'chol chor chedy'}
targets = {k:tuple(v.split()) for k,v in targets.items()}
words = set(w for v in targets.values() for w in v)
compact_targets={k:''.join(v) for k,v in targets.items()}
look=set(compact_targets.values())
prefixes={x[:i] for x in look for i in range(1,len(x))}
prefixes.add('')
assert len(look)==6

def ivtff(b):
    for raw in b.decode('latin-1').splitlines():
        tag, _, st=raw.partition('>')
        if not tag.startswith('<f') or ',' not in tag: continue
        loc, code=tag[1:].split(',')
        p, n=loc.split('.')
        yield p,int(n),code, st.lstrip()

def cut(st, comma_split=False):
    st=re.sub(r'<(?!->|~>)[^>]*>','',st)
    st=st.replace('<->','.').replace('<~>','.')
    st=st.replace('{','').replace('}','')
    st=st.replace(',','.' if comma_split else '')
    return [x for x in st.split('.') if x]

def glyph_chunks(st):
    cleaned=re.sub(r'<[^>]*>','',st).translate(str.maketrans('','','.,{} \t'))
    # No arbitrary completion: '?', @decimal; and non-basic marks are barriers here.
    for chunk in re.split(r'(\[[^\[\]]+\]|@\d+;)',cleaned):
        if not chunk: continue
        if chunk.startswith('['):
            assert chunk.endswith(']') and ':' in chunk, chunk
            # Extensions are retained as barriers; do not start in numeric codes.
            yield [re.sub(r'@\d+;','#',c) for c in chunk[1:-1].split(':')]
        elif chunk.startswith('@'):
            yield ['#']
        else:
            assert '[' not in chunk and ']' not in chunk,chunk
            yield [chunk]

def match_upper(chunks):
    states={''}; found=set()
    for alternatives in chunks:
        new=set()
        for option in alternatives:
            starts=set(states)
            for ch in option:
                end={p+ch for p in starts}
                found |= (end & look)
                starts = (end & prefixes)|{''}
            new |= starts
        states=new
    return sorted(f for f,k in compact_targets.items() if k in found)

# Non-tautological matcher self-test: pair may begin/end inside a longer run, and
# a BOTH-not-first alternative is accepted. A true '+' or '?' is not filled.
assert match_upper(glyph_chunks('xqok[o:e]y.<->d[ar:ai]r.chedyz'))==['f1r']
assert not match_upper(glyph_chunks('xqok[o:e]y.<->d[ar:ai]r.che?yz'))
assert not match_upper(glyph_chunks('xqok[o:e]y.<->d[ar:ai]r.che@103;yz'))

results={}
for version in ['ZL3b-n','IT2a-n','RF1b-e']:
    raw=z.read(next(n for n in z.namelist() if n.endswith('/data/corpus/'+version+'.txt')))
    lines=list(ivtff(raw))
    actual={'sha256':HASH(raw)}
    for scope in ['P','ALL']:
        selected=[(p,n,t,st) for p,n,t,st in lines if scope=='ALL' or t[1]=='P']
        selection=defaultdict(list)
        for p,n,t,st in selected: selection[p].append((n,st))
        d={'rows':len(selected),'surfaces':len(selection)}
        any_alt=[]
        for p,ls in selection.items():
            m=match_upper(c for n,st in ls for c in glyph_chunks(st))
            if m: any_alt.append((p,m))
        d['all_published_alternatives_boundary_free_hits']=any_alt
        for split in (False,True):
            starts=defaultdict(list); wds=defaultdict(list); loc=defaultdict(list)
            for p,ls in selection.items():
                for n,rd in ls:
                    if not wds[p]: starts[p]=cut(rd,split)[:3]
                    a=cut(rd,split)
                    wds[p].extend(a); loc[p].extend((n,j+1) for j in range(len(a)))
            counts=Counter(x for v in wds.values() for x in v)
            vals=set(targets.values())
            hits=[]
            for p,tok in wds.items():
                for j in range(len(tok)-2):
                    q=tuple(tok[j:j+3])
                    if q in vals: hits.append([p,*loc[p][j],q])
            d['split' if split else 'join'] = {
             'main_openings':{p:v for p,v in starts.items() if p in targets},
             'main_hits':sum(a==b for p,v in targets.items() for a,b in zip(starts[p],v)),
             'windows':sum(max(0,len(v)-2) for v in wds.values()),
             'distinct_claim_words':{x:counts[x] for x in sorted(words)},
             'any_triples':hits,
             'same_surface_locators':{p:{w:[xy for i,xy in enumerate(loc[p]) if wds[p][i]==w]
              for w in ts if w in wds[p]} for p,ts in targets.items()},
            }
        actual[scope]=d
    results[version]=actual

# Separate archival transcription witnesses, distinct lines not independent samples.
older={}
rows=gzip.decompress(INTERLINEAR.read_bytes()).decode('latin1').splitlines()
for s in rows:
    lab,gt,st=s.partition('>')
    if not gt or not lab.startswith('<f') or ';' not in lab: continue
    locus,reading=lab[1:].split(';',1)
    if '.' not in locus:continue
    p,member=locus.split('.',1)
    if p not in targets or member not in ['P.1','P1.1']: continue
    words3=tuple(st.lstrip().translate(str.maketrans('','','!')).split('.')[:3])
    assert len(words3)==3
    older.setdefault(p,[]).append([reading,words3,sum(a==b for a,b in zip(words3,targets[p]))])
cnt=sum(len(v) for v in older.values())
same=sum(r[2] for v in older.values() for r in v)
assert cnt==22 and same==0

# Illustrative 2x2 printed in Roif; not a reconstruction of their full datasets.
chi=55*(29*10-6*10)**2/(35*20*39*16)

print(json.dumps({'versions':results,'early_opening_rows':older,
 'early_coordinates':[same,3*cnt],
 'published_illustrative_2x2':{'pearson_chi_df1_uncorrected':chi,'p':math.erfc(math.sqrt(chi/2))}},indent=2))
