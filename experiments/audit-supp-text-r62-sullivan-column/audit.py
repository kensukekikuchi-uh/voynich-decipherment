"""Independent R62 count/notation audit; frozen authors' software is not imported."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
import csv
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import re

ORIGINAL_SHA='686493922b4e1dd90d3c75d6af6f5234325a2f4d6c1973424a7b0a7cb3230a27'
PARSE=re.compile(r'^<(f[0-9]+[rv][0-9]*)\.([0-9]+),([^>]+)>\s*(.*)$')
GLYPH=re.compile(r'c[ftkp]h|[cs]h|air|[a-z]')
SCOPE=('f17r','f75v','f104v')
FOUR=(1,5,14,17)
CHART='A B C D E F G H I/J K L M N O ? Z Y X W U/V T S R Q P ? ? ? ? ? ? ? ? ?'.split()
ALPHABETS=('ABCDEFGHIJKLMNOPQRSTUVWXYZ','ABCDEFGHIKLMNOPQRSTVXYZ','ABCDEFGHIKLMNOPQRSTVWXYZ')
FLORENCE='ABCDEFGHILMNOPQRSTUVXZ'
FILL={'@169;':'e','@172;':'r'}

def locked_bytes(p,digest):
    b=p.read_bytes()
    assert sha256(b).hexdigest()==digest,(p,sha256(b).hexdigest())
    return b

def load_iv(path,digest):
    out={}
    for l in locked_bytes(path,digest).decode('utf-8-sig').splitlines():
        if m:=PARSE.fullmatch(l):
            f,n,tag,raw=m.groups()
            loc=f,int(n)
            assert loc not in out,loc
            out[loc]=tag[-2:],raw
    return out

def cleaned(text,barrier):
    if barrier:
        text=text.replace('<->','.')
    return re.sub(r'<[^>]*>','',text).strip()

def tokens(text,keepair=True):
    pat=GLYPH if keepair else re.compile(r'c[ftkp]h|[cs]h|[a-z]')
    return pat.findall(text) if re.fullmatch(r'[a-z]+',text) else []

def direction(labels,offset):
    if offset is None: return labels
    b=labels.index('O')+1+offset
    return labels[:b]+labels[b:][::-1]

def positions(alphabet,shift,gap,vowels):
    offset=range(1,len(alphabet)+1)
    return tuple(i+shift+(gap is not None and i>=gap) for i,x in zip(offset,alphabet)
        if x in vowels and 1<=i+shift+(gap is not None and i>=gap)<=34)

def alignment():
    assert len(CHART)==34 and CHART.count('?')==10
    ylabels=tuple(CHART[i-1] for i in FOUR)
    print('row labels on four 9-like positions',FOUR,ylabels)
    print('no omitted physical slot in two short alphabets',[(a,tuple(direction(a,0)[i-1] for i in FOUR))for a in ALPHABETS[1:]])
    p=direction(ALPHABETS[2],0)
    for gap in (15,16):
        a=list(p);a.insert(gap-1,'?')
        print('same rough vowel match if either existing tall sign unassigned',gap,tuple(a[i-1]for i in FOUR))
    targets=set(i for i,x in enumerate(CHART,1) if x in 'A E I/J O U/V'.split())
    pass_basic=comb(len(targets),3)*comb(34-len(targets),1)+comb(len(targets),4)
    pass_y=comb(len(targets)+1,4)
    masks=set()
    for a in ALPHABETS:
        for d in (None,-1,0,1):
            b=direction(a,d)
            for shift in (-1,0,1):
                for gap in [None,*range(1,len(b)+2)]:
                    masks.add(positions(b,shift,gap,set('AEIOUVY')))
    foursets=set()
    for mask in masks:
        foursets.update(combinations(mask,4))
    print('fixed basic and +Y opportunities',pass_basic,pass_y,'of',comb(34,4))
    print('expanded placement sets, surviving four-index sets',len(masks),len(foursets))
    assert (pass_basic,pass_y,len(masks),len(foursets))==(295,15,219,1608)
    print('Florentine photograph as alphabet sensitivity only',len(FLORENCE),
          'forward',tuple(FLORENCE[i-1] for i in FOUR),
          'reverse after written O',tuple(direction(FLORENCE,0)[i-1] for i in FOUR))

def lexical(raw,K,barrier):
    C=Counter()
    per=defaultdict(Counter)
    full=[]
    ex=[]
    for (f,n),(typ,s) in sorted(raw.items()):
        if typ!='P0' or f not in SCOPE:continue
        p=per[f]
        p['lines']+=1
        p['graphics_breaks']+=s.count('<->')
        split=cleaned(s,barrier).split('.')
        for i,w in enumerate(split,1):
            if not w:continue
            G=tokens(w)
            if not G:
                p['excluded_nonplain']+=1
                continue
            p['written_groups']+=1
            p['symbols']+=len(G)
            p['y']+=G.count('y')
            p['y_end']+=int(G[-1]=='y')
            if all(g in K for g in G):
                amb=any(len(K[g])>1 for g in G)
                if not amb:
                    ex.append((f,n,i,w,''.join(next(iter(K[g])) for g in G)))
                full.append((f,n,i,w,amb))
                p['all_symbols_have_values']+=1
                p['ambiguous_covered']+=int(amb)
    for n in SCOPE:C.update(per[n])
    return C,per,ex,full

def main():
    ap=ArgumentParser()
    ap.add_argument('frozen',type=Path)
    ap.add_argument('core',type=Path)
    ap.add_argument('source_cache',type=Path)
    ap.add_argument('raw_scans',type=Path)
    ap.add_argument('macer',type=Path)
    a=ap.parse_args()
    man=locked_bytes(a.frozen/'SHA256SUMS',ORIGINAL_SHA).decode().splitlines()
    assert len(man)==9
    for l in man:
        d,file=l.split(maxsplit=1);locked_bytes(a.frozen/file,d)
    with (a.frozen/'SOURCES.tsv').open() as f:
        pin={r['file']:r['sha256']for r in csv.DictReader(f,delimiter='\t')}
    for n in ('orig-blog.raw','orig-intro.raw','pelling2008.raw','published-figure.jpg','f17r.jpg','ilardi58-1.pdf','ilardi58-10.pdf'):
        locked_bytes(a.source_cache/n,pin[n])
    for n in ('f1r.jpg','f66r.jpg','f75v.jpg','f104v.jpg'):
        locked_bytes(a.raw_scans/n,pin[n])
    locked_bytes(a.macer,pin['macer.html'])
    paths={'ZL':('ZL3b-n.txt',a.core/'ZL3b-n.txt'),'IT':('IT2a-n.txt',a.core/'calendar/IT2a-n.txt'),
           'RF':('RF1b-er.txt',a.core/'calendar/RF1b-er.txt')}
    E={n:load_iv(path,pin[fn])for n,(fn,path)in paths.items()}
    with (a.frozen/'COLUMN.tsv').open() as f:
        tab=list(csv.DictReader(f,delimiter='\t'))
    assert [r['Pelling'] for r in tab]==CHART
    print('original text manifest 9/9 verified; input sources verified except unrelated atlas ZIP not used by audit')
    values=defaultdict(set)
    literal={r['ZL'] for r in tab if r['Pelling']!='?'}
    for i,row in enumerate(tab,16):
        for n,e in E.items():
            tag,w=e[('f66r',i)]
            assert tag=='L0' and row[n]==cleaned(w,False)
        if row['Pelling']!='?':
            values[row['ZL']].update(row['Pelling'].lower().split('/'))
    assert len(literal)==12 and sum(e[0]=='L0' for (f,n),e in E['ZL'].items() if f=='f66r')==49
    print('f66r central L0 16..49 (34), other L0 1..15 (15); public cells with labels',sum(x!='?' for x in CHART),
          'glyph categories among labels',len(literal))
    print('example reverse collisions',[(g,''.join(sorted(values[g])))for g in ('y','o','d','f')])
    alignment()
    for name,e in E.items():
        words=cleaned(e[('f1r',1)][1],False).split('.')
        def match(x,y):
            z=tokens(x)
            return len(z)==len(y) and all(g in values and v in values[g]for g,v in zip(z,y))
        result=[(i,words[i-1],v,match(words[i-1],v)) for i,v in [(1,'haec'),(2,'est'),(3,'a'),(8,'e')]]
        assert [r[3] for r in result]==[False,False,False,True]
        print(name,'first line direct tests',result)
    aug={k:set(v)for k,v in values.items()}
    for a0,b0 in FILL.items(): aug.setdefault(b0,set()).update(aug[a0])
    for nm,e in E.items():
        for barr in (False,True):
            for mode,K in [('literal',dict(values)),('explicit e/r different readings',aug)]:
                C,per,ex,full=lexical(e,K,barr)
                print(nm,'barrier',barr,mode,'total / covered / ambiguous',tuple(C[s]for s in ('written_groups','all_symbols_have_values','ambiguous_covered')),
                    'glyph 9 total/ordinary group-final',C['y'],C['y_end'],'symbols',C['symbols'],
                    'by face',[(f,per[f]['written_groups'],per[f]['all_symbols_have_values'],per[f]['graphics_breaks']) for f in SCOPE])
                if nm=='ZL' and mode=='literal':
                    print('ZL unambiguous by this coarse map only',ex)
                if not barr and mode=='literal':
                    assert (C['written_groups'],C['all_symbols_have_values'])=={'ZL':(658,18),'IT':(769,22),'RF':(754,24)}[nm]
                    if nm=='ZL': assert C['ambiguous_covered']==16
    print('No substitution for concealed 35-symbol grouping or codebook; no textual meaning evaluated.')
if __name__=='__main__': main()
