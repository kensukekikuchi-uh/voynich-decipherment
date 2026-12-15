"""Independent Matlach R66 check. Only structural counts and short public control strings."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import sys

ROOT = Path(sys.argv[1])
FROZEN = Path(sys.argv[2])
MAN = json.loads((FROZEN / "sources.json").read_text())
BASE = "acdefghiklmnopqrsty"
assert len(BASE) == 19
P = frozenset("P0 P1 Pb Pc Pr Pt".split())
bench = ("ckh", "cth", "cph", "cfh", "ch", "sh")
letters = frozenset(BASE)

def parse(raw):
    # File line wraps are not manuscript line endings.
    raw = re.sub(r'/\n/\s*', '', raw)
    faces = {}
    ignored = Counter()
    for l in raw.splitlines():
        if not l.strip() or l.startswith('#'):
            continue
        tag,_,t = l.partition('>')
        code = tag[1:]
        h,_,loc = code.partition('.')
        if not loc:
            assert h.startswith('f'), code
            faces[h] = []
            continue
        n,_,style = loc.partition(',')
        assert n.isdecimal() and len(style) == 3
        if style[0] == '!':
            ignored['invalid locus'] += 1
            continue
        if not h[1:2].isdigit():
            ignored['unnumbered'] += 1
            ignored['unnumbered P'] += style[1:] in P
            continue
        t = re.sub(r'<![^>]*>|<@[A-Z]=[^>]*>', '', t).strip()
        st=t.startswith('<%>')
        en=t.endswith('<$>')
        if st: t=t[3:]
        if en: t=t[:-3]
        faces[h].append((int(n), style[1:], st, en, t.strip()))
    return faces, dict(ignored)

def segments(face, paragraphs=False, plain=False, raw=False):
    # Edge-owned Pt is joined with its preceding P line, and never
    # used to produce a new line in the primary reconstruction.
    tup = list(face)
    if not paragraphs:
        for j, x in enumerate(tup):
            n, code, st, en, s = x
            if code not in P:
                continue
            if raw or plain:
                if raw or code=='P0':
                    yield (x,)
                continue
            if code == 'Pt':
                continue
            y = tup[j+1] if len(tup)>j+1 else None
            if y is not None and y[0]==n+1 and y[1]=='Pt' and not en and not y[2]:
                yield (x,y)
            else:
                yield (x,)
        return
    # Cut at non-P roles, a folio discontinuity, or explicit fresh start;
    # every accepted subrange begins at a start marker and ends at the first end marker.
    for j,x in enumerate(tup):
        if not x[2] or x[1] not in P:
            continue
        r=x[0]
        for k,y in enumerate(tup[j:],j):
            n,code,st,en,s=y
            if n!=r or code not in P or (j!=k and st):
                break
            if en:
                yield tuple(tup[j:k+1])
                break
            r+=1

Expansions = {
    'bare': {},
    'narrow': {'f':2,'m':2,'q':2,'n':1,'g':2},
    'broad': {'f':3,'m':3,'q':2,'n':1,'g':3,'r':2,'t':3,'p':4,'d':2,'k':2},
    'broade': {'f':4,'m':3,'q':2,'n':1,'g':3,'r':2,'t':3,'p':5,'d':2,'k':2},
}
def raw_parts(segment, bridge=False):
    out = []
    for x in segment:
        t = x[4]
        if bridge:
            t=t.replace('<->','.').replace('<~>','.')
        if any(c not in letters and c not in ',.' for c in t):
            return
        if not (set(t) & letters):
            return
        out.append(t)
    return tuple(out)
def counts(parts, mode='eva'):
    c = Counter()
    for t in parts:
        if mode=='eva':
            c.update(x for x in t if x in letters)
            continue
        for w in t.replace(',', '.' if mode=='bench_split' else '').split('.'):
            i = 0
            while i < len(w):
                x = next((q for q in bench if w.startswith(q,i)), w[i])
                c[x] += 1
                i += len(x)
    return c
def length(c, mapping):
    return sum(v*mapping.get(s,1) for s,v in c.items())
def rest(n):
    c=Counter(x%3 for x in n)
    p=[c[i] for i in range(3)]
    return dict(N=sum(p),residues=p,non_multiple=p[1]+p[2],min_added=2*p[1]+p[2])
def get_rows(items, bridge=False):
    return {k:parts for k,x in items.items() if (parts:=raw_parts(x,bridge)) is not None}
def pos(f, s):
    return (f,)+tuple(x[0] for x in s)
def part_of(f):
    return 'early' if int(re.match(r'f(\d+)',f)[1]) <= 56 else 'late'
def table_one(rows, c, name, extra=False):
    c=c or {}
    return rest(length(counts(x), c) for x in rows.values())

def rank_column(vectors, affine=False):
    # Eliminate in the vector space of COLUMN vectors, independent of original row-wise reduction.
    columns=list(map(list,zip(*vectors))) if vectors else [[] for _ in BASE]
    if affine:
        columns.append([1]*len(vectors))
    pivot_n=0
    for j,col in enumerate(columns):
        p = next((i for i in range(pivot_n,len(col)) if col[i] % 3), None)
        if p is None:
            continue
        for z in columns:
            z[pivot_n],z[p]=z[p],z[pivot_n]
        inv = col[pivot_n] % 3
        for z in columns[j+1:]:
            coeff = z[pivot_n]*inv % 3
            if coeff:
                for i in range(pivot_n,len(z)):
                    z[i]=(z[i]-coeff*col[i])%3
        pivot_n+=1
    return pivot_n
def by_time(rows):
    s={}
    for t in ('all','early','late'):
        sub={k:v for k,v in rows.items() if t=='all' or t==part_of(k[0])}
        vecs = [tuple(c[a] for a in BASE) for c in map(counts,sub.values())]
        g=rank_column(vecs)
        s[t]=dict(residue=table_one(sub,Expansions['narrow'],t),rank=g,solutions=3**(len(BASE)-g),
                  affine_rank=rank_column(vecs,True))
    return s

edition = {}
row_index={}
report={}
groups_index={}
for name in ("ZL3b","IT2a","RF1b-e"):
    b=(ROOT/MAN[name]["path"]).read_bytes()
    assert sha256(b).hexdigest() == MAN[name]["sha256"]
    faces,excluded=parse(b.decode('utf-8-sig'))
    scope=[k for k in faces if k[1:2].isdigit()]
    groups={
        'line': {pos(k,s):s for k in scope for s in segments(faces[k])},
        'locus': {pos(k,s):s for k in scope for s in segments(faces[k],raw=True)},
        'P0': {pos(k,s):s for k in scope for s in segments(faces[k],plain=True)},
        'paragraph': {pos(k,s):s for k in scope for s in segments(faces[k],paragraphs=True)},
    }
    r={k:get_rows(v) for k,v in groups.items()}
    groups_index[name]=groups
    row_index[name]=r
    edition[name]={'removed':excluded,'candidate_units':{k:len(v) for k,v in groups.items()}}
    for k,tab in r.items():
        edition[name][k]=by_time(tab)
        zz={}
        for bridge,mode,(f,ex) in product([False,True],['eva','bench_join','bench_split'],Expansions.items()):
            t=get_rows(groups[k],bridge)
            zz[f'{mode}/{int(bridge)}/{f}']=rest(length(counts(w,mode),ex) for w in t.values())
        edition[name][k]['sensitivity']=zz

def intersect(kind,names):
    tabs=[row_index[n][kind] for n in names]
    ints=set.intersection(*(set(g) for g in tabs))
    vals={k:[length(counts(tab[k]),Expansions['narrow']) for tab in tabs] for k in ints}
    scope={}
    for m in ('all','early','late'):
        active={k for k in ints if m=='all' or m==part_of(k[0])}
        exact = {k:tabs[0][k] for k in sorted(active)
                 if len(set(''.join(x for x in ''.join(tab[k]) if x in letters) for tab in tabs))==1}
        agree = {k:vals[k][0] for k in active if len({j%3 for j in vals[k]})==1}
        scope[m]={'same_locus':len(active),'same_mod_3':rest(agree.values()),'different_mod_3':len(active)-len(agree),
                  'identical_EVA_when_spacing_removed':by_time(exact)[m]}
    return scope

names=["ZL3b","IT2a","RF1b-e"]
joined={}
for typ,ns in [('line',names),('P0',names),('paragraph',names[:2])]:
    joined[typ]=intersect(typ,ns)
pg1,pgi,pgr=(row_index[k]['paragraph'] for k in names)
linemap={pos[0]+'.'+str(n):x for pos,s in groups_index['RF1b-e']['locus'].items() for x in s for n in [x[0]]}
borrowed={}
for (f,*seq),locs in groups_index['ZL3b']['paragraph'].items():
    full=[linemap.get(f+'.'+str(i)) for i in seq]
    if any(q is None or q[1]!=expected[1] for q,expected in zip(full,locs)):
        continue
    borrowed[(f,*seq)]=tuple(full)
preborrow=borrowed
borrowed=get_rows(borrowed)
row_index['RF1b-e']['paragraph_borrowed']=borrowed
row_index['ZL3b']['paragraph_borrowed']=pg1
row_index['IT2a']['paragraph_borrowed']=pgi
joined['paragraph_borrowed']=intersect('paragraph_borrowed',names)
phase=Expansions['narrow']
images={}
common=set.intersection(*(set(row_index[n]['line']) for n in names))
for f in ('f10r','f104v'):
    loc=min(x for x in common if x[0]==f and
            len({length(counts(row_index[n]['line'][x]),phase)%3 for n in names})==1 and
            length(counts(row_index[names[0]]['line'][x]),phase)%3)
    images[f] = {'locus':loc,'lengths':[length(counts(row_index[n]['line'][loc]),phase) for n in names]}
    if f=='f104v':
        x=row_index[names[0]]['line'][loc]
        words=x[0].split('.')
        alt1=words[1].replace('aiiin','aiin')
        images[f]['second_only'] = length(counts(('.'.join([words[0],alt1,*words[2:]]),)),phase)
row = [644,650,629,650,645,635,646,636,632,646]
r=[n%25 for n in row]
alphabet=dict(zip([19,0,4,20,10,21,11,7],"GAZFREQU"))
control={
    'GAZAFREQUE_trial': ''.join(alphabet[x] for x in r),
    'integer_slot_mod_25': r, 'non_ternary_slots':sum(not set(str(x))<=set('123') for x in row),
    'Gaines_fixed_examples':{
        '111113313': ''.join(chr(ord('A')+int("".join(str(int(k)-1) for k in x),3)) for x in ['111','113','313']),
        '222133113122': ''.join(chr(ord('A')+int("".join(str(int(k)-1) for k in x),3)) for x in ['222','133','113','122'])
    }
}
print(json.dumps(dict(editions=edition,joint=joined,image_positions=images,control=control,borrowed_candidates=len(preborrow)),indent=2))
