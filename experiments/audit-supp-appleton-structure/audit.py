"""Independent text-only audit. Does not import the author's verification scripts."""
import argparse
import hashlib
import itertools
import json
import math
import re
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from lxml.html import parse

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def ordered(need, collection):
    found = 0
    for word in collection:
        if found < len(need) and word == need[found]:
            found += 1
    return found

def flat(sections):
    return tuple(itertools.chain.from_iterable(sections))

def contiguous(need, collection):
    return any(collection[p:p+len(need)] == need for p in range(len(collection)-len(need)+1))

def glyphs(text):
    return bool(re.fullmatch("[a-z]+", text))

def normalize(body, v):
    fields, running = [], []
    for part in re.split(r"(<[^>]+>)", body.rstrip()):
        if part in ("<->","<~>"):
            fields.append("".join(running)); running = []
        elif not part.startswith("<"):
            if v == "LSI":
                part = part.replace("!", "").replace("%", "")
            running.append(part)
    fields.append("".join(running))
    return fields

def read_records(path, version):
    found = []
    for line in path.read_bytes().decode("latin-1").splitlines():
        if not line.startswith("<"):
            continue
        header, _, remainder = line[1:].partition(">")
        if "." not in header:
            continue
        loc, sig = header.split(",", 1)
        face, lineno = loc.split(".")
        # Base face drops trailing foldout digits, whereas position is unchanged.
        base = re.fullmatch("(f[0-9]+[rv])[0-9]*", face)
        fol = base[1] if base else face
        kind, _, witness = sig[1:].partition(";")
        found.append(dict(loc=loc, fol=fol, line=lineno, wit=witness, kind=kind,
                          op="<%>" in remainder, cl="<$>" in remainder,
                          separate=normalize(remainder.lstrip(), version)))
    return found

def tkn(zones, policy):
    if policy == "split":
        return [tuple(x for x in re.split(r"[,.\s]+", z) if x) for z in zones]
    return [tuple(x for x in re.split(r"[.\s]+", z.replace(",","")) if x) for z in zones]

def variants(chunk):
    parts = chunk.strip(",").split(",")
    if len(parts) == 1:
        return [(parts[0],)] if parts[0] else []
    out = []
    for cuts in itertools.product((0, 1), repeat=len(parts)-1):
        this = [parts[0]]
        for cut, p in zip(cuts, parts[1:]):
            if cut:
                this.append(p)
            else:
                this[-1] += p
        out.append(tuple(w for w in this if w))
    return out

def permissive(need, zones, wild=False, mapping=None):
    # Keep all reachable prefix states, including explicit skips, not just a greedy survivor.
    states = {0}
    for zone in zones:
        for block in re.split(r"[.\t ]+", zone):
            if not block.strip(","):
                continue
            reachable = set()
            for option in variants(block):
                this = set(states)
                for word in option:
                    value = mapping.get(word) if mapping else word
                    this |= {k+1 for k in this if k < len(need) and
                             (value == need[k] or (wild and not glyphs(word)))}
                reachable |= this
            states = reachable
            if len(need) in states:
                return len(need)
    return max(states)

def position(records, target, at, para=None, match="base"):
    if para:
        records = [r for r in records if r[0][para]]
    # List all opportunities to vary the edge. The observed token itself fixes stratum.
    hits = []
    ntarget = 0
    counts = []
    for row, zones in records:
        all_words = flat(zones)
        end_word = all_words[at]
        hit = end_word in target
        hits += [row["loc"]] if hit else []
        ntarget += sum(w in target for w in all_words)
        eligible = tuple(z for z in zones if z)
        area = eligible[at] if match.startswith("compartment") else all_words
        if match.endswith("edge") or match.endswith("size"):
            area = tuple(w for w in area if w[at] == end_word[at] and
                         (not match.endswith("size") or len(w) == len(end_word)))
        counts.append((len(area), sum(w in target for w in area)))
    t = len(hits)
    mass = [1.0]
    for size, frequency in counts:
        q = frequency / size
        new = [0.0] * (len(mass)+1)
        for j, m in enumerate(mass):
            new[j] += m*(1-q)
            new[j+1] += m*q
        mass = new
    return dict(rows=len(records), words=sum(len(flat(z)) for _,z in records), occurrences=ntarget,
                observed=t, expected=float(sum(Fraction(h,n) for n,h in counts)),
                variable=sum(0<h<n for n,h in counts), p_at_least=math.fsum(mass[t:]),
                p_at_most=math.fsum(mass[:t+1]), witnesses=hits)

def mutual(pairs):
    a = Counter(w[0] for w in pairs); b = Counter(w[1] for w in pairs)
    j = Counter(pairs); n = len(pairs)
    value = math.fsum(k/n * math.log2(k*n/(a[u]*b[v])) for (u,v),k in j.items())
    return value, a, b, j

def close(a,b):
    assert math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-13),(a,b)
    return True

def main():
    parser = argparse.ArgumentParser()
    for name in ('pack','root','paper','lsi','photodir'):
        parser.add_argument(name,type=Path)
    p=parser.parse_args()
    addr={'ZL':p.root/'ZL3b-n.txt','IT':p.root/'calendar/IT2a-n.txt','RF':p.root/'calendar/RF1b-er.txt',
          'VT':p.root/'structure/VT0e-n.txt','LSI':p.lsi,'paper':p.paper,
          'yale':p.root/'calendar/yale-manifest.json','native':p.photodir/'1006078.jpg'}
    sources=json.loads((p.pack/'SOURCES.json').read_text())
    digest={label:sha(path) for label,path in addr.items()}
    assert all(digest[k] == sources[k]['sha256'] for k in addr)
    png2=p.photodir/'m19imgs/f7v.jpg'
    digest['native_f7v']=sha(png2)
    assert digest['native_f7v']=="81fed5fa8e1b174ff1176899b76d08003148445bdc6f68f3c7f59f8c6729e841"
    from PIL import Image
    size={k:Image.open(f).size for k,f in [('f2r',addr['native']),('f7v',png2)]}
    assert size=={'f2r':(2691,3770),'f7v':(2806,3797)}
    canvas=json.loads(addr['yale'].read_text())['items']
    selected=[[idx,c['label']['none'][0],c['id']] for idx,c in enumerate(canvas,1)
              if c['label']['none'][0] in {'2r','7v','11v','12r','12v','13r'}]
    assert [t[1] for t in selected]==['2r','7v','11v','13r'] and selected[-1][0] == selected[-2][0]+1
    doc=parse(str(p.paper)).xpath('//div[@class="plain notranslate"]')
    assert len(doc)==1
    html_text=doc[0].text_content()
    assert hashlib.sha256(html_text.encode()).hexdigest()=='5894487df1b470232cdfb66244fab57e8d98621f9c95ee7bc31a3ae95298e8e1'
    art=html_text.splitlines()
    section_b1='\n'.join(art[1143:1232])
    refs=[(face,n,word) for word,entry in re.findall(r"(?m)^([a-z]+) \((f[^)]+)\)$",section_b1)
          for face,n in re.findall(r"(f\d+[rv]) (\d+)",entry)]
    assert (len(refs),len({w for _,_,w in refs}),len({f for f,_,_ in refs})) == (17,9,16)
    b4_start=next(i for i,s in enumerate(art) if s.startswith('Source Line: f2r line 4'))
    example=tuple(next(s for s in art[b4_start+1:] if s.strip()).split())
    assert b4_start+1==1389 and example==('qokeedy','shol','daiin','chedy','chol')
    phases = [
        ["daiin","dain"],["chedy"],["shol","cfhol"],["olchedy"],["qokeedy"],["qokain"],["chol"]
    ]
    assert phases==[art[i-1].split(', ') for i in range(1313,1362,8)]
    dictionary={name:j for j,group in enumerate(phases,1) for name in group}
    assert '<math' not in __import__('lxml.html',fromlist=['tostring']).tostring(doc[0],encoding='unicode')
    assert art[1607].startswith("Define information loss as:") and not any(s.strip() for s in art[1608:1613])
    assert "0.25" in art[1617]
    orig={x:json.loads((p.pack/f'{x}.json').read_text()) for x in ['phases','positions','matched','information']}
    version_names=('ZL','IT','VT','RF','LSI')
    out=dict(manifest=selected,hashes=digest,dimensions=size,examples=refs,
             source_text_lines=[len(art),b4_start+1,b4_start+3],version={},later={})
    for v in version_names:
        records=read_records(addr[v],v)
        poses=defaultdict(list); physical=defaultdict(list)
        for row in records:
            poses[row['fol']].append(row)
            if row['kind']=='P0':
                physical[row['fol'],row['wit']].append(row)
        vr={}
        for policy in ('split','join'):
            pub=orig['phases'][f'{v}/{policy}']
            words={id(row):flat(tkn(row['separate'],policy)) for row in records}
            lookup={'exact_line':[],'numbered_prose_ordinal':[],'anywhere':[],
                    'exact_frequency':[],'missing_faces':[]}
            for f,n,w in refs:
                entry=(f,n,w)
                rs=poses.get(f,())
                if not rs:
                    lookup['missing_faces'].append(entry)
                if any(r['line']==n and w in words[id(r)] for r in rs):
                    lookup['exact_line'].append(entry)
                if any(len(group)>=int(n) and w in words[id(group[int(n)-1])]
                       for (f0,_),group in physical.items() if f0==f):
                    lookup['numbered_prose_ordinal'].append(entry)
                if any(w in words[id(r)] for r in rs):
                    lookup['anywhere'].append(entry)
                raw=Counter()
                for r in rs:
                    raw[r['wit']]+=words[id(r)].count(w)
                if int(n) in raw.values():
                    lookup['exact_frequency'].append(entry)
            assert len(lookup['anywhere'])==pub['allHits'] and len(lookup['exact_line'])==pub['lineHits']
            assert len(lookup['exact_frequency'])==pub['frequencyEqualsNumber']
            target_lines=[]
            for r in poses['f2r']:
                if r['line']=='4':
                    this=words[id(r)]
                    assert set(this).isdisjoint(example) and this[-1]=='d'
                    assert ''.join(example) not in ''.join(this)
                    target_lines.append([r['loc'],r['wit'],this])
            positive=[]
            for r in poses['f7v']:
                if r['line']=='2':
                    hits=[k for k,w in enumerate(words[id(r)],1) if w=='daiin']
                    assert hits==[3,6]
                    positive.append([r['loc'],r['wit'],hits])
            vr[policy]=dict(lookup=lookup,f2r_line4=target_lines,f7v_line2=positive)
            if v=='LSI':
                assert not any(ordered(example, words[id(r)])==5 for r in records)
                continue
            windows={}
            for f, rs in poses.items():
                all_words=flat(words[id(r)] for r in rs)
                pseq=tuple(dictionary.get(w,0) for w in all_words)
                zones=flat(r['separate'] for r in rs)
                q=range(1,8)
                windows[f]=dict(
                    f2r4_anywhere=all(w in all_words for w in example),
                    f2r4_order=ordered(example,all_words)==5,
                    f2r4_prefix=ordered(example,all_words),
                    f2r4_adjacent=contiguous(example,all_words),
                    f2r4_spaceless=''.join(example) in ''.join(all_words),
                    f2r4_max_wild=permissive(example,zones,True),
                    canonical_all=all(i in pseq for i in q),
                    canonical_order=ordered(q,pseq)==7,
                    canonical_comma_order=permissive(q,zones,False,dictionary)==7,
                    canonical_comma_wild=permissive(q,zones,True,dictionary)==7,
                    canonical_attainable=sum(ordered(p,pseq)==7 for p in itertools.permutations(q)) if all(i in pseq for i in q) else None)
            for name,destination,str_key in [
                ('f2r4_anywhere','worked','allFive'),('f2r4_order','worked','prefix'),
                ('f2r4_adjacent','worked','acrossRows'),('f2r4_spaceless','worked','unspacedRaw'),
                ('canonical_all','canonical','all7'),('canonical_order','canonical','ordered'),
                ('canonical_comma_order','canonical','anyCommaPrefix'),('canonical_comma_wild','canonical','wildPrefix')]:
                assert {f for f,y in windows.items() if y[name]}==set(pub['full'][destination][str_key]),(v,policy,name)
            assert {f for f,y in windows.items() if y['f2r4_max_wild']==5}==set(pub['full']['worked']['wildPrefix'])
            assert {f:y['canonical_attainable'] for f,y in windows.items() if y['canonical_all']}==pub['full']['canonical']['attainableOrders']
            assert len(windows)==pub['full']['denominator']
            vr[policy].update(face_total=len(windows),f2r=windows['f2r'],counts={key:sum(bool(y[key]) for y in windows.values())
                                       for key in ('f2r4_anywhere','f2r4_order','f2r4_adjacent','f2r4_spaceless','canonical_all','canonical_order','canonical_comma_order','canonical_comma_wild')},
                              b3_orders=pub['full']['canonical']['attainableOrders'])
            # Main denominators, exact published and after-outcome matched rules.
            later=[(r,tkn(r['separate'],policy)) for r in records if r['kind']=='P0' and
                   (n:=re.search(r'\d+',r['fol'])) and int(n[0])>16]
            complete=[(r,z) for r,z in later if len(flat(z))>=2 and all(map(glyphs,flat(z)))]
            key=f'{v}/{policy}/later'
            pp=orig['positions'][key]
            assert len(later)==pp['P0records'] and len(complete)==pp['eligible']
            out['later'][key]=dict(p0_rows=len(later),complete_rows=len(complete),complete_words=sum(len(flat(z)) for _,z in complete),tests={})
            for edge,name,role in [(0,{'daiin','dain'},'Start'),(-1,{'chol'},'End')]:
                for para,nm in [(None,'line'),('op' if edge==0 else 'cl','par')]:
                    case=nm+role
                    for mode in ['base','edge','size','compartment','compartment-edge','compartment-size']:
                        if mode!='base' and policy!='split':
                            continue
                        row=position(complete,name,edge,para,mode)
                        if mode=='base':
                            expected=pp[case]
                            if expected is None:
                                assert row['rows']==0
                                continue
                            assert row['witnesses']==expected['positionWitness']
                            assert row['rows']==expected['nRows'] and row['words']==expected['nWords'] and row['occurrences']==expected['nOccurrences']
                            close(row['expected'],expected['expected'])
                            close(row['p_at_least'],expected['p']['ge'])
                            close(row['p_at_most'],expected['p']['le'])
                        elif mode in ['edge','size']:
                            expected=orig['matched'][key].get(case+('/edge' if mode=='edge' else '/edge_and_size'))
                            if expected is None:
                                assert row['rows']==0
                                continue
                            assert row['observed']==expected['actual'] and row['variable']==expected['variable']
                            close(row['expected'],expected['expected'])
                            close(row['p_at_least'],expected['conditionalTail']['ge'])
                            close(row['p_at_most'],expected['conditionalTail']['le'])
                        row.pop('witnesses')
                        out['later'][key]['tests'][f'{case}/{mode}']=row
            if v=='ZL' and policy=='split':
                # Pair eligibility differs from complete-row eligibility.
                pairs=[(a,b) for _,sections in later for sect in sections for a,b in itertools.pairwise(sect) if glyphs(a) and glyphs(b)]
                val,a,b,c=mutual(pairs)
                n=len(pairs)
                PL=lambda counter: math.prod(k**k for k in counter.values())
                dividend=(n**n * PL(c))**4
                divisor=((PL(a)*PL(b))**4) << n
                is_excluded = {k: dividend > divisor*k**(4*n) for k in (7,9,10,36,37)}
                assert is_excluded=={7:True,9:True,10:True,36:True,37:False}
                shown=[(x,y) for x,y in pairs if x in dictionary and y in dictionary]
                rawrestricted=mutual(shown)[0]
                phasedrestricted=mutual([(dictionary[x],dictionary[y]) for x,y in shown])[0]
                allphase=mutual([(dictionary.get(x,0),dictionary.get(y,0)) for x,y in pairs])[0]
                published=orig['information']['ZL/split/later/P0']
                assert len(c)==published['raw']['nDistinctPairs'] and sum(j==1 for j in c.values())==published['raw']['singletonPairCount']
                assert n==published['raw']['n'] and len(shown)==published['restricted']['n']
                close(val,published['raw']['mi'])
                close(rawrestricted,published['restricted']['mi'])
                close(phasedrestricted,published['phaseShown']['mi'])
                close(allphase,published['phaseFull']['mi'])
                out['D2']=dict(pairs=n,distinct=len(c),singleton=sum(j==1 for j in c.values()),MI=val,K_excluded=is_excluded,
                               minimum_K_not_excluded=37,phase_plus_catchall=allphase,
                               restricted_n=len(shown), restricted_raw=rawrestricted, restricted_phase=phasedrestricted,
                               restricted_loss=rawrestricted-phasedrestricted)
        out['version'][v]=vr
    out['D2']['regenerated_shuffles_from_frozen']={k:{
        'n':orig['information'][k]['n'],'nAtLeast':sum(x>=out['D2']['MI'] for x in orig['information'][k]['logs']),
        'implied_bound_range':[orig['information'][k]['nullKminMin'],orig['information'][k]['nullKminMax']]
    } for k in ('local','global')}
    assert all(x['n']==x['nAtLeast']==199 for x in out['D2']['regenerated_shuffles_from_frozen'].values())
    print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=1))
if __name__=='__main__':
    main()
