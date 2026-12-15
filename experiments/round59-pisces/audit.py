"""R59, published candidate readings only. Offline, stdlib; no transcription corrections."""
from pathlib import Path
from collections import Counter
from itertools import product,permutations
import os,json,re,hashlib,html,gzip,unicodedata

src=json.loads(Path('sources.json').read_text())
base=Path(os.environ.get('VOY_MARG_DATA','inputs'))
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(Path('PLAN.md').read_bytes())=='0f6e532cef0cd873a626b9ec8bc4dd7ade3c630017700a6cc4b225100bb92f61'
def get(k):
    b=(base/k).read_bytes()
    assert sha(b)==src[k]['sha256'],k
    return b
def stolfi():
    old={}
    for r in gzip.decompress(get('text16e6.evt.gz')).decode('latin-1').splitlines():
        m=re.fullmatch(r'<(f99v\.L2\.[0-6]|f70v2\.C\.1);(.)>\s*(.*)',r)
        if m:
            loc,e,body=m.groups()
            i=7 if loc.startswith('f70') else int(loc[-1])
            words=re.split(r'[.,]+',re.sub('[!%]','',body).removesuffix('='))
            assert len(words)==1
            line=old.setdefault(e,[None]*8)
            assert line[i] is None
            line[i]=words[0]
    return old
def ivtff(k):
    ws=[None]*8
    for r in get(k).decode('latin-1').splitlines():
        m=re.fullmatch(r'<(f99v|f70v2)\.(\d+),(@L[cfz])>\s*(.*)',r)
        if m:
            fol,no,tag,body=m.groups()
            i=int(no)-14 if fol=='f99v' and int(no) in range(14,21) else (7 if fol=='f70v2' and no=='33' else None)
            if i is None: continue
            assert tag==('@Lc' if not i else '@Lz' if i==7 else '@Lf') and ws[i] is None
            ws[i]=re.sub(r'^<!\d+[ab]?>','',body)
            assert not set(ws[i])&set('.,<> \t')
    assert all(ws)
    return ws
# §4.4 vessel as a locator only, §4.8 six names + one suggested comparison.
author='okoldody oeeesary daiiine sary saiino otolsar osary otolal'.split()
latin=['bacchus','allēc','garōs','gōbio','anōnyma','box','anōnymam']
def consonants(w):
    return re.sub('[aeiohj]','',unicodedata.normalize('NFD',w.lower()).encode('ascii','ignore').decode())
def candidates(raw,escape=False,strip=False):
    # @ allowed only where the published hypothesis demands it, never a search.
    # Strip ar or ary once but maintain the original status of the preceding s.
    if escape and not raw.startswith('ot'):return None
    text=raw[int(escape):]
    if strip:
        m=re.search('ary?$',text)
        if not m:return set()
        body=text[:m.start()]
    else:body=text
    vmap={'d':['l','ll'],'l':['m','n'],'o':list('vbuy'),'t':['mm','mn','nm','nn'],
          'e':list('ct'),'r':['r','rr'],'s':list('xgc'),'y':['s','ss']}
    pieces=[]
    while body:
        # In this subset no ambiguous o+i combination or freestanding n occurs.
        if m:=re.match(r'ai{0,3}n?',body):
            body=body[m.end():]
            continue
        g,body=body[0],body[1:]
        if g not in vmap:return None
        if not strip and not body and g=='y':pieces.append(['s','ss','us','uss'])
        elif not strip and not body and g=='s':pieces.append(['m','n','um','un'])
        else:pieces.append(vmap[g])
    return {''.join(s) for s in product(*pieces)}
def report(row):
    original=row[1:7]
    out={'vessel':row[0]==author[0] if row[0] is not None else None,
         'pisces_form':row[7]==author[7],
         'pisces_if_escape':consonants(latin[-1]) in (candidates(row[7],True) or set())}
    if not all(original):return out
    out['literal']=[i for i,w in enumerate(original,1) if w==author[i]]
    out['anywhere_in_six']=[i for i,w in enumerate(author[1:7],1) if w in original]
    for strip in [False,True]:
        edges=[]
        unparsed=[]
        for i,w in enumerate(original,1):
            c=candidates(w,i==5)
            if c is None:unparsed.append(i);edges.append([]);continue
            if strip:c.update(candidates(w,i==5,True))
            edges.append([j for j,x in enumerate(latin[:6],1) if consonants(x) in c])
        # Six listed candidate names are already selected. Not a p-value.
        max_score=max(sum(j in e for j,e in zip(p,edges)) for p in permutations(range(1,7)))
        out['plus_remove_ar_or_ary' if strip else 'consonants_only']={
            'unparsed':unparsed,'diagonal':[i for i,e in enumerate(edges,1) if i in e],
            'allowed_columns_by_row':edges,'best_permutation':max_score}
    return out
def historical():
    def tx(k):
        return ' '.join(html.unescape(re.sub('<[^>]*>',' ',get('m59'+k+'.htm').decode('utf8','replace'))).lower().split())
    snippets={'pn32':['boca , batia , bacchus','chalcis , c obio','galeos , garos'],
            'pn32b':['boca, batia, bacchus','chalcis, cobio','galeos, garos'],
            'pn31':['graeci garon vocabant','vitium huius est allex'],
            'isi':['allec pisciculus'],'als':['allec piscis est maximae multitudinis','gobio parvus est pisciculus']}
    loc={k:[tx(k).count(t) for t in v] for k,v in snippets.items()}
    assert all(all(v) for v in loc.values())
    manifest=json.loads(get('m59pbase.json'))
    canvas=manifest['sequences'][0]['canvases'][667]
    assert canvas['@id'] in manifest['structures'][35]['canvases']
    assert 'liber XXXII.' in manifest['structures'][35]['label']
    assert canvas['@id'].endswith('/20855844')
    witness=['Box','Bacchus','Gobio','Garus'] # human readings OBSERVATIONS
    def demacron(x):return unicodedata.normalize('NFD',x.lower()).encode('ascii','ignore').decode()
    literal=[(i,w) for i,t in enumerate(latin[:6],1) for w in witness if demacron(t)==demacron(w)]
    return {'edition_context_counts':loc,'canvas':canvas['@id'],
            'manual_readings_in_print_order':witness,'matching_names_ignoring_macrons_case':literal,
            'sary_compatible_with_garus':consonants('Garus') in candidates('sary')}
old=stolfi()
assert {e for e,v in old.items() if any(v[1:7])}==set('HVU')
major=[None]+[Counter(old[e][i] for e in 'HVU').most_common(1)[0] for i in range(1,7)]+[None]
assert all(v[1]>=2 for v in major[1:7])
full={k:ivtff(k) for k,v in src.items() if v['kind']=='ivtff'}
samples={'author':author,**old,**full}
stats={e:report(ws) for e,ws in samples.items()}
assert [v[0] for v in major[1:7]]==author[1:7]
for e,b in stats.items():
    if e not in ('C','K','author'):assert len(b['literal'])==5
assert stats['author']['consonants_only']['diagonal']==[2,3,4]
assert stats['author']['plus_remove_ar_or_ary']['diagonal']==[2,3,4,6]
# Captured first ratings, ? never assigned to the leaning interpretation.
key='oo?aoaoaaaao' # 03 tested separately, not a known target
votes=['oo?aoa?aa?ao','oo?aoa?aaaao']
def score(v):
    assert len(v)==len(key)
    return {'03':v[2],'control_hits':sum(a==b and a!='?' for a,b in zip(key,v)),
            'control_abstentions':v.count('?')-int(v[2]=='?')}
print(json.dumps({'labels':samples,'names':latin,'majority_HVU_six_only':major[1:7],
                  'assessments':stats,'latin_skeletons':[consonants(x) for x in latin],
                  'secondary_control':{v:score(v) for v in votes},'historical':historical()},ensure_ascii=False,indent=2))
