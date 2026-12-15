"""Explore a repetition seen after examining the published matrix. The units are the printed EVA words."""
from pathlib import Path
from collections import Counter
import json, random
import recover
def candidates(seq,k,stop=False):
    first={}; out=[]
    for i in range(len(seq)-k+1):
        q=seq[i:i+k]
        if q not in first:first[q]=i
        elif i-first[q]>=k:
            if stop:return True
            out.append((first[q],i))
    return False if stop else out
def longest(seq):
    a=0;b=len(seq)//2+1
    while a+1<b:
        m=(a+b)//2
        if candidates(seq,m,True):a=m
        else:b=m
    return a
def real(Z,variant):
    pos=[(z['id'],i,w)for z in Z for i,w in enumerate(z[variant].split(),1)]
    ss=tuple(p[-1]for p in pos)
    k=longest(ss)
    cert=[]
    for i,j in candidates(ss,k):
        assert ss[i:i+k]==ss[j:j+k]
        assert len([r for r in range(len(ss)-k+1) if ss[r:r+k]==ss[i:i+k]])==2
        segment={'indices':(i,j),'first':[pos[i][:2],pos[i+k-1][:2]],'second':[pos[j][:2],pos[j+k-1][:2]],'hash':recover.sha(' '.join(ss[i:i+k]))}
        segment['first_breaks']=[d for d in range(1,k)if pos[i+d][1]==1]
        segment['second_breaks']=[d for d in range(1,k)if pos[j+d][1]==1]
        cert.append(segment)
    return dict(n=len(ss),k=k,cert=cert)
def main():
    A,B,Z=recover.data()
    table={v:real(Z,v)for v in ['eva','glyph','eva0']}
    assert len(table['eva']['cert'])==1
    rng=random.Random(440829)
    ss=[z['eva'].split()for z in Z]
    keys={w:i for i,w in enumerate(sorted({x for s in ss for x in s}))}
    source=[bytes(keys[w]for w in s)for s in ss]
    assert longest(b''.join(source))==table['eva']['k']
    hs=Counter()
    for i in range(9999):
        vec=[]
        for k in range(0,100,10):
            sh=source[k:k+10].copy();rng.shuffle(sh);vec.extend(sh)
        seq=b''.join(vec);n=longest(seq)
        hs[n]+=1
    table.update(nsim=sum(hs.values()),hist=dict(sorted(hs.items())),seed=440829,
        ge=sum(v for k,v in hs.items() if k>=table['eva']['k']))
    print(table['eva']);print(table['glyph']['k'],table['eva0']['k'],table['hist'])
    Path('repeat.json').write_text(recover.dump(table))
if __name__=='__main__':main()
