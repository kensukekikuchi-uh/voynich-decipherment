"""Independent small audit of the LFV-X published examples and certificates.

Run with the pinned article HTML and ZL3b-n.txt paths as arguments.
The photographs are checked separately by the larger archived replay.
This writes to stdout only.
Here no author code or archived search modules are imported or executed.
"""
import hashlib
import itertools
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from lxml import html

P = Path(__file__).resolve().parents[1] / "round38-lfvx"
def archive(name):
    return json.loads((P / (name + '.json')).read_bytes())
def sha(b):
    return hashlib.sha256(b).hexdigest()
S = archive('settings')
C = archive('checksum-settings')

def read_article(file):
    b = Path(file).read_bytes()
    doc = html.fromstring(b, parser=html.HTMLParser(encoding="utf-8"))
    for x in doc.xpath("//script|//style"):
        x.drop_tree()
    t = ' '.join(doc.text_content().split())
    a = "Daniel Huerta Herráiz | LFV-X Lab | Julio de 2026"
    z = "Daniel Huerta Herráiz | LFV-X Lab | 30 de julio de 2026"
    t = t[t.index(a):t.index(z)]
    assert len(t) == 88189 and sha(t.encode()) == archive('body')['normalized']
    # Capture each example by its explicit fields, bounded by individually named headings.
    examples = []
    for i in range(1,11):
        tag = f'19.{i}. MÓDULO '
        end = f'19.{i+1}. MÓDULO ' if i < 10 else '20. VERIFICACIÓN INTERNA S2:'
        st = t.index(tag) + len(tag)
        block = t[st:t.index(end, st)]
        _,rest = block.split(': ',1)
        place, rest = rest.split(' EVA: ',1)
        terms, rest = rest.split(' Valores literales token a token: ',1)
        gloss, _ = rest.split(' Traducción literal LFV-X:',1)
        assert len(terms.split()) == len(gloss.split())
        examples.append((place, terms.split(), gloss.split()))
    # Coarse primary-source checks independent of the archived examples parser.
    assert re.search(r'2\.935 apariciones .*238 formas EVA, 196 folios y 1\.825 líneas', t)
    assert 'S2 evaluó 227 folios, 5.385 líneas y 39.061 tokens.' in t
    assert 'correctamente 146 folios' in t
    assert 'd_cos(v_f, μ_i) = 1 − (v_f · μ_i)' in t
    return examples

def source_rows(file):
    b=Path(file).read_bytes()
    assert sha(b) == 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
    z={}
    for s in b.decode('latin1').splitlines():
        m=re.fullmatch(r'<(f(?:\d+[rv]\d*|Ros)\.\d+),[^>]+>[\t ]*(.*)', s)
        if m:
            assert m[1] not in z
            z[m[1]]=m[2]
    return z

def tokenize(s,mode):
    assert mode in ('break','join','keep')
    # Implement only the three named transforms at issue, not the full ranking grid.
    s = re.sub(r'<[^>]*>', '', s.replace('<->',' '))
    s = re.sub(r'\[([^:\]]*)(?::[^\]]*)?\]', lambda z:z[1], s)
    s = ''.join(' ' if a in '.,' else '' if a in "{}'" else a for a in s)
    if mode=='keep':
        k = r'@[0-9]{3};|[?a-z]|\s+|.'
        s = ''.join(a if a.startswith('@') and len(a)==5 or a=='?' or a.isascii() and (a.islower() or a.isspace()) else '' for a in re.findall(k,s))
    else:
        s = re.sub(r'[^a-z\s]', ' ' if mode=='break' else '', s)
    return s.split()

def held(examples,table):
    out=[]
    sets=[set(),set()]
    perm = [1,1]
    retaining = [1,1]
    for i,(key,native,gloss) in enumerate(examples,1):
        assert table[key] == native
        d = {j+1: S['anchors'][w] for j,w in enumerate(native) if w in S['anchors']}
        assert all(gloss[j-1]==v for j,v in d.items())
        r = Counter(d.values())
        counts=Counter(gloss)
        k=int(i>=7)
        if k==0:
            sets[0].update(native)
        else:
            sets[1].update(native)
        perm[k] *= math.factorial(len(native))
        retaining[k] *= math.factorial(len(native) - len(d)) * math.prod(math.perm(counts[w], n) for w,n in r.items())
        out.append([i,key,len(native),len(d),list(d)])
    previous=sum(w in sets[0] for p,f,y in examples[6:] for w in f)
    unknown=sum(w not in S['anchors'] for p,f,y in examples[6:] for w in f)
    assert [sum(r[2] for r in out[:6]),sum(r[2] for r in out[6:]),sum(r[3] for r in out[6:]),previous,unknown]==[18,31,12,6,19]
    assert perm[1]==3504213228257280000 and retaining[1]==4478976000
    return dict(rows=out,permutations=perm,all_credited_preserved=retaining,
                held_known_in_first_six=previous,held_earlier_prose=12-previous,held_unknown=unknown)

def context(table, include):
    f = Counter()
    seen=set()
    loci=set()
    faces=set()
    for key,row in table.items():
        keep=[include(w) for w in row]
        if not any(keep):
            continue
        loci.add(key)
        faces.add(key.rsplit('.',1)[0])
        for j,yes in enumerate(keep):
            if not yes:
                continue
            w=row[j]
            seen.add(w)
            f['token_n']+=1
            f['pos.'+ ('only' if len(row)==1 else 'first' if j==0 else 'last' if j==len(row)-1 else 'middle')]+=1
            if j: f['left.'+row[j-1]]+=1
            if j+1 < len(row): f['right.'+row[j+1]]+=1
            for n in (2,3):
                if j+n<=len(keep) and all(keep[j:j+n]):
                    f[f'self_{n}']+=1
    f.update(faces=len(faces),loci=len(loci),type_n=len(seen))
    return f

def goal():
    g = {k:C[k] for k in ('type_n','token_n','faces','loci','self_2','self_3')}
    g.update({'pos.'+k:n for k,n in zip(('first','middle','last','only'),C['pos'])})
    g.update({d+'.'+w:c for d in ('left','right') for w,c in C[d].items()})
    assert len(g)==22
    return g

def short_certificate(B):
    g=goal()
    allq={w for r in B.values() for w in r if w.startswith('qok')}
    full=allq-set(C['excluded'])
    cap=context(B,full.__contains__)
    budgets={p:cap[p]-g[p] for p in g if p=='token_n' or p.startswith(('pos.','left.','right.'))}
    assert all(x>=0 for x in budgets.values())
    relevant=[]
    for w in sorted(full-set(C['known'])):
        v=context(B, lambda a:a==w)
        if v['right.shedy'] and all(v[k]<=x for k,x in budgets.items()):
            relevant.append([w,v['right.shedy'],v['left.chedy']])
    assert relevant==[['qokeeol',1,1],['qokoiin',1,1]]
    assert budgets['right.shedy']==2 and budgets['left.chedy']==1
    return dict(candidate_types=len(full),right_shedy_and_left_chedy=[[cap['right.shedy'],cap['left.chedy']],[g['right.shedy'],g['left.chedy']]],eligible=relevant)
def lexical(table):
    cnt=Counter(w for row in table.values() for w in row)
    freq={w:[cnt[w],len({k.rsplit('.',1)[0] for k,row in table.items() if w in row})] for w in S['qfreq'] if w.startswith('qok')}
    return {w:(S['qfreq'][w],f) for w,f in freq.items() if S['qfreq'][w]!=f}

def keep_cert(table):
    g=goal()
    allq={w for row in table.values() for w in row if w.startswith('qok')}
    assert len(allq)==249
    report=[]
    for r in archive('witness'):
        banned=set(r['omitted'])
        assert banned <= allq-set(C['known'])
        x=context(table,lambda w:w in allq-banned)
        diff={p:[x[p],n] for p,n in g.items() if x[p]!=n}
        assert diff==r['diff']
        report.append(diff)
    return report

def vote_count(br,idn,known,cal):
    data=archive(br)
    refs=archive(idn)['cells']
    hits={reader:sum(v['votes'][i]==ref[known] for i,ref in enumerate(refs) if ref[known]!='?') for reader,v in data.items()}
    selected={k:v for k,v in data.items() if hits[k]>=cal}
    ballots={ref[0]:{r:s['votes'][i] for r,s in selected.items()} for i,ref in enumerate(refs) if ref[known]=='?'}
    return dict(hits=hits,targets=ballots)

def main(ex,s):
    z=source_rows(s)
    assert len(z)==5385
    B,J,K=({k:tokenize(v,x) for k,v in z.items()} for x in ('break','join','keep'))
    examples=read_article(ex)
    assert lexical(B)==lexical(K)=={} and lexical(J)=={'qokedy':([276,63],[277,63])}
    different=[(k,B[k].count('qokedy'),J[k].count('qokedy')) for k in B if B[k].count('qokedy')!=J[k].count('qokedy')]
    assert different==[('f78v.10',1,2)]
    projection={f:{kind:table[f] for kind,table in [('boundary',B),('delete',J),('retain',K)]}for f in ('f78v.10','f83v.17')}
    x=held(examples,B)
    labels=S['explicit_invariant']
    fixed=sorted({S['anchors'][w] for loc,words,_ in examples[6:] for w in words if S['anchors'].get(w) in labels})
    fixed_n=sum(S['anchors'].get(w) in labels for loc,words,_ in examples[6:] for w in words)
    assert len(fixed)==4 and fixed_n==6
    # All unaffected matches plus fixing four different coordinate names gives exactly 3!.
    equiv=math.factorial(len(labels)-len(fixed))
    assert equiv==6
    a=vote_count('votes-arcs','arc',3,12)
    b=vote_count('votes','locations',4,14)
    assert a['hits']=={'U':13,'V':12} and b['hits']=={'A':14,'B':15,'C':12}
    return dict(held=x,lexical={'boundary':lexical(B),'delete':lexical(J),'retain':lexical(K)},
                short_cert=short_certificate(B), focused_loci=projection,slots_linear_witnesses=keep_cert(K),
                relettering=dict(all=math.factorial(len(labels)),fixed=fixed,
                                 still_exchangeable=sorted(set(labels)-set(fixed)),remaining=equiv),
                arc_observers=a, a_o_observers=b)
if __name__=='__main__':
    print(json.dumps(main(sys.argv[1],sys.argv[2]),indent=2,sort_keys=True,ensure_ascii=False))
