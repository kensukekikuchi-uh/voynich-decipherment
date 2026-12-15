#!/usr/bin/env python3
"""Independent forward literal-candidate audit; reads text only."""
import csv
from collections import Counter
from pathlib import Path
import sys
import re

FORMAL={
'a':('a',),'d':('s',),'q':('z',),'o':('o',),'y':('g',),
'i':('t',),'ii':('n',),'iii':('m',)}
ORIGINAL=dict(FORMAL, ch=('er',),dy=('sen',))
LOOSE={'o':('o','u','v'),'i':('t','l'),'e':('c','e','i','j'),'sh':('fr','eri'),'she':('eric',)}
PROFILES=[
('printed-core',ORIGINAL),
('printed-broad',dict(ORIGINAL,**LOOSE)),
('no-dy-sen-core',dict(FORMAL,ch=('er',))),
('no-dy-sen-broad',dict(FORMAL, ch=('er',), **LOOSE)),
('without-coarse-compounds-core',FORMAL),
('without-coarse-compounds-broad',dict(FORMAL,**{k:v for k,v in LOOSE.items() if k not in ('sh','she')})),
]
CODES=('ZL','IT','RF')
SOURCES=('ZL3b-n.txt','calendar/IT2a-n.txt','calendar/RF1b-er.txt')
HOLDS=('f80r','f81r','f82r')
KEY=('zo','zu','zv','er','eric','sen')
HEAD='version group gap profile physical_lines all symbolic pass unique multi qo_exact qo_prefix she_exact she_bounded_token_has zo zu zv er eric sen'.split()

def rows(path):
    d={k:{} for k in HOLDS+('f80v',)}
    for row in path.read_text().splitlines():
        tag,has,body=row.partition('>')
        if not (has and tag.startswith('<f') and tag.endswith('P0')):
            continue
        pos,_,_=tag[1:].partition(',')
        leaf,_,line=pos.partition('.')
        if leaf not in d or not line.isdecimal():
            continue
        line=int(line)
        if line in d[leaf]: raise ValueError((leaf,line,'duplicate'))
        d[leaf][line]=body
    return {k:sorted(z.items()) for k,z in d.items()}

def pieces(row,split_comma):
    i=0; out=[]
    while i<len(row):
        c=row[i]
        if c=='<':
            stop=row.find('>',i+1)
            if stop>=0:
                if row[i+1:stop] in ('~','-'): out.append(' ')
                i=stop+1
                continue
        if c==',':
            if split_comma: out.append(' ')
        elif c=='.': out.append(' ')
        else: out.append(c)
        i+=1
    return ''.join(out).split()

def forward(sentence,rule):
    histories=[set() for c in range(len(sentence)+1)]
    histories[0].add('')
    for i,current in enumerate(histories[:-1]):
        if not current: continue
        for sign,allowed in rule.items():
            r=len(sign)
            if sentence[i:i+r]==sign:
                next=histories[i+r]
                for a in allowed:
                    next.update(j+a for j in current)
    return histories[-1]

def recall(base,target):
    with open(target,'w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(HEAD)
        for v,n in zip(CODES,SOURCES):
            src=rows(base/n)
            for group,sites in [('held4-all',[(l,k,t) for l in HOLDS for k,t in src[l][:4]]),('f80v-first4',[('f80v',k,t) for k,t in src['f80v'][:4]]),('f80v-all',[('f80v',k,t) for k,t in src['f80v']])]:
                for split in (False,True):
                    side='split' if split else 'join'
                    all=[m for _,_,row in sites for m in pieces(row,split)]
                    lex=[m for m in all if m.isascii() and m.isalpha() and m.islower()]
                    n0=lex.count('qo')
                    n1=sum(k[:2]=='qo' and len(k)>2 for k in lex)
                    s0=lex.count('she')
                    s1=sum('she' in k and len(k)>3 for k in lex)
                    for prof,rule in PROFILES:
                        if group!='held4-all' and not prof.startswith('printed-'): continue
                        options=[forward(k,rule) for k in lex]
                        ok=sum(bool(q) for q in options)
                        sure=sum(len(q)==1 for q in options)
                        hits=[sum(k in t for t in options) for k in KEY]
                        w.writerow([v,group,side,prof,len(sites),len(all),len(lex),ok,sure,ok-sure,n0,n1,s0,s1,*hits])

def validate(a,b):
    orig=list(csv.reader(b.open(),delimiter='\t'))
    lookup={(r[0],r[1].replace('f80v-first4','f80v'),r[2],r[3].replace('printed-','')):r for r in list(csv.reader(a.open(),delimiter='\t'))[1:] if r[3].startswith('printed-')}
    for items in orig:
        if items[0]!='COUNT' or items[2] not in ('held4-all','f80v','f80v-all'): continue
        _,v,g,policy,n,all,elig,exact,prefix,en,sh,spr,sin,*_ = items
        for pf in ('core','broad'):
            r=lookup[(v,g,policy,pf)]
            assert [r[i] for i in (4,5,6,10,11,12)]==[n,all,elig,exact,prefix,sh]
            old=next(row for row in orig if row[:5]==['COVERAGE',v,g,policy,pf])
            assert r[7:10]==old[5:8]
            by=dict(x.split(':') for x in old[8:])
            for name,i in [('zo',14),('zu',15),('er',17),('eric',18),('sen',19)]:
                assert r[i]==by[name],(v,g,policy,pf,name)
    print('MATCH original reported depth for every paired subset, transcription, boundary policy and profile')

if __name__=='__main__':
    base=Path(sys.argv[1]); out=Path(sys.argv[2]); recall(base,out)
    if len(sys.argv)>3: validate(out,Path(sys.argv[3]))
