#!/usr/bin/env python3
"""Read the three pinned editions and produce independent audit diagnostics.
No external code, writes, or downloads. Python 3.9+; output is sorted TSV blocks on stdout.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import argparse,re

p=argparse.ArgumentParser()
p.add_argument('repo',type=Path,help="directory containing ZL3b-n.txt and calendar/")
args=p.parse_args()
editions={
"ZL3b":("ZL3b-n.txt","bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
"IT2a":("calendar/IT2a-n.txt","7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
"RF1b-er":("calendar/RF1b-er.txt","eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2")}
targets=[
 ("S1","f1r",("qokedy","qokedy","shedy")),
 ("S2","f2r",("chedy","qokain","shedy")),
 ("S2+I","f2r",("chedy","qokaiin","shedy")),
 ("S3","f2r",("qokedy","qokeedy")),
 ("S4","f3r",("shedy","chedy"))]
trio={"f1r","f2r","f3r"}
named_control=set("f1v f2v f3v f4r f50r f75r f103r".split())
single=dict(zip("acdefhiklnoqrsty",(1,3,4,5,80,5,10,20,30,50,70,100,200,60,400,10)))

def value(word,afterfit=False):
    val=0
    while word:
        if afterfit and word.startswith("che"):
            val+=8;word=word[3:]
        elif word.startswith("sh"):
            val+=300;word=word[2:]
        elif word[0] in single:
            val+=single[word[0]];word=word[1:]
        else:return None
    return val

def acquire(body):
    # Each IVTFF recognised hard drawing split forms an analysis segment.
    chunks=['']; markers=[]
    for part in re.split('(<[^>]*>)',body):
        if part in {'<->','<~>'}:chunks.append('')
        elif part.startswith('<'):markers.append(part)
        else:chunks[-1]+=part
    return chunks, '<%>' in markers, '<$>' in markers

def tok(chunk,split):
    chunk=re.sub(r'\[[^\[\]]*\]|\{[^{}]*\}','?',chunk)
    trans=str.maketrans({'.':' ','=':' ',',':' ' if split else None})
    return tuple(chunk.translate(trans).split())

def original_rows(path,expected):
    data=path.read_bytes()
    assert sha256(data).hexdigest()==expected
    s=data.decode('utf-8-sig')
    # None of these fixed inputs wraps a locus. Fault early if a future input does.
    lines=s.splitlines()
    assert not any(r.startswith('/') or (r.startswith('<') and r.endswith('/')) for r in lines)
    r=[]
    for line in lines:
        if not line.startswith('<'):continue
        ident,has,body=line[1:].partition('>')
        id,got,cls=ident.partition(',')
        if not has or not got:continue
        f,num=id.rsplit('.',1)
        assert f.startswith('f') and bool(num)
        if len(cls)<2 or cls[1] not in {'P','L','C','R'}:continue
        chunks,start,end=acquire(body.strip())
        r.append((f,id,cls,start,end,chunks))
    return r

plain=re.compile(r'[a-z]+').fullmatch
def windows(parts,N):
    return zip(*(parts[i:] for i in range(N)))

def tablehead(row): print('\t'.join(map(str,row)))
examples={'fachys':159,'ykal':61,'ar':201,'ataiyn':472,'shol':400,'shory':580,'cthy':418,'qokedy':209,'qokeedy':214,
'qokain':251,'dal':35,'chedy':22,'shedy':319,'chy':18,'lchedy':52,'ol':100}
tablehead(("examples","published","fixed","posthoc"))
for w,n in examples.items():tablehead((w,n,value(w),value(w,True)))
h=dict(zip("אבגדהוזחטיכלמנסעפצקרשת",[i*10**a for a in (0,1,2) for i in range(1,10)]))
print("Hebrew\t"+'\t'.join(str(sum(h[c] for c in t if c.strip())) for t in ['חי','אור גנוז','רזיאל','אור הגנוז']))

def expansion(chunk):
    """Concrete transcriber branches plus free comma choice. No ? is substituted."""
    pieces=re.split(r'(\[[^\[\]]*\]|\{[^{}]*\}|,)',chunk)
    choices=[]
    for x in pieces:
        if x.startswith('[') and x.endswith(']'):
            # Native alternatives are colon separated; alternatives can include delimiters.
            choices.append(x[1:-1].split(':'))
        elif x.startswith('{') and x.endswith('}'):
            # Reading literal lowercase components of a ligature is a liberal, not strict assumption.
            choices.append([x[1:-1]])
        elif x==',':choices.append(['.',''])
        else:choices.append([x])
    for v in product(*choices):
        yield tuple(x for x in re.split(r'[.=\s]+',''.join(v)) if x)

for ed,(path,expected) in editions.items():
    rr=original_rows(args.repo/path,expected)
    print("edition",ed,len(rr),len({x[0] for x in rr}),sep='\t')
    for mode in (True,False):
        p2=defaultdict(Counter); p3=defaultdict(Counter); op=defaultdict(Counter)
        word_by_type=defaultdict(Counter); type_count=Counter(); all_adj=Counter()
        sums=defaultdict(Counter); pair_types=defaultdict(lambda:defaultdict(set))
        exact=defaultdict(Counter); seam=defaultdict(Counter)
        pages=defaultdict(list)
        for f,id,cls,start,end,chunks in rr:
            words=tuple(tok(c,mode) for c in chunks)
            pages[f].append((id,cls,start,end,words))
            texttype=cls[1]
            for part in words:
                word_by_type[(f,texttype)].update(part)
                grp=f if f in trio or f in named_control else 'other'
                scope='trio' if f in trio else 'all-other'
                if texttype=='P':
                    for n,d in ((2,p2),(3,p3)):
                        for w in windows(part,n):
                            d[grp]['raw']+=1
                            d[scope]['raw']+=1
                            if all(plain(t) for t in w):
                                d[grp]['plain']+=1
                                d[scope]['plain']+=1
                    for a,b in windows(part,2):
                        av,bv=value(a),value(b)
                        all_adj[scope]+=1
                        if av is not None and bv is not None:
                            sums[scope][av+bv]+=1
                            pair_types[scope][av+bv].add((a,b))
                            if av+bv==262 and scope=='trio':
                                tablehead((ed,int(mode),'exact-262-named',id,a,b))
                for tag,f0,v in targets:
                    for n,segment in enumerate(windows(part,len(v)),1):
                        if segment==v:exact[(f,texttype)][tag]+=1
        for f,items in pages.items():
            for l0,l1 in zip(items,items[1:]):
                _,cls0,_,en,w0=l0; _,cls1,st,_,w1=l1
                if not(cls0[1]=='P' and cls1.startswith('+P') and cls0[1:]==cls1[1:] and not en and not st and len(w0)==len(w1)==1):continue
                b0,b1=w0[0],w1[0]
                for tag,f0,pattern in targets:
                    for n,segment in enumerate(windows(b0+b1,len(pattern))):
                        if n<len(b0)<n+len(pattern) and segment==pattern:seam[f][tag]+=1
        for tag,f0,v in targets:
            d=Counter()
            for f in pages:
                if f not in trio:
                    d['p']+=exact[(f,'P')][tag];d['seam']+=seam[f][tag]
                    d['nonp']+=sum(exact[(f,c)][tag] for c in 'LCR')
            needed=lambda c: ','.join(f'{w}:{word_by_type[(f0,c)][w]}' for w in dict.fromkeys(v))
            tablehead((ed,int(mode),'sequence',tag,f0,exact[(f0,'P')][tag],seam[f0][tag],sum(exact[(f0,c)][tag] for c in 'LCR'),
                        d['p'],d['seam'],d['nonp'],needed('P'),';'.join(c+':'+needed(c) for c in 'LCR')))
        for k in ['f1r','f2r','f3r','trio','all-other','f1v','f2v','f3v','f4r','f50r','f75r','f103r']:
            tablehead((ed,int(mode),'windows',k,p2[k]['raw'],p2[k]['plain'],p3[k]['raw'],p3[k]['plain']))
        for scope in ('trio','all-other'):
            C,T=sums[scope],pair_types[scope]
            aa=sum(C.values())
            assert p2[scope]['raw']==all_adj[scope]
            tablehead((ed,int(mode),'arith',scope,all_adj[scope],aa,len(set().union(*T.values())),
                       C[262],len(T[262]),C[273],len(T[273]),
                       sum(C[n] for n in range(262,285)),len(set().union(*(T[n] for n in range(262,285))))))
    # Alternate finite target matching does not supply unreadable letters and is not visual proof.
    for tag,f0,phrase in targets:
        present=Counter(); places=[]
        for f,id,cls,_,_,chunks in rr:
            if f!=f0:continue
            for c in chunks:
                for tokens in set(expansion(c)):
                    for w in set(phrase)&set(tokens):present[(w,id)]+=1
                    if phrase in set(windows(tokens,len(phrase))):places.append((id,cls))
        tablehead((ed,'choices',tag,f0,len(places),';'.join(f'{w},{id}' for w,id in sorted(present)) or '-'))

