"""Independent RB R67 verification. Read fixed EVA only; do not assign meaning."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json
import re
import sys

D, F = map(Path,sys.argv[1:3])
src=json.loads((F/'sources.json').read_text())
kinds=frozenset("La Lc Lf Ln Lp Ls Lt Lz".split())
targets={'qokeedy','qokedy','choldaiin','sholdaiin','chol','daiin','chol.daiin','okeedo','oteedo',
     'otoopo','eeoldoee','oldaiin','eeoldaii','oldoee'}
schemes={'full_t_o':('ot','o'),'keep_k_o':('ok','o'),'t_keep_y':('ot','y'),'keep_k_y':('ok','y')}
plain=re.compile(r'[a-z]+\Z')
qok=re.compile(r'qok([a-z]{1,8})y\Z')
neutral=str.maketrans("tlp","ddd")

def read(b):
    des=b.decode('utf-8-sig')
    assert not re.search(r'/\r?\n/',des)
    meta={}
    for s in des.splitlines():
        if not s.startswith('<f'):
            continue
        f,_,t=s.partition('>')
        tag=f[1:]
        f,x,sel=tag.partition('.')
        if not x:
            meta=dict(re.findall(r'\$([A-Z])=([^\s>]+)',t))
            continue
        if not f[1:2].isdigit():
            continue
        n,_,k=sel.partition(',')
        if k.startswith('!'):
            continue
        assert n.isdecimal() and len(k)==3
        meta.update(dict(re.findall(r'<@([A-Z])=([^>]+)>',t)))
        body=re.sub(r'<![^>]*>|<@\w=[^>]*>|<[%$]>','',t).strip()
        yield (f,int(n),k[1:],body,meta.get('I','?'),meta.get('H','?'),meta.get('L','?'))
def tokens(s,mode):
    for x in re.split(r'<[-~]>',s):
        if mode!='strict':
            x=x.replace(',','.' if mode=='split' else '')
        yield tuple(t if plain.fullmatch(t) else None for t in x.split('.') if t)
def key(f,z):
    if z=='expanded': return f
    base=re.search(r'^f(\d+)([rv])',f)
    if z=='side': return 'f'+base[1]+base[2]
    if z=='leaf': return 'f'+base[1]
    raise ValueError(z)
def number(f):
    return int(re.search(r'\d+',f)[0])
def context(rows,sp,l0,start):
    r={'P0':[], 'Lbl':[]}
    for f,n,k,s,i,h,lang in rows:
        if start!='all' and ((number(f)>=57)!=(start=='late')):
            continue
        role = 'P0' if k=='P0' else 'Lbl' if k in kinds or (l0 and k=='L0') else None
        if role:
            r[role].extend((f,n,t,i,h,lang,g,w+1) for g,seg in enumerate(tokens(s,sp),1) for w,t in enumerate(seg) if t is not None)
    return r
def touches(P,L,S,zone):
    p={key(a[0],zone) for a in P}
    l={key(a[0],zone) for a in L}
    inter=p & l
    source={(key(a[0],zone),m) for a,m in S}
    eligible={x for x in source if x[0] in inter}
    return dict(objects_P0_and_label=len(inter), eligible=len(eligible)),eligible

def transfer(ctx):
    P,L=ctx['P0'],ctx['Lbl']
    Lpos=defaultdict(list)
    for a in L:
        Lpos[a[2]].append(a)
    S,starts = [], defaultdict(set)
    for a in P:
        m=qok.fullmatch(a[2])
        if m:
            z=m[1]; S.append((a,z)); starts[z].add(a[0]+'.'+str(a[1]))
    geometries = {k:touches(P,L,S,k) for k in ('expanded','side','leaf')}
    one = {}
    for k,(pre,tail) in schemes.items():
        rev={w for w in Lpos if w.startswith(pre) and w.endswith(tail) and 1<=len(w)-len(pre)-len(tail)<=8}
        pairs={pre+stem+tail:stem for stem in starts if pre+stem+tail in Lpos}
        p=len(pairs)
        w=[]; scope={}
        for geo,(_,eligible) in geometries.items():
            linked={(key(a[0],geo),stem) for word,stem in pairs.items() for a in Lpos[word]} & eligible
            nt=sum((key(a[0],geo),stem) in eligible for word,stem in pairs.items() for a in Lpos[word])
            scope[geo]=dict(matching=len(linked),matching_L_tokens=nt, matches_by_object=sorted(linked))
        for word,stem in sorted(pairs.items()):
            w.append(dict(word=word,stem=stem,loci=[[a[0]+'.'+str(a[1]),a[-2],a[-1]] for a in Lpos[word]],
                          source_loc_count=len(starts[stem]), symmetric=word==word[::-1],
                          symmetric_collapsed=word.translate(neutral)==word.translate(neutral)[::-1]))
        one[k]=dict(reverse_eligible_types=len(rev), reverse_eligible_tokens=sum(len(Lpos[x]) for x in rev), types_matching=p,
                    label_tokens_matching=sum(len(Lpos[x]) for x in pairs), per_position=scope, matched=w)
    return dict(P0_tokens=len(P),label_tokens=len(L),source_eligible_tokens=len(S),source_eligible_types=len(starts),
                label_q=sum(x[2].startswith('q') for x in L),P0_q=sum(x[2].startswith('q') for x in P),
                denominators={k:z for k,(z,_) in geometries.items()},comparisons=one)

def literal(rows,mode):
    a=defaultdict(lambda:defaultdict(int))
    for f,n,k,s,i,h,lang in rows:
        role='P0' if k=='P0' else 'L_primary' if k in kinds else 'L0' if k=='L0' else 'other'
        for seq in tokens(s,mode):
            c=Counter(w for w in seq if w in targets)
            c['chol.daiin']+=sum(x=='chol' and y=='daiin' for x,y in zip(seq,seq[1:]))
            for w,n0 in c.items():
                if n0:
                    a[w][role]+=n0
                    if role=='P0':a[w]['Currier:'+lang]+=n0
                    if w in ('choldaiin','oteedo','okeedo','eeoldoee','otoopo','oldaiin') and k=='P0' or w=='oteedo':
                        a[w][f+':'+str(n)+':'+k]+=n0
    return {k:dict(v) for k,v in a.items()}
def mirror(seq,collapse):
    vals=defaultdict(list)
    for f,n,t,i,h,l,g,u in seq:
        if not 5<=len(t)<=12:
            continue
        if collapse:t=t.translate(neutral)
        N=len(t)
        vals[i,h,N].append((t[:N//2],t[-(N//2):][::-1]))
    obs=sum(x==y for vals0 in vals.values() for x,y in vals0)
    size=sum(map(len,vals.values()))
    num=Fraction()
    for arr in vals.values():
        freq1=Counter(a for a,b in arr)
        freq2=Counter(b for a,b in arr)
        num+=Fraction(sum(freq1[k]*freq2[k] for k in freq1.keys() & freq2.keys()),len(arr))
    return dict(eligible=size,observed=obs,expected_ratio=[num.numerator,num.denominator],
                expected=float(num),bucket_count=len(vals))
def square(w):
    n=len(w)
    return dict(rows=w,cols=[''.join(x) for x in zip(*w)],
                transpose_cells=sum(a!=b for A,B in zip(w,zip(*w)) for a,b in zip(A,B)),
                half_turn_cells=sum(a!=b for A,B in zip(w,reversed(w)) for a,b in zip(A,reversed(B))),
                center=w[n//2][n//2])
out={}
for e in ('ZL3b','IT2a','RF1b-e'):
    b=(D/src[e]['path']).read_bytes()
    assert sha256(b).hexdigest()==src[e]['sha256']
    rows=list(read(b))
    data={'transfers':{},'mirror':{},'literal':{}}
    for sp in ('strict','split','join'):
        data['literal'][sp]=literal(rows,sp)
        for l0 in (False,True):
            for w in ('early','late','all'):
                k=f'{sp}/{int(l0)}/{w}'
                ctx=context(rows,sp,l0,w)
                data['transfers'][k]=transfer(ctx)
                if sp=='strict' and not l0:
                    data['mirror'][w]={role:{'identity':mirror(z,False),'join_tdlp':mirror(z,True)} for role,z in ctx.items()}
    out[e]=data
forms=('oteedo','eeoldoee','otoopo','okeedo')
mirror_rows={w:[[i+1,a,b] for i,(a,b) in enumerate(zip(w,w[::-1])) if i<len(w)//2 and a!=b] for w in forms}
foreign=defaultdict(set)
for w in forms[:2]:
    for a,b in zip(w,w[::-1]):
        foreign[a].add(b)
hist={'Magdalene_F_3_21_photo':square('sator arepo tenet opera rotas'.split()),'Egerton_catalogue_as_grid':square('sator arepo tenet spera rotas'.split())}
print(json.dumps(dict(editions=out, reflections=mirror_rows, fixed_involution_conflicts={k:sorted(v) for k,v in foreign.items() if len(v)>1}, historical=hist),ensure_ascii=False,indent=2))
