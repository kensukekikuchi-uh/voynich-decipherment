#!/usr/bin/env python3
"""Follow the frozen plaintext-*position* and fixed-geometry proxy screens only."""
from pathlib import Path
from collections import defaultdict,Counter
from hashlib import sha256
from itertools import product
import re,sys,json

ED={
  'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
  'IT':('calendar/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
  'RF':('calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2')}
index=re.compile(r'^<(f(\d+)[rv]\d*)\.(\d+),([^>]+)>\s*(.*)$')
tag=re.compile(r'<[^>]*>')
cut=re.compile('<[-~]>')
letters=re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
valid=re.compile('[a-z]+')
base={'t','f','cth','cfh'}
wide=base|{'k','p','ckh','cph'}
langs={'Strict':(base,{'l'},{'r'}),'AllGallows':(wide,{'l'},{'r'}),'EitherHook':(wide,{'l','r'},{'l','r'})}

def shape(group_spec):
    return letters.findall(group_spec)

def sequence(units,vocabulary):
    n=0
    for u in units:
        if u in vocabulary[n]:
            n+=1
            if n==len(vocabulary):return True
    return False

assert sequence(shape('falor'),langs['Strict'])
assert sequence(shape('cthedalor'),langs['Strict'])
assert not sequence(shape('farol'),langs['Strict'])
assert not sequence(shape('salor'),langs['EitherHook'])
assert not sequence(shape('ftol'),langs['EitherHook'])

def parts(body,choice):
    for s in cut.split(body):
        s=tag.sub('',s).strip()
        s=s.replace(',', '.' if choice=='split' else '')
        t=[k for k in re.split(r'[.\s]+',s) if k]
        if t:yield t

def page(raw):
    for l in raw.decode('latin1').splitlines():
        m=index.match(l)
        if not m:continue
        f,folio,loc,mark,b=m.groups()
        if 1<=int(folio)<=56:
            yield f,int(loc),mark,b

def examine(records,sep,roles):
    rec=sorted((f,n,mark,b)for f,n,mark,b in records if mark[1:] in roles)
    p_data=defaultdict(Counter)
    intervals=defaultdict(list)
    common=defaultdict(dict)
    for folio,n,_,b in rec:
        for i,s in enumerate(parts(b,sep),1):
            given=[bool(valid.fullmatch(t))for t in s]
            p_data[folio]['all_words']+=len(s)
            p_data[folio]['valid_words']+=sum(given)
            for size,rev in product((1,2,3),(False,True)):
                for w in range(len(s)-size+1):
                    if not all(given[w:w+size]):continue
                    span=s[w:w+size]
                    units=[unit for x in span for unit in shape(x)]
                    if rev:units.reverse()
                    sets=[j for j,g in langs.items() if sequence(units,g)]
                    pp=p_data[folio]
                    pp[f'N{size}']+=int(not rev)
                    for branch in sets:
                        key=f'{branch}:{size}:'+('rev'if rev else 'native')
                        pp[key]+=1
                    if sets and folio in ('f3r','f9v'):
                        intervals[folio].append([n,i,w+1,span,rev,sets])
                    if size==2 and not rev and folio in ('f3r','f9v'):
                        common[folio].setdefault(tuple(span),[]).append([n,i,w+1])
    inter=sorted(set(common['f3r'])&set(common['f9v']))
    count=Counter()
    for folio,dd in p_data.items():count.update(dd)
    return dict(folios=len(p_data),all=count,target={f:p_data[f]for f in ('f3r','f9v')},
                exploratory_pages={f:p_data[f]for f in ('f2r','f5r','f6r','f6v','f15r','f21v') if f in p_data},
                every_page_candidate_counts={j:sum(bool(d[j])for d in p_data.values())for j in count if ':' in j},
                distinct_two_paired_forms={f:len(d)for f,d in common.items()},
                exact_two_group_shared=[(a,common['f3r'][a],common['f9v'][a])for a in inter],
                exact_pair_with_first_primary=[a for a in inter if sequence(shape(a[0]),langs['Strict'])],
                target_matches=intervals)

def run(data):
    out={}
    for k,(p,h) in ED.items():
        raw=(data/p).read_bytes();assert sha256(raw).hexdigest()==h
        r=list(page(raw)); fol=[x for x in r if x[0]=='f1r']
        out[k]={'source_sha256':h,
                'f1r_lines':[[n,kind,int('<%>'in txt),int('<$>'in txt)]for _,n,kind,txt in fol],
                'modes':{}}
        for sep,scope in product(('split','join'),('P0','P0+Pc','P0+Pc+Pt')):
            out[k]['modes'][sep+'-'+scope]=examine(r,sep,scope.split('+'))
    return out
if __name__=='__main__':
    out=run(Path(sys.argv[1]))
    print(json.dumps(out,indent=2,sort_keys=True))
