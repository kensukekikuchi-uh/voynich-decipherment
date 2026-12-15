"""Independent same-analyst calculation of the two big integer coefficients.
First enumerate *actual raw strings* despite overlapping candidate parses,
then keep only those that transform correctly under a forward regex.
Multiply the two required rows of the generating function by carry-free
integer multiplication. No use of inverse37.py or codec37.py.
"""
from paper import rows
from pathlib import Path
from collections import Counter
from functools import lru_cache
import os,json,re
key={'ch':'th','sh':'sh','qo':'ko','ai':'i','ee':'e','ck':'g'}
@lru_cache(None)
def ways(w):
    if not w:return {''}
    s={w[0]+u for u in ways(w[1:])}
    for a,b in key.items():
        if w.startswith(b):
            s|={a+u for u in ways(w[len(b):])}
    return s
@lru_cache(None)
def options(w):
    ans=Counter()
    for raw in ways(w):
        parts=re.findall('sh|qo|ch|ai|ck|ee|[a-z]',raw)
        if ''.join(key.get(z,z)for z in parts)==w:
            ans[len(raw)-len(w),len(parts)]+=1
    return ans
def solve(words,groups):
    opt=[(options(w),m)for w,m in groups]
    bits=1+sum(sum(q.values()).bit_length()for q,m in opt)
    mind=sum(m*min(d for u,d in q)for q,m in opt)
    assert 1650-mind==1
    needed=1914-sum(map(len,words))
    assert needed==72
    mask=(1<<(bits*(needed+1)))-1
    p0,p1=1,0
    for q,m in opt:
        low=min(k for a,k in q);a0=a1=0
        for (e,d),ct in q.items():
            if (d-low)*m==0:a0+=ct<<(bits*e*m)
            if (d-low)*m==1:a1+=ct<<(bits*e*m)
        p0,p1=(p0*a0)&mask,(p1*a0+p0*a1)&mask
    return p1>>(bits*needed)
def main():
    raw=rows(Path(os.environ.get('VM_CON','../lstrong/conlan.html')))
    words=' '.join(raw).split()
    a=solve(words,((w,1)for w in words))
    b=solve(words,Counter(words).items())
    v=json.loads(Path('inverse.json').read_text())['author']
    assert a==v['unrestricted']['total'] and b==v['dictionary']['total']
    print('Independent raw-string enumeration, both coefficients agree:',a,b)
if __name__=='__main__':main()

