#!/usr/bin/env python3
"""Post-screen diagnosis: do two superficially similar endings share any one key?
Exact = all positions; approximate = forget one aligned pair or skip one insertion/deletion.
Ignoring a letter is generous: it need never be supplied. One direction and both tested.
"""
import sys
sys.dont_write_bytecode=True
import rubrics as R
import stress
from collections import Counter,defaultdict
from itertools import combinations
from math import comb
import json,re
def support(a,b,bijective=True,forgive=0):
    if len(a)!=len(b) or '?' in a:return set()
    da=[len(x)-len(y) for x,y in zip(a,b)]
    if sum(map(abs,da))>forgive:return set()
    def partial(pairs):
        c={}
        for x,y in pairs:
            if c.setdefault(x,y)!=y:return
        if bijective and len(c)>len(set(c.values())):return
        possible.add(frozenset(c.items()))
    possible=set()
    if any(da):
        i=next(i for i,d in enumerate(da) if d)
        if da[i]==1:
            for j in range(len(a[i])):
                partial(zip(''.join(stress.drop(a,i,j)),''.join(b)))
        elif da[i]==-1:
            for j in range(len(b[i])):
                partial(zip(''.join(a),''.join(stress.drop(b,i,j))))
    else:
        pairs=list(zip(''.join(a),''.join(b)))
        partial(pairs)
        if forgive:
            for i in range(len(pairs)):partial(pairs[:i]+pairs[i+1:])
    return possible
def overlaps(keys1,keys2,bi):
    count=0;sample=None
    for k1 in keys1:
        for k2 in keys2:
            m=k1|k2
            if len(m)!=len(dict(m)):continue
            if bi and len(m)!=len(set(dict(m).values())):continue
            count+=1
            if sample is None or len(m)>len(sample) or (len(m)==len(sample) and sorted(m)<sample):sample=sorted(m)
    return count,sample
def check(A,kind,dictionary,bi,forgive):
    hist=[];last=None;found=defaultdict(lambda:defaultdict(list));result={}
    for name,(p,begin,end,words) in A.items():
        if p!=last or begin:hist=[]
        last=p;hist+=[R.eva(w,kind) for w in words]
        label='marginal' if p=='f116v' else 'end' if end else 'body'
        for y in dictionary:
            if len(hist)<len(y):continue
            x=tuple(hist[-len(y):])
            k=support(x,y,bi,forgive)
            if k:found[label][y].append((name,x,k))
        if end:hist=[]
    for label in ['end','body','marginal']:
        tally=Counter();consistent=[];identical=[];nominal=[];single=[];accum=set()
        for y,rows in sorted(found[label].items()):
            for a,x,k in rows:
                accum.add(a)
                if label!='body' or len(single)<6:single.append((a,' '.join(x),' '.join(y)))
            tally['possible_matches']+=len(rows)
            tally['same_target_unordered_pairs']+=comb(len(rows),2)
            for (a,x,k),(b,z,l) in combinations(rows,2):
                different=a.split('.')[0]!=b.split('.')[0]
                if different:tally['different_sides_same_target']+=1
                n,key=overlaps(k,l,bi)
                if n:
                    tally['shared_key']+=1
                    if different:tally['different_sides_shared']+=1
                    if x==z:identical.append((a,b))
                    if len(consistent)<10:consistent.append((a,b,' '.join(x),' '.join(z),' '.join(y),key))
                if len(nominal)<8:nominal.append((a,b,' '.join(y),n>0))
        tally['same_exact_ciphertext']=len(identical)
        tally['distinct_locations']=len(accum)
        result[label]=dict(tally=tally,single=single,nominal=nominal,consistent=consistent)
    return result
def empirical(known):
    pairs=stress.stress_control(known)
    base=[(tuple(x['pair']),tuple(x['prediction'])) for L in pairs.values() for x in L]
    denom={};summary=[]
    for bi,e in [(True,0),(True,1),(False,0),(False,1)]:
        tables=[support(x,y,bi,e) for x,y in base]
        usable=[i for i,q in enumerate(tables) if q]
        comp=[(i,j) for i,j in combinations(usable,2) if overlaps(tables[i],tables[j],bi)[0]]
        summary.append(dict(bijective=bi,forgive=e,n=len(base),nominal=len(usable),sharing_pairs=len(comp),maxpairs=comb(len(usable),2)))
    return summary
def main():
    raw=R.xml();labels=R.dictionary(raw)[1]
    terms=sorted(tuple(k.split()) for k,v in labels['sources'].items() if 'control' not in v)
    out={'known':empirical(R.keycheck(raw)),'tests':{}}
    for split in [False,True]:
        A=R.parse(R.TRANS[0],split)
        for kind in range(4):
            for bi,e in [(True,1),(False,0),(False,1)]:
                result=check(A,kind,terms,bi,e)
                tag=f'split{int(split)}_unit{kind}_bi{int(bi)}_skip{e}'
                out['tests'][tag]=result
                print(tag,[tuple(result[z]['tally'][u] for u in ['distinct_locations','same_target_unordered_pairs','shared_key']) for z in ['end','body','marginal']],flush=True)
    return out
if __name__=='__main__':
    (R.H/'crosscheck.json').write_text(json.dumps(main(),indent=1)+'\n')

