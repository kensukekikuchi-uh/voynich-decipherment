#!/usr/bin/env python3
"""Independent check of public section-4 delimiters and suffix counts only."""
import csv
import hashlib
import html
import json
import re
import sys
import unicodedata as ud
from pathlib import Path

# First visible English phrases from inspection of the raw layout; do not infer
# cutoffs from the two equal column lengths or from a desired outcome.
ENG={
    'f2r':'Created disgusting ornamentation.',
    'f2v':'Created devious.',
    'f10v':'Style produced.',
    'f16r':'Favorable. Sluggish appeared.',
    'f36r':'In Petrasila.',
    'f37r':'Remove dark forms.',
    'f42r':'Singing firm evenness.',
    'f83r':'Ends connected.',
    'f84r':'Having boredom.',
    'f115r':'Sacred unadorned started,',
}
EVA=re.compile(r'[a-z@\u0e00]+\Z')
HEAD=re.compile(r'(?m)^[\t \f]*•[\t ]+(f\d+[rv])[^\n]*\n')
def h(a):return hashlib.sha256(' '.join(a).encode('utf-8')).hexdigest()
def unmark(x):return ''.join(i for i in ud.normalize('NFD', x.casefold()) if not ud.combining(i))
def pos(a,tail):
    return [j for j,t in enumerate(a,1) if unmark(t).endswith(tail)]
def read(src):
    s=html.unescape(src.read_text(encoding='utf-8'))
    s=s[s.index('Proposed translations of several pieces'):s.index('\n5\n\nFuture tasks')]
    blocks=HEAD.split(s)
    assert blocks[1::2]==list(ENG)
    out={}
    for title,text in zip(blocks[1::2],blocks[2::2]):
        p=text.index(ENG[title])
        allraw=text[:p].splitlines()
        lines=[l.strip() for l in allraw if l.strip() and not l.strip().isdecimal()]
        switch=next(i for i,l in enumerate(lines) if not all(EVA.fullmatch(w) for w in l.split()))
        c=' '.join(lines[:switch]).split()
        la=' '.join(lines[switch:]).translate(str.maketrans('','','.,()')).split()
        out[title]=(c,la)
    return out
def rows(src,dest,lock):
    live=read(src)
    frozen=json.loads(lock.read_text())
    observed={}
    with dest.open('w',encoding='utf-8') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['locus','cipher_length','latin_length','cipher_sha256','latin_sha256','ends_ly','ends_mus','ends_mis','ends_nus','ends_nis','lock_match'])
        for k,(a,l) in live.items():
            g={'lengths':[len(a),len(l)],'sha256':[h(a),h(l)],'ly':pos(a,'ly'),**{x:pos(l,x) for x in ('mus','mis','nus','nis')}}
            hi=(frozen[k]==g)
            if not hi:
                print(k,'lengths',g['lengths'],'vs',frozen[k]['lengths'],'diff keys',[x for x in g if g[x]!=frozen[k][x]])
            assert hi,k
            observed[k]=g
            w.writerow([k,*g['lengths'],*g['sha256'],*(','.join(map(str,g[x])) for x in ('ly','mus','mis','nus','nis')),str(hi)])
    def diag(blocks):
        n=sum(len(a) for a,l in blocks.values())
        print('pool',len(blocks),n)
        sfx=[(k,i,a[i-1],b[i-1]) for k,(a,b) in blocks.items() for i in pos(a,'ly')]
        for tails in [('mus',),('mus','mis'),('mus','mis','nus','nis')]:
            v={(k,i) for k,(_,b) in blocks.items() for tail in tails for i in pos(b,tail)}
            q={(k,i) for k,i,_,_ in sfx}
            print('/'.join(tails), f'ly={len(q)} possible={len(v)} match={len(q&v)}')
        print('target tokens only:',sfx)
    diag({k:v for k,v in live.items() if len(v[0])==len(v[1])})
    a,l=live['f36r']; assert a[-2:]==['\u0e00','\u0e00']
    assert len(a[:-2])==len(l)
    print('sensitivity only: drop two terminal literal placeholders without shifting')
    diag(dict(live,f36r=(a[:-2],l)))
if __name__=='__main__':
    rows(*map(Path,sys.argv[1:]))
