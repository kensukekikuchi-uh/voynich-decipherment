"""Second post-hoc diagnostic, not a redefinition of the first one.
Given all C cuts that passed the necessary tests, enumerate code assignments
using the substring domains for each printed letter independently.
"""
from common import *
from spaceless import text
from itertools import product
def eachmap(v,w):
    # A candidate output for letter x is a (possibly empty) substring of
    # every output whose input contains x. This gives a small complete domain.
    dom={}
    for u,y in zip(v,w):
        subs={y[i:j]for i in range(len(y)+1)for j in range(i,len(y)+1)}
        for x in set(u):
            dom[x]=subs.intersection(dom.get(x,subs))
    order=sorted(dom,key=lambda x:(len(dom[x]),x))
    def gen(d,j):
        for u,y in zip(v,w):
            if sum(len(d.get(x,''))for x in u)>len(y):return
            if all(x in d for x in u) and emit(u,d)!=y:return
        if j==len(order):yield d;return
        x=order[j]
        for z in sorted(dom[x]):yield from gen({**d,x:z},j+1)
    yield from gen({},0)
def emit(s,d):return ''.join(d[k]for k in s)
def places(s,w):
    for i in range(len(s)-len(w)+1):
        if all(a=='?'or a==b for a,b in zip(s[i:],w)):yield i
def permitted(v,d,a,b):
    assert set(''.join(v)).difference(d)=={'i'}and v[9][-1]=='i'
    assert v[9].count('i')==1 and sum(t.count('i')for t in v)==1
    wordsA=[emit(v[key-1],d)for key in ids[0]]
    if not all(wordsA):return 'A_empty'
    aa=next(places(a,''.join(wordsA)),None)
    if aa is None:return 'A_no_occurrence'
    wordsB=[emit(v[key-1],d)for key in ids[1][1:]]
    if not all(wordsB):return 'B_empty'
    prefix=emit(v[9][:-1],d)
    for start in places(b,''.join(wordsB)):
        for j in places(b[:start],prefix):
            if j<start and '#' not in b[j+len(prefix):start]:
                assert '?'not in b
                return 'feasible'
    return 'B_no_occurrence'
def selftest(v):
    # Whole-word omissions prohibited; source alphabet omissions permitted.
    d={x:x for x in set(''.join(v[:7]))};d['e']=''
    ab=[''.join(emit(v[j-1],{**d,'i':'zz'})for j in vec)for vec in ids]
    assert permitted(v,d,*ab[:2])=='feasible'
    assert permitted(v,d,'?'+ab[0][1:],ab[1])=='feasible'
    assert permitted(v,d,ab[0][1:],ab[1])=='A_no_occurrence'
    assert permitted(v,d,ab[0],ab[1][2:])=='B_no_occurrence'
    assert len(list(eachmap(['ab','ac'],['a','a'])))==2
    assert len(list(eachmap(['ab','a'],['a','a'])))==1
    return 'planted erasure, wild A, truncated A and B, two count tests'
def main():
    verify();v=source()
    prior=json.loads(Path('erasing.json').read_text())
    out={'test':selftest(v)}
    for k,r in prior.items():
        if not isinstance(r,dict):continue
        a,b,c=text(*k.split('/'));log=[]
        for cuts,words,fail,passes in r['cutLog']:
            ways=Counter(permitted(v,d,a,b)for d in eachmap(v[:7],words))
            assert bool(ways)==passes
            if ways:log.append([cuts,ways])
        out[k]=log
        print(k,log)
    store('extended.json',out)
if __name__=='__main__':main()
