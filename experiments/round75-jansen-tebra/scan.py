#!/usr/bin/env python3
"""Strictly literal inspection of author-specimen candidates, not a decoding engine."""
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

TAG=re.compile(r"<[^>]*>")
META=re.compile(r"^<([A-Za-z][A-Za-z0-9]*)>\s*<![^>]*?\$I=(\w)(?=\s|>)")
LOCUS=re.compile(r"^<([A-Za-z][A-Za-z0-9]*)\.([^,>]+),([^>]+)>\s*(.*)$")
SPLIT=re.compile(r"[\s,.]+")
SIMPLE=re.compile(r"[a-z]+")
CAND=re.compile(r"d[ao]i{1,3}ny")
PAID=re.compile(r"d[ao]i{1,3}n")
COMPOUND=re.compile(r"ckh|cth|cph|cfh|eee|ee|ch|sh|.")

def new_counts():
    return dict(
        face=set(),loci=0,strict=0,excluded_noisy=0,strict_type=set(),
        candidates=collections.Counter(),split=collections.Counter(),
        plain_tri=collections.Counter(),compound_tri=collections.Counter(),
    )

def inspect(path):
    counts=collections.defaultdict(new_counts)
    metadata={}
    hits=[]
    data=path.read_bytes()
    for l in data.decode('utf-8-sig').splitlines():
        m=META.match(l)
        if m: metadata[m[1]]=m[2]; continue
        if not (m:=LOCUS.match(l)): continue
        panel,num,cls,body=m.groups()
        kind=cls[1] if len(cls)>1 and cls[1] in 'PLCR' else 'other'
        groups=['all','herbal' if metadata.get(panel)=='H' else 'nonherbal',
                'class:'+kind]
        if kind=='P': groups.append('herbal:P' if metadata.get(panel)=='H' else 'nonherbal:P')
        if panel=='f89v2': groups.extend(['f89v2','f89v2:'+kind])
        segments=re.split(r'<->|<~>',body)
        for g in groups:
            counts[g]['face'].add(panel);counts[g]['loci']+=1
        for b,seg in enumerate(segments):
            # tag-removal is after forced boundaries, and does not repair bad tokens
            toks=[x for x in SPLIT.split(TAG.sub('',seg).strip()) if x]
            for i,w in enumerate(toks):
                if not SIMPLE.fullmatch(w):
                    for g in groups: counts[g]['excluded_noisy']+=1
                    continue
                cmpgroups=COMPOUND.findall(w)
                cp=panel=='f89v2'
                split=i+1<len(toks) and toks[i+1]=='y' and PAID.fullmatch(w)
                cand=CAND.fullmatch(w)
                for g in groups:
                    d=counts[g]
                    d['strict']+=1; d['strict_type'].add(w)
                    if cand: d['candidates'][w]+=1
                    if split: d['split'][w+' y']+=1
                    if cp and g.startswith('f89v2'):
                        if len(w)==3 and len(set(w))==3: d['plain_tri'][w]+=1
                        if len(cmpgroups)==3 and len(set(cmpgroups))==3: d['compound_tri'][w]+=1
                if cand or split:
                    hits.append([panel,num,cls,metadata.get(panel,'?'),str(b+1),str(i+1),w+(' y' if split else ''),("split" if split else "one")])
    out=dict(sha256=hashlib.sha256(data).hexdigest(),groups={})
    for g,d in sorted(counts.items()):
        d['face_count']=len(d.pop('face'));d['type_count']=len(d.pop('strict_type'))
        for t in ('plain_tri','compound_tri'):
            d[t+'_occ']=sum(d[t].values());d[t+'_types']=len(d.pop(t))
        out['groups'][g]=d
    out['hits']=hits
    return out

if __name__=='__main__':
    print(json.dumps({Path(p).name:inspect(Path(p)) for p in sys.argv[1:]},indent=2,sort_keys=True,ensure_ascii=False))
