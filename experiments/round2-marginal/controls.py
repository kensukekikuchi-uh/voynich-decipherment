#!/usr/bin/env python3
"""Audit the proposed marginal readings against designated historical corpora.
Inputs are never executed, archives never extracted. Python >=3.10+ Pillow/numpy for anchor.
"""
import re,html,sys,unicodedata,json,tarfile,zipfile,itertools,random
import xml.etree.ElementTree as ET
from collections import Counter,defaultdict
from functools import lru_cache
import anchor as A
D=A.D
U={'remtei.zip':'https://zenodo.org/records/13982324/files/ReM-v2.1_tei.zip?download=1',
'ref.tar.gz':'https://zenodo.org/api/records/5793616/files/ReF-v1.0.2.tar.gz/content',
'physica.html':'https://monumenta.ch/latein/text.php?inframe=1&links=1&rumpfid=Hildegardis+Abbatissa%2C+Physica&tabelle=Hildegardis_Abbatissa'}
CUD='MS-ADD-04087 MS-ADD-09308 MS-DD-00005-00076 MS-EE-00001-00015 MS-GONVILLE-AND-CAIUS-00178-00211 MS-GONVILLE-AND-CAIUS-00451-A-00750 MS-SJC-B-00015 MS-TRINITY-COLLEGE-O-00008-00002'.split()
U.update({n+'.xml':f'https://services.cudl.lib.cam.ac.uk/v1/metadata/tei/{n}/' for n in CUD})
@lru_cache(maxsize=250000)
def norm(x):
    x=html.unescape(x).lower().replace('ß','ss').replace('ſ','s').replace('ʒ','z').replace('œ','oe').replace('æ','ae')
    return re.sub('[^a-z]','',unicodedata.normalize('NFKD',x))
def split(x):
    return [w for v in re.findall(r'[^\W\d_]+',x) if (w:=norm(v))]
def field(x,r):
    a=re.search(r,x)
    return a[1] if a else ''
evidence={'s_final_ref_dipl':defaultdict(Counter),'form_gas':[],'goat+milk_lemma':[],'milk_lemma_forms':Counter(),'ganz_lemma_forms':Counter(),'gaahes_lemma_forms':Counter()}
def rem():
    cols=[re.compile(m) for m in (r'xml:id="([^"]*)"',r'norm="([^"]*)"',r'lemma="([^"]*)"')]
    with zipfile.ZipFile(D/'remtei.zip') as z:
        for f in sorted(z.namelist()):
            if not f.endswith('.xml'):continue
            t=z.read(f).decode()
            name=f.split('/')[-1].split('.')[0]
            head=t.split('</teiHeader>',1)[0]
            cat=field(head,r'term type="text-type">([^<]*)')
            group=('blessings' if 'Segen' in cat else 'medicine' if re.search('Arzneibuch|Medizinliteratur|medizinisch-magische|Rezept|Kräuterbuch',cat) else 'cooking' if 'Kochbuch' in cat else 'other')
            meta=dict(title=field(head,r'<title>([^<]*)')[:88],cat=cat)
            words=[];prev=('','','')
            for m in re.finditer(r'<w ([^>]+)>(.*?)</w>',t,re.S):
                tok,normal,lemma=[field(m[1],pat) for pat in cols]
                v=norm(normal)
                if v: words.append(v)
                l=norm(lemma)
                if l in ['milch','ganz','gahes'] or v=='gas':
                    form=html.unescape(re.sub(r'<[^>]*>','',m[2])).strip()
                    if v=='gas':evidence['form_gas'].append(dict(id=name,tok=tok,form=form,lemma=lemma))
                    if l=='milch':
                        evidence['milk_lemma_forms'][form]+=1
                        if re.search(r'geiz|gais|geis|gaz|geiss|zieg|gez|geys|geiz|geizz|zick',prev[2]):
                            evidence['goat+milk_lemma'].append([name,prev[0],prev[1],tok,normal])
                    if l=='ganz':evidence['ganz_lemma_forms'][norm(form)]+=1
                    if l=='gahes':evidence['gaahes_lemma_forms'][norm(form)]+=1
                prev=(tok,normal,l)
            yield 'ReM-'+group,name,words,meta
def ref():
    with tarfile.open(D/'ref.tar.gz','r|gz') as z:
        for x in z:
            if not x.name.endswith('.xml') or '/ref-up/' in x.name:continue
            t=z.extractfile(x).read().decode()
            head=t.split('</header>',1)[0]
            select=lambda q:field(head,fr'\n{q}: ([^\n]*)')
            name=field(t[:200],r'<text id="([^"]*)"')
            tokens=re.findall(r'<tok_anno [^>]*?\butf="([^"]*)"',t)
            if select('medium')=='Handschrift':
                period=select('time')
                data=evidence['s_final_ref_dipl'][period]
                for w in re.findall(r'<tok_dipl [^>]*?\butf="([^"]*)"',t):
                    u=''.join(c for c in w.lower() if c.isalpha())
                    # Count final long/short s only in diplomatic tokens >=2 letters.
                    if len(u)<2:continue
                    if u.endswith('ſ'):data['long_s_final']+=1
                    if u.endswith('s'):data['round_s_final']+=1
                    if u.startswith('ſ'):data['long_s_initial']+=1
                    if u.startswith('s'):data['round_s_initial']+=1
            cat=select('text-type');title=select('text')
            risk='medicine+recipe' if re.search(r'arznei|medizin|medizinisch|rezeptbuch',cat,re.I) or name in {'F167','F211'} else 'other'
            meta=dict(title=title[:88],cat=cat,period=select('time'),date=select('date'),area=select('language-area'),medium=select('medium'))
            words=[v for x in tokens if (v:=norm(x))]
            yield 'ReF-'+risk,name,words,meta
def foreigners():
    s=(D/'physica.html').read_text(encoding='utf8')
    rows=re.findall(r'<a name="\d+" class="satznummer"[^>]*?&id=Hildegardis Abbatissa, Physica,\s*(\d+),\s*(\d+),\s*(\d+).*?</td><td>(.*?)</td></tr>',s,re.S)
    by=defaultdict(list)
    for book,ch,no,txt in rows:
        if int(ch)==0:continue
        stripped=html.unescape(re.sub('<[^>]*>',' ',txt))
        by[(book,ch)].extend(split(re.sub(r'\[.*?\]',' ',stripped)))
    for (i,j),a in by.items():
        yield 'Physica','phys'+i+'-'+j,a,{}
    for doc in CUD:
        tree=ET.parse(D/(doc+'.xml'))
        for k in ['incipit','explicit','rubric','ab']:
            for i,e in enumerate(tree.findall('.//{*}'+k)):
                # no joining different metadata fields; descriptive labels excluded
                words=split(''.join(e.itertext()))
                if words: yield ('Cambridge-Add9308-ab' if k=='ab' else 'Cambridge-catalog-excerpts'),doc+':'+k+str(i+1),words,{}
G=r'g(?:a|ei|ai|ay|ey)[sz]{1,3}(?:[ei]ne?[rnm]?)?'
MIL=r'm[yi](?:ll?|l[ei]|u|w|e|a|lc)?c?h'
NIM=r'so n[iy]mm?'
queries={'so_nim':'so nim','so_nim_family':NIM,'one_word_sonim':'son[iy]mm?','gasmich':'gas ?mich','gaf_mich':'gaf ?mich','ga_nicht':'ga ?nicht',
'ganz_mich':r'ga[nm][zst]+ ?mich','nim_gas_mich':NIM+r' gas ?mich','so_nim_ganz_mich':NIM+r' ga[nm][zst]+ ?mich','nim_mich_ganz':r'n[iy]mm? mich ga[nm][zst]+',
'goat_milk_with_l':G+r' ?m[iy]ll?[ei]?ch','goat_mich':G+r' ?m[iy]ch','so_nim_goat_milk':NIM+' '+G+' ?'+MIL,
'so_nim_to_milk_within6':NIM+r'(?: [a-z]+){0,5} (?:'+G+'|[a-z]*)?m[iy]ll?[ei]?ch',
'liver':r'[bp][oau][cxksz]{1,4} ?leber','liver_end':'leber','milch':'milch','goat_as_word':G,'musdel':r'm[uoe](?:o|e)?[sz]{1,3}[td][eh]?i?l[e]?','musmel':r'mu[sz]{1,3}mel','bread_cheese':r'bro[tde]* (?:un[dt]|vn[dt]) k[aee]se?','der_musmel':r'der mu[sz]{1,3}mel','der_musdel':r'der mu[sz]{1,3}del','musdel_literal':'musdel',
'valsch_vbren':'(?:valsch|ualsch|palden|valden|palsen) [uvp]bren','anchiton':r'(?:anchiton|michiton|michicon|michiton|anichiton)','oladabas':r'o[lt]adaba[sd]',
'anchor1':'(?:anchiton|michiton|anichiton) ?o[lt]adaba[sd]','multos':'multos','portas':'portas','maria':'maria','marix':'marix','morix':'morix','rex_pax':'rex pax nax','arex':'arex','rymex':'rymex','erex_arex':'erex arex rymex',
'ixpair':r'ma[rc]ix mo[rc]ix','ixfull':r'[fs]ix ma[rc]ix mo[rc]ix [uv]ix','ix4words':r'(?:[a-z]+ix ){3}[a-z]+ix','ex3words':r'(?:[a-z]+ex ){2}[a-z]+ex',
'latin_take':'(?:recipe|accipe|sume|tolle)','engl_take':'(?:tak|take)','latin_goat_lac':r'(?:lac (?:capre|caprae|caprinum)|caprinum lac)'}
regs={k:re.compile(r'(?<![a-z])(?:'+x+r')(?![a-z])') for k,x in queries.items()}
def run(rows):
    stats=defaultdict(Counter);docs=[];hits=defaultdict(list);all_pre=[];positives=defaultdict(Counter)
    for group,name,words,meta in rows:
        s=' '.join(words);g=stats[group]
        g['units']+=1;g['words']+=len(words)
        counts={}
        for k,p in regs.items():
            if k.startswith('so_nim') and 'so n' not in s:continue
            m=list(p.finditer(s))
            if not m:continue
            counts[k]=len(m);g[k]+=len(m)
            if k in ['so_nim_family','liver','musdel','musmel','goat_milk_with_l','goat_mich','so_nim_to_milk_within6','goat_as_word','gasmich','gaf_mich','ganz_mich','nim_gas_mich','so_nim_ganz_mich','nim_mich_ganz','ixfull','ixpair','anchiton','anchor1','marix','morix','valsch_vbren','ix4words','ex3words','erex_arex','latin_goat_lac','one_word_sonim']:
                for occ in m:
                    at=s.count(' ',0,occ.start())
                    if k=='so_nim_family':
                        if at>=4:all_pre.append([group,name,at,words[at-4:at+2]])
                        positives[group][occ[0]]+=1
                    if k not in ('so_nim_family','goat_as_word') or len(hits[k])<3:
                        hits[k].append([name,at+1,occ[0]])
        if group.startswith('ReM') or group.startswith('ReF'):
            row=dict(group=group,doc=name,words=len(words),counts=counts)
            if group not in ('ReM-other','ReF-other'):row.update(meta)
            docs.append(row)
    return dict(group_counts=stats,query=queries,docs=docs,examples=hits,forms=positives),all_pre
def tv(x,k):
    t=A.eva(x,k)
    if k>=3:
        for pat,v in [('or','R'),('ar','A'),('ol','L'),('al','B')]: t=t.replace(pat,v)
    return t
def backward(clear,enc):
    """Exact feasibility with optional nulls in the reverse (encoding) direction.
    An output of a repeated character must be a substring in EVERY paired ciphertext word.
    Enumerate these intersections only; singleton variables match arbitrary substrings.
    """
    count=Counter(''.join(clear))
    ids=[x for x in count if count[x]>1]
    @lru_cache(maxsize=2500)
    def substrs(x):
        return frozenset(x[i:j] for i in range(len(x)+1) for j in range(i,len(x)+1))
    domain={}
    for c in ids:
        domain[c]=set.intersection(*(set(substrs(t)) for w,t in zip(clear,enc) if c in w))
    key={}
    def ok(w,t):
        states={0}
        for c in w:
            if not states:return False
            if c in key:
                z=key[c]
                states={i+len(z) for i in states if t.startswith(z,i)}
            elif c not in domain:states=set(range(min(states),len(t)+1))
            else:states={i+len(z) for i in states for z in domain[c] if t.startswith(z,i)}
        return len(t) in states
    ids.sort(key=lambda c:(len(domain[c]),-count[c]))
    def recurse(i):
        if not all(ok(w,t) for w,t in zip(clear,enc)):return False
        if i==len(ids):return True
        c=ids[i]
        for z in sorted(domain[c],key=lambda t:(len(t),t)):
            key[c]=z
            if recurse(i+1):return True
        del key[c]
        return False
    return recurse(0)
def unit():
    rng=random.Random(713)
    words=[''.join(p) for j in (1,2,3) for p in itertools.product('abc',repeat=j)]
    for _ in range(512):
        x=rng.choices(words,k=3);y=rng.choices(words,k=3)
        assert backward(x,y)==(A.solutions(x,y,True) is not None)
def bridge(all_pre):
    # Before German so nim: alignment of 2 words, or 2 + next 2 + command, to the f104r hypothesis.
    res={}
    heads=[('oror','sheey'),('aror','sheey')]
    for k in range(4):
      for shape in heads:
        title='.'.join(shape)+':'+str(k)
        enc=[tv(w,k) for w in [*shape,'olkeechy','or','char','cheeol']]
        cnt=Counter();examples=[]
        for group,name,at,v in all_pre:
            cnt['total']+=1
            if A.solutions(enc[:2],v[:2]) is not None:cnt['first_pair']+=1
            if A.solutions(enc[:2],v[2:4]) is not None:cnt['immediately_before']+=1
            if A.solutions(enc[2:4],v[2:4]) is not None:cnt['post_first_two']+=1
            if A.solutions(enc[:4],v[:4]) is not None:cnt['first_four']+=1
            if A.solutions(enc,v) is not None:
                cnt['all_pairs']+=1
                examples.append([name,at+1])
            if backward(enc,v):cnt['all_with_null']+=1
            if backward(v,enc):cnt['all_reverse_with_null']+=1
        res[title]=dict(cipher=enc,counts=cnt,source_matches=examples)
    return res
if __name__=='__main__':
    unit();f=A.files(U)
    result,pre=run(itertools.chain(rem(),ref(),foreigners()))
    print('corpus counted',len(pre),flush=True)
    result['evidence']=evidence;
    result['details']={}
    for cat in sorted(set(a[0] for a in pre)):
        result['details'][cat]=bridge([a for a in pre if a[0]==cat])
    result['windows_4_before']=bridge(pre)
    assert len(result['docs'])==len(set(x['doc'] for x in result['docs']))
    result['windows_ids']=[[b,c+1] for a,b,c,d in pre];result['files']=f
    print(json.dumps(result['group_counts'],ensure_ascii=False))
    print(json.dumps(evidence,ensure_ascii=False)[:3900]); print(json.dumps(result['windows_4_before']))
    (A.HERE/'controls.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')

