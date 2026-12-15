"""Exact inverse from O'Neil's published 14 rows, without recursive expansions."""
from pathlib import Path
from itertools import product
from hashlib import sha256
import json,os,re
from lxml import html
P=Path(__file__).resolve().parent
C=Path(os.environ.get('VM_ASC',P/'raw')); R=Path(os.environ.get('VM_ROOT',P.parent))
ONE,TWO='OCTOESOIC','IPUINOVEMB'
def checked(p,k):
    a=p.read_bytes()
    if sha256(a).hexdigest()!=k: raise ValueError('unexpected source: '+str(p))
    return a
def published():
    data=checked(C/'a40oneil.html','cb70cb2ab7468b1c9ab1a81addefb88e28cc9d849ee7c2faacbedb86e25186c2')
    doc=html.fromstring(data).xpath('//div[@class="plain notranslate"]')[0].text_content()
    assert sha256(doc.encode()).hexdigest()=='3e98b272b276d220ac5a17ac9ee0f82346ac7dc8bda3233105f6b50b15eae981'
    assert ONE in doc.split('\f')[4] and TWO in doc.split('\f')[8]
    fields=[x.strip() for x in doc.split('Special Value',1)[1].split('Key innovation:',1)[0].strip().split('\n\n')]
    assert len(fields)==14*5
    a={}; rank=[];d={}
    for i in range(0,len(fields),5):
        token,perc,n,base,sp=fields[i:i+5]
        assert int(n)==len(rank)+1 and int(perc[:-1])>=3
        val=base[0];rank.append((token,val,int(perc[:-1]),base.split('(')[1].split('%')[0]))
        for g in token.split('/'):
            assert g not in a
            a[g]=val
        if sp!='—':
            assert sp[0]==val
            d[val]=sp.split()[2]
    assert d=={'T':'NOVEM','N':'OCTO','C':'100','D':'QUATTUOR'}
    return a,d,rank
A,D,TABLE=published()
assert len(A)==16
TOKEN=r'ckh|cth|ch|sh|[a-z]'
def split(s):
    t=re.findall(TOKEN,s); assert ''.join(t)==s
    return tuple(t)
def options(v,p):
    if p=='base' or v not in D:return (v,)
    if p=='forced':return (D[v] if v!='C' else 'C',)
    if p=='numericC':return (D[v],)
    if p=='free':return (D[v],v)
    raise ValueError(p)
def evalword(w,p='forced',key=A):
    u=split(w)
    if any(v not in key for v in u):return None
    return ''.join(options(key[v],p)[0] for v in u)
def inverse(target,p='forced',key=A):
    # DP counts inverse paths indexed by the exact chain of input units.
    n=len(target); q=[set() for _ in range(n+1)];q[0].add(())
    for i in range(n):
        if not q[i]:continue
        for u,v in key.items():
            for t in options(v,p):
                if not t or not target.startswith(t,i):continue
                q[i+len(t)].update(row+(u,) for row in q[i])
    out=sorted(''.join(u) for u in q[n] if split(''.join(u))==u)
    for w in out:
        if p=='free':
            assert any(''.join(t)==target for t in product(*(options(key[u],p) for u in split(w))))
        else:assert evalword(w,p,key)==target
    return out
def audit():
    unknown=sorted(set('abcdefghijklmnopqrstuvwxyz')-set(A))
    j={}
    for p in ('base','forced','numericC','free'):
        alphabet=set(''.join(t for v in A.values() for t in options(v,p)))
        obj={}
        for x in (ONE,TWO,TWO[:-1],'NOVEMB'):
            obj[x]=dict(missing=''.join(sorted(set(x)-alphabet)),inverse=inverse(x,p),
                    plus_B_for_s=inverse(x,p,{**A,'s':'B'}))
        # A single unknown atomic sign -> ANY nonempty string. Because B occurs
        # exactly once, at the end, and no other rule can produce it, this sign
        # must be last and occur just once. Its new output is a nonempty suffix.
        fam=[]
        for cut in range(len(TWO)):
            for v in inverse(TWO[:cut],p):
                extra=''.join(x for x in unknown if split(v+x)==split(v)+(x,))
                if extra:fam.append([v,extra,TWO[cut:]])
        obj['single_unassigned_sign_only']=fam
        obj['distinct_inputs_any_suffix']=sum(len(r[1]) for r in fam)
        obj['distinct_inputs_B_only']=sum(len(r[1]) for r in fam if r[2]=='B')
        j[p]=obj
        assert 'B' not in alphabet and not obj[TWO]['inverse']
    assert j['base'][ONE]['inverse']==['rlyrairol']
    assert j['forced'][ONE]['inverse']==['dairol']
    assert j['free'][ONE]['inverse']==['dairol','rlyrairol']
    assert j['forced'][TWO[:-1]]['inverse']==j['free'][TWO[:-1]]['inverse']==['octheoy','oteoy']
    assert j['forced'][TWO]['plus_B_for_s']==j['free'][TWO]['plus_B_for_s']==['octheoys','oteoys']
    assert j['forced']['NOVEMB']['plus_B_for_s']==['ys']
    assert evalword('dairal')=='OCTOESOEC' and evalword('oteoyr')=='IPUINOVEMO'
    assert evalword('oteoys') is None and evalword('oteoys',key={**A,'s':'B'})==TWO
    return j
if __name__=='__main__':print(json.dumps(audit(),indent=2))
