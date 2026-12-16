#!/usr/bin/env python3
"""Test literal compatibility of published illustrative Voynich strings; no decoding."""
import argparse, csv, re
from collections import Counter, defaultdict
from pathlib import Path

ap=argparse.ArgumentParser()
ap.add_argument('zl',type=Path);ap.add_argument('it',type=Path);ap.add_argument('rf',type=Path);ap.add_argument('out',type=Path)
A=ap.parse_args();A.out.mkdir(parents=True,exist_ok=True)
strict=re.compile('[a-z]+')
markup=re.compile('<[^>]*>')
ambig=re.compile(r'\[[^\[\]]*\]|\{[^{}]*\}')

examples=dict(fachys=159,ykal=61,ar=201,ataiyn=472,shol=400,shory=580,cthy=418,qokedy=209,qokeedy=214,
              qokain=251,dal=35,chedy=22,shedy=319,chy=18,lchedy=52,ol=100)
key=dict(a=1,c=3,d=4,e=5,f=80,h=5,i=10,k=20,l=30,n=50,o=70,q=100,r=200,s=60,t=400,y=10,sh=300)
letters="אבגדהוזחטיכלמנסעפצקרשת"
he=dict(zip(letters,list(range(1,10))+list(range(10,100,10))+list(range(100,401,100))))
he.update({f:he[v] for f,v in zip('ךםןףץ','כמנפצ')})
controls='f1v f2v f3v f4r f50r f75r f103r'.split()
targets={
    'S1':('f1r',('qokedy','qokedy','shedy')),
    'S2':('f2r',('chedy','qokain','shedy')),
    'S2+I':('f2r',('chedy','qokaiin','shedy')),
    'S3':('f2r',('qokedy','qokeedy')),
    'S4':('f3r',('shedy','chedy')),
}

def table(name, cols, rows):
    with (A.out/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(cols);w.writerows(rows)

def val(w, chefit=False):
    chunks=re.findall(r'che|sh|.' if chefit else r'sh|.',w)
    ks=dict(key,che=8) if chefit else key
    try: return sum(ks[k] for k in chunks)
    except KeyError: return None

table('example-values.tsv',['published_EVA','published_value','stable_sh_longest_value','exact','posthoc_che8_value'],
      [[w, v, val(w), int(v==val(w)),val(w,True)] for w,v in examples.items()])
table('hebrew-values.tsv',['target','calculation','sum_or_explicit_count','type'],
      [[s,'+'.join(str(he[ch]) for ch in s if ch!=' '),sum(he[ch] for ch in s if ch!=' '),'standard hebrew letters only']
       for s in ['חי','אור גנוז','רזיאל','אור הגנוז']]+[['alphabet22','22 letters as an explicit number',22,'not an equality of Hebrew word sums'],
        ['ar + ykal','201+61',val('ar')+val('ykal'),'as presented approximation'],
        ['qokaiin','251+10',val('qokaiin'),'sensitivity: one extra i'],
        ['ataiin','replace y with i of equal value',val('ataiin'),'physical f1r.1 spelling sensitivity']])

def rows(p,weak):
    result=[]
    for raw in p.read_text(encoding='utf-8-sig').splitlines():
        m=re.match(r'^<(f[\w+]+)\.(\w+),([^>]+)>\s*(.*)$',raw)
        if not m: continue
        f,n,code,b=m.groups()
        if len(code)<2 or code[1] not in 'PLCR': continue
        start='<%>' in b; end='<$>' in b
        chunks=[]
        for c in re.split(r'<->|<~>',b):
            # Retain unknown glyphs as barriers; no joining across real physical breaks.
            u=ambig.sub('?',markup.sub('',c)).replace(',','.' if weak else '')
            chunks.append(tuple(w for w in re.split(r'[.\s=]+',u.strip()) if w))
        result.append((f,f+'.'+n,code,start,end,chunks))
    return result

def exacts(w, seq):
    l=len(seq)
    for i in range(len(w)-l+1):
        if w[i:i+l]==seq: yield i

def shortest_span(seq, stream):
    best=None
    for j,w in enumerate(stream):
        if w!=seq[0]:continue
        pos=j
        for item in seq[1:]:
            try: pos=stream.index(item,pos+1)
            except ValueError: break
        else:
            n=pos-j+1
            if best is None or n<best: best=n
    return best

counts=[]; locs=[]; arithmetic=[]; word_counts=[]; paragraph_sens=[]; printed_anchor=[]
for name,path in [('ZL3b',A.zl),('IT2a',A.it),('RF1b-er',A.rf)]:
    for weak in (True,False):
        rr=rows(path,weak);ctx=defaultdict(list)
        for r in rr: ctx[r[0]].append(r)
        pp=defaultdict(list)
        whole=defaultdict(list)
        for f, rs in ctx.items():
            for _,loc,c,st,en,parts in rs:
                for b,w in enumerate(parts,1):
                    whole[f].append((loc,c,b,w))
                    if c[1]=='P': pp[f].extend(w)
        assert 'f1r' in ctx
        printed_anchor.append((name,int(weak),'f1r.1',next(w for loc,c,b,w in whole['f1r'] if loc=='f1r.1')[:7]))
        for sid,(of,seq) in targets.items():
            exact=Counter();other_class=Counter();cross=Counter()
            for f,rs in ctx.items():
                for loc,c,b,w in whole[f]:
                    for j in exacts(w,seq):
                        (exact if c[1]=='P' else other_class)[f]+=1
                        locs.append((name,int(weak),sid,of,f,loc,c,b,j+1,'same segment'))
                for r0,r1 in zip(rs,rs[1:]):
                    _,l0,c0,s0,e0,p0=r0
                    _,l1,c1,s1,e1,p1=r1
                    if not(c0[1]=='P' and c1.startswith('+P') and (c0[1:]==c1[1:]) and not e0 and not s1 and len(p0)==len(p1)==1):
                        continue
                    w0=p0[0];w1=p1[0]
                    if not w0 or not w1: continue
                    for j in exacts(w0+w1,seq):
                        if j<len(w0)<j+len(seq):
                            cross[f]+=1
                            locs.append((name,int(weak),sid,of,f,l0+'→'+l1,'P seam',0,j+1,'cross seam'))
            for f in [of,*controls]:
                stream=tuple(pp[f]); freq=Counter(w for w in stream if strict.fullmatch(w))
                counts.append((name,int(weak),sid,'named' if f==of else 'fixed-control',f,len(stream),sum(freq.values()),
                  exact[f],cross[f],other_class[f],shortest_span(seq,stream) or 'none',
                  int(all(freq[k]>=n for k,n in Counter(seq).items())),
                  ' '.join(f'{w}:{freq[w]}' for w in dict.fromkeys(seq))))
            oth=[f for f in ctx if f not in ('f1r','f2r','f3r')]
            counts.append((name,int(weak),sid,'all other faces',len(oth),sum(len(pp[f]) for f in oth),
                sum(bool(strict.fullmatch(w)) for f in oth for w in pp[f]),
                sum(exact[f] for f in oth),sum(cross[f] for f in oth),sum(other_class[f] for f in oth),
                'n/a',sum(all(Counter(pp[f]).get(k,0)>=n for k,n in Counter(seq).items()) for f in oth),'n/a'))
        for layer, subset in [('named trio',('f1r','f2r','f3r')),('all other',[f for f in ctx if f not in ('f1r','f2r','f3r')])]:
            c1=Counter(); t1=defaultdict(set); total=0; alltyp=set()
            for f in subset:
                for loc,c,b,w in whole[f]:
                    if c[1]!='P':continue
                    for u,v in zip(w,w[1:]):
                        total+=1;av,bv=val(u),val(v)
                        if av is None or bv is None:continue
                        n=av+bv; c1[n]+=1;t1[n].add((u,v));alltyp.add((u,v))
            for tag, test in [('262',lambda n:n==262),('273',lambda n:n==273),
                               ('273±11',lambda n: abs(n-273)<=11)]:
                nn=sum(c1[n] for n in c1 if test(n));tt=set().union(*(t1[n] for n in c1 if test(n)))
                arithmetic.append((name,int(weak),layer,tag,total,sum(c1.values()),len(alltyp),nn,len(tt)))
table('sequence-results.tsv',['version','weak_split','series','folio_scope','folio_or_n','P_positions','known_P_positions',
    'exact_P_segment','additional_cross_seam','exact_non_P_segment','min_ordered_span_on_page','multiset_possible_or_number_pages','counts_of_required_words'],counts)
table('literal-hit-loci.tsv',['version','weak_split','series','named_folio','actual_folio','locus','class','figure_segment','position','scope'],locs)
table('paired-sums.tsv',['version','weak_split','scope','result_query','all_adjacent_P_groups','mapped_P_groups','eligible_distinct_pairs','matches','distinct_matching_pairs'],arithmetic)
table('opening-anchors.tsv',['version','weak_split','locus','first_seven_EVA'],[(v,s,l,' '.join(w)) for v,s,l,w in printed_anchor])
