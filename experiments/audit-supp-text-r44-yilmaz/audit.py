"""Independent R44 audit. No original routines imported, no source text emitted."""
from collections import Counter, defaultdict, deque
from functools import lru_cache
from hashlib import sha256
from html import unescape
from itertools import combinations
from pathlib import Path
from typing import NamedTuple
import argparse, gzip, json, re, string

LOCK='7f35cd1715059fd0b58f056c320b6bace4932dac8eab605abc79e4ef30b65fa4'
PLAIN='8398c861bfc0b5cef67fbff817b7a4701dcea785f6bb2d04c0889921effa05ef'
C_LOCK='6bd85a7709e8811f47e8fdcea72854efffd54d7e4ba4f330d5653d3ba574133c'
SHA50='842b6c190d045d92593f49b30230e9987cbf19c7aef42bd9dab16876f058de2a'
CROSS={7,53,54,68,83,91,96}
SEEN={1,2,3,81,82,83}
AtoZ=string.ascii_lowercase
WORD=re.compile('[a-z]+')
RUNIC=re.compile(r'[\U00010C00-\U00010C4F]+')

def H(a):
    if isinstance(a,str):a=a.encode()
    return sha256(a).hexdigest()

def pin(path,ref):
    data=path.read_bytes()
    assert H(data)==ref,path
    return data

class CLine(NamedTuple):
    id:int
    face:str
    eva:tuple
    glyph:tuple
    runes:str
    direct:bool

def table(raw):
    d=re.search(r'<div class="plain notranslate">(.*?)</div>',raw.decode(),re.S)
    assert d
    txt=unescape(d[1])
    txt=txt[txt.index('Table A:'):]
    assert H(txt)==PLAIN
    pages={i:tuple(re.sub(r'\s+',' ',x.strip())for x in re.split(r'\r?\n[ \t\r\n]*\n',s.strip()))
           for i,s in enumerate(txt.split('\x0c'),4) if s.strip()}
    assert len(pages)==26
    A={};B={}
    for p in range(4,14):
        blocks=pages[p]
        cur=A if 4<=p<=6 else B
        for i,x in enumerate(blocks[:-3]):
            if not x.isdecimal():continue
            n=int(x)
            l,r,s=blocks[i+1:i+4]
            v=s.replace(' ','').split('/')
            assert WORD.fullmatch(l) and WORD.fullmatch(r) and all(RUNIC.fullmatch(w)for w in v)
            assert n not in cur
            cur[n]=(l,r,tuple(v))
    assert sorted(A)==list(range(1,30)) and sorted(B)==list(range(1,101))
    C={}
    for p in range(15,29):
        blocks=pages[p]
        nums=sorted(int(x)for x in blocks if x.isdecimal())
        anchors=[(i,m[1])for i,s in enumerate(blocks) if (m:=re.fullmatch(r'(?:lody )?(f[0-9]+[rv][0-9]*)',s))]
        assert len(nums)==len(anchors)
        for n,(i,f) in zip(nums,anchors):
            ea,gl,r=blocks[i+1:i+4]
            # Fixed flags and continuation read back from the same webpage. The
            # associated reading need not equal the underlying paginated PDF.
            if n==7:
                x,y,z=pages[16][6:9]
                ea+=' '+x
                gl+=' '+y
                r+=' '+z
            if n==53:gl=gl+" "+pages[22][8].split()[0]
            if n==68:
                x,z=pages[24][5:7]
                gl+=' '+x; r+=' '+z
            if n==83:ea+=' '+pages[26][6]
            if n in {91,96}:
                r=pages[27][54 if n==91 else 55]
                if n==91:gl=pages[27][4]
            assert all(WORD.fullmatch(x)for x in (ea+' '+gl).split())
            C[n]=CLine(n,f,tuple(ea.split()),tuple(gl.split()),r,blocks[i-1]==str(n))
    assert sorted(C)==list(range(1,101))
    assert H(''.join(f'{n}\t{c.face}\t{" ".join(c.eva)}\t{" ".join(c.glyph)}\n'for n,c in C.items()))==C_LOCK
    return A,B,C

def foot(f):
    return re.sub(r'([rv])\d+$',r'\1',f)

def named(f):
    return 'fRos' if f in {'f85v','f86r'} else foot(f)

class TLine(NamedTuple):
    panel:str
    line:int
    genre:str
    ord:int
    text:str

def trans(raw):
    rows=[]
    for ln,L in enumerate(raw.decode('latin1').splitlines(),1):
        m=re.match(r'^<(f(?:\d+[rv]\d*|Ros))\.(\d+),.(\w+)>\s*(.*)$',L)
        if not m:continue
        f,n,k,s=m.groups()
        s=re.sub(r'<[-~]>','.',s)
        s=re.sub(r'<[^>]+>','',s).strip()
        rows.append(TLine(f,int(n),k,ln,s))
    return rows

def oldtrans(raw):
    out=defaultdict(list)
    for ln,L in enumerate(gzip.decompress(raw).decode('latin1').splitlines(),1):
        m=re.match(r'^<(f\w+)\.(\w+)\.(\w+);(\w+)>\s*(.*)$',L)
        if not m:continue
        f,g,n,w,s=m.groups()
        s=re.sub(r'\{label:([^{}]+)\}',r'.\1.',s)
        s=re.sub(r'\{[^{}]*\}','',s)
        s=re.sub(r'[ =-]','.',s.replace('!',''))
        out[w].append(TLine(f,ln,g,ln,s))
    assert sum(len(v) for v in out.values())==17357
    return {'Stolfi-'+k:v for k,v in out.items()}

def th(s,split=True):
    s=s.replace(',', '.' if split else '')
    return tuple(x if WORD.fullmatch(x) else None for x in s.split('.') if x)

def side_rows(rows):
    e=defaultdict(list)
    for r in rows:e[foot(r.panel)].append(r)
    return dict(e)

def literal_checks(rows, C):
    sides=side_rows(rows)
    res={}
    for split in [True,False]:
        blocks={f:[th(r.text,split)for r in rr]for f,rr in sides.items()}
        vocab={f:{x for row in b for x in row if x}for f,b in blocks.items()}
        book=set().union(*vocab.values())
        named_exact=set(); misplaced=set(); face_vocab=set(); book_vocab=set()
        for n,c in C.items():
            f=named(c.face)
            for loc,ll in blocks.items():
                if any(any(r[j:j+len(c.eva)]==c.eva for j in range(len(r)-len(c.eva)+1)) for r in ll):
                    (named_exact if loc==f else misplaced).add(n)
            if all(x in vocab.get(f,set())for x in c.eva):face_vocab.add(n)
            if all(x in book for x in c.eva):book_vocab.add(n)
        res[split]=(len(named_exact),len(misplaced),len(face_vocab),len(book_vocab))
    return res

class Finder:
    def __init__(self,pats):
        self.t=[{}];self.back=[0];self.out=[set()]
        for v in pats:
            i=0
            for ch in v:
                if ch not in self.t[i]:
                    self.t[i][ch]=len(self.t);self.t.append({});self.back.append(0);self.out.append(set())
                i=self.t[i][ch]
            self.out[i].add(v)
        todo=deque(self.t[0].values())
        while todo:
            j=todo.popleft()
            for ch,k in self.t[j].items():
                self.back[k]=self.step(self.back[j],ch)
                self.out[k].update(self.out[self.back[k]])
                todo.append(k)
    @lru_cache(None)
    def step(self,node,c):
        while node and c not in self.t[node]:
            node=self.back[node]
        return self.t[node].get(c,0)
    @lru_cache(None)
    def ambiguous(self,node):
        return frozenset(self.step(node,c) for c in AtoZ)
    def scan(self,slots,ways):
        active={0};res=set()
        def one_unknown(states):
            return set().union(*(self.ambiguous(z)for z in states))
        for slot in slots:
            new=set()
            for opt in slot:
                state=active
                for c in opt:
                    if c=='?':
                        if ways==1:state=one_unknown(state)
                        else:
                            b1=one_unknown(state);b2=one_unknown(b1);b3=one_unknown(b2)
                            state=state|b1|b2|b3
                    else:state={self.step(z,c)for z in state}
                    for n in state:res.update(self.out[n])
                new.update(state)
            active=new
        return res

def symbols(text):
    s=re.sub(r'@[0-9]+;','?',text)
    s=re.sub(r"[.,{}']", '', s)
    res=[]
    for m in re.finditer(r'\[([^\]]*)\]|([a-z?I])',s):
        a,b=m.groups()
        res.append(tuple(a.split(':')) if a is not None else ('?' if b=='I'else b,))
    assert all(all(set(x)<=set(AtoZ+'?') for x in v)for v in res)
    # Never silently drop an unhandled stored symbol (including a literal bracket).
    assert re.sub(r'\[([^\]]*)\]|([a-z?I])','',s)=='',s[:120]
    return res

def matches(rows,C):
    pats={n:''.join(c.eva)for n,c in C.items()}
    f=Finder(set(pats.values()))
    present=side_rows(rows)
    by={}
    for way in (1,3):
        hit={x:f.scan(symbols(''.join(r.text for r in rr)),way)for x,rr in present.items()}
        in_scope=[n for n,c in C.items()if named(c.face) in hit]
        assigned=[n for n in in_scope if pats[n] in hit[named(C[n].face)]]
        anywhere=[n for n,p in pats.items()if any(p in a for a in hit.values())]
        by[way]=(len(in_scope),assigned,anywhere)
    return by

def controls(docs,C):
    byloc={k:{(r.panel,r.line):th(r.text)for r in rows} for k,rows in docs.items()}
    vocab={k:defaultdict(set)for k in docs}
    for k,rows in docs.items():
        for r in rows:
            ws=th(r.text)
            for i in range(len(ws)):
                for j in range(i+1,min(i+8,len(ws))+1):
                    q=ws[i:j]
                    if None not in q:vocab[k][foot(r.panel)].add(q)
    def choose(broad,n,c):
        qq=[]; K=len(c.eva)
        for r in docs['ZL']:
            if broad:
                if foot(r.panel)!=named(c.face):continue
            elif not(r.panel==c.face and r.genre=='P0'):continue
            w=th(r.text)
            for i in range(len(w)-K+1):
                q=w[i:i+K]
                if None not in q:
                    qq.append((H(f'Oghur44|{n}|{r.ord}|{i+1}'),r.panel,r.line,q))
        return min(qq)[1:]if qq else None
    for broad in (False,True):
        cc=[x for n,c in C.items()if (x:=choose(broad,n,c)) is not None]
        print('matched control', 'side'if broad else 'P0 exact panel',len(cc))
        for k in docs:
            same=wrong=0
            for i,(f,l,q)in enumerate(cc):
                w=byloc[k].get((f,l),())
                same+=any(w[ix:ix+len(q)]==q for ix in range(len(w)-len(q)+1))
                a=next(foot(cc[j%len(cc)][0])for j in range(i+1,i+len(cc))if foot(cc[j%len(cc)][0])!=foot(f))
                wrong+=q in vocab[k][a]
            print(k,'same locus',same,'neighbor wrong side',wrong)

def left_and_right_sequences(C):
    at=[]
    for n,c in C.items():at.extend((n,i,v)for i,v in enumerate(c.eva,1))
    L=[x[2]for x in at]
    N=len(L)
    k=0; pairs=[]
    # Longest exact equal interval before its duplicate, with no overlap.
    for d in range(1,N):
        run=0
        for j in range(d,N):
            if L[j]==L[j-d]:
                run+=1
                length=min(run,d)
                if length>=k:
                    if length>k:k=length;pairs=[]
                    if length:pairs.append((j-d-length+1,j-length+1))
            else:run=0
    print('table words/types',N,len(set(L)),'longest disjoint',k,pairs)
    for i,j in pairs:
        ix=[]
        for b in (i,j):
            q=at[b:b+k]
            ix.append(([q[0][:2],q[-1][:2]], [u+1 for u in range(k-1)if q[u][0]!=q[u+1][0]]))
        h=H(' '.join(L[i:i+k]))
        print('repeat spans/internal printed boundaries/hash',ix,h)
        assert h==SHA50 and (i,j,k)==(361,479,50)
    return tuple(L[pairs[0][0]:pairs[0][0]+k])

def repeat_mss(rows,section):
    db={f:tuple(x for r in rr for x in th(r.text))for f,rr in side_rows(rows).items()}
    # supplementary: only fully written tokens; windows never cross a side or missing group
    def compare(K):
        first={}
        for f,ws in db.items():
            for i in range(len(ws)-K+1):
                q=ws[i:i+K]
                if None in q:continue
                if q in first and first[q]!=f:return True
                if q not in first:first[q]=f
        return False
    lo=0;hi=max(map(len,db.values()))+1
    while hi-lo>1:
        q=(lo+hi)//2
        if compare(q):lo=q
        else:hi=q
    k=len(section)
    spots=[f for f,ws in sorted(db.items()) if any(ws[i:i+k]==section for i in range(len(ws)-k+1))]
    return k,spots,lo

def convert(rules):
    key=set(''.join(v for a in rules.values()for v in a))
    vowels=set(''.join(v for g in 'aeio'for v in rules[g]))
    vowels2=vowels|set(''.join(rules['ee']+rules['ii']))
    units=set(rules)
    @lru_cache(None)
    def all_image(s):
        if not s:return {''}
        return {x+y for g in units if s.startswith(g)for x in rules[g]for y in all_image(s[len(g):])}
    @lru_cache(None)
    def exact_flat(s,t):
        if not s:return not t
        return any(exact_flat(s[len(g):],t[len(v):])for g in units if s.startswith(g)for v in rules[g]if t.startswith(v))
    @lru_cache(None)
    def reduce1(s,vplus):
        return ''.join(sorted(set_to_emit(s,vplus)))
    def set_to_emit(s,vplus):
        return (a for a in s if a not in (vowels2 if vplus else vowels))
    def bag(s, t, vplus=False, collapse=False):
        src=''.join(s)if collapse else '.'.join(s)
        want=Counter(reduce1(t,vplus))
        key_order=sorted(want)
        left=tuple(want[x]for x in key_order)
        @lru_cache(None)
        def run(i,n):
            if i==len(src):return not any(n)
            if src[i]=='.':return run(i+1,n)
            for g in units:
                if not src.startswith(g,i):continue
                for v in rules[g]:
                    w=Counter(reduce1(v,vplus))
                    if set(w)-set(key_order):continue
                    z=tuple(x-w[a]for a,x in zip(key_order,n))
                    if min(z,default=0)<0:continue
                    if run(i+len(g),z):return True
            return False
        return run(0,left)
    def one(ws,rt):
        t=''.join(rt.split())
        if set(t)-key:return (False,)*4
        truth=any(exact_flat(''.join(lst),u)for u in (t,t[::-1])for lst in (ws,ws[::-1]))
        bags=bag(ws,t)
        extra=bag(ws,t,True)
        strongest=bag(ws,t,True,True)
        return truth,bags,extra,strongest
    # Return one disjunctive outcome per published row; the glyph and EVA columns are separate.
    return one, all_image, key, vowels

def mapping(A,B,C):
    for ix in (1,0):
        rules={r[ix]:r[2]for r in A.values()}
        model,gen,outputs,vowels=convert(rules)
        got={}
        for n,r in B.items():
            got[n]=[any(vals)for vals in zip(*(model((r[ix],),t)for t in r[2]))]
        best=[sum(c)for c in zip(*got.values())]
        # Wordwise controls against all original inputs where a finite expansion exists.
        npos=0
        for c in C.values():
            ws=c.eva if ix==1 else c.glyph
            g=[gen(x)for x in ws]
            if all(g):
                a=' '.join(min(v)for v in g)
                assert all(model(ws,a)) and all(model(ws,a[::-1]))
                npos+=1
        rows=[c for n,c in C.items()if n not in CROSS and all(RUNIC.fullmatch(x)for x in c.runes.split())]
        q=[sum(z)for z in zip(*(model(c.eva if ix==1 else c.glyph,c.runes)for c in rows))]
        print('A column', 'standard EVA'if ix==1 else 'visual', 'target with alternative kept as one row',best,
          'C pure, clean',len(rows),q, 'C synthetic controls', npos)
        print('B exact row IDs',[n for n,v in got.items()if v[0]])
        print('B vowel-relaxed row IDs',[n for n,v in got.items()if v[1]])
        if ix==1:
            print('B11 symbols wholly outside A', [f'U+{ord(x):04X}'for x in sorted(set(''.join(B[11][2]))-outputs)],
                  'unmapped input w', 'w' not in rules)
            assert best==[20,37,37,37] and q==[0]*4 and len(rows)==63

def win(rr,K):
    splits=[tuple(x for x in b.split(',')if x) for b in '.'.join(r.text for r in rr).split('.')]
    blocks=[b for b in splits if b]
    results={i:set()for i in range(1,K+1)}
    @lru_cache(None)
    def extensions(block,j,n):
        if n==0:return {()}
        if block>=len(blocks): return set()
        cur=blocks[block]
        v=set()
        for to in range(j+1,len(cur)+1):
            w=''.join(cur[j:to]); w=w if WORD.fullmatch(w)else None
            nxt=(block,to)if to<len(cur)else (block+1,0)
            if n==1:v.add((w,))
            else:v.update((w,)+x for x in extensions(*nxt,n-1))
        return v
    for b,ws in enumerate(blocks):
        for j in range(len(ws)):
            for k in results:results[k].update(extensions(b,j,k))
    return results

def longest_block(L,R):
    mat=[0]*(len(R)+1);k=0
    for a in L:
        nxt=[0]*(len(R)+1)
        for i,b in enumerate(R,1):
            if a==b:nxt[i]=mat[i-1]+1
        k=max(k,max(nxt));mat=nxt
    return k

class Projection:
    def __init__(self,Q):
        self.base=defaultdict(set)
        for row in Q:
            mask=tuple(i for i,x in enumerate(row)if x is not None)
            self.base[mask].add(row)
    @lru_cache(None)
    def project(self,from_mask,to_mask):
        return {tuple(q[i]for i in to_mask)for q in self.base[from_mask]}
    def agree(self,other):
        for j in self.base:
            for k in other.base:
                common=tuple(sorted(set(j)&set(k)))
                if not self.project(j,common).isdisjoint(other.project(k,common)):
                    return True
        return False

def lower(edges):
    # Independent-set complement DP. Largest-degree vertex, then separate
    # take/leave cases, on one connected component at a time.
    g=defaultdict(set)
    for a,b in edges:g[a].add(b);g[b].add(a)
    unseen=set(g);parts=[]
    while unseen:
        seed=min(unseen); v={seed}; front={seed}
        while front:
            near=set().union(*(g[x] for x in front))-v
            v|=near;front=near
        unseen-=v
        @lru_cache(None)
        def independent(w):
            if not w:return 0
            i=max(w,key=lambda x:(len(w&g[x]),x))
            left=independent(w-{i})
            take=1+independent(w-{i}-g[i])
            return max(left,take)
        parts.append((len(v),len(v)-independent(frozenset(v))))
    return sum(x[1]for x in parts), sorted(parts)

def graph(docs,older,C,frozen):
    want={named(c.face)for c in C.values()}
    tests={(i,j):k for i,j in combinations(C,2)
           if named(C[i].face)!=named(C[j].face) and (k:=longest_block(C[i].eva,C[j].eva))}
    print('within-row shared pairs',len(tests), 'max exact shared block length',max(tests.values()))
    K=max(tests.values())
    def collect(book):
        W=defaultdict(set)
        for ed,rows in book.items():
            for face,rr in side_rows(rows).items():
                if face not in want:continue
                for k,q in win(rr,K).items():W[face,k].update(q)
        return W
    basic=collect(docs)
    past=collect(older)
    def evaluations(W):
        @lru_cache(None)
        def proj(f,k,rev=False):
            q=W.get((f,k),())
            return Projection((x[::-1]for x in q)if rev else q)
        @lru_cache(None)
        def ok(f,g,k,reverse):
            X=proj(f,k)
            return X.agree(proj(g,k))or(reverse and X.agree(proj(g,k,True)))
        Es=[{(a,b)for (a,b),k in tests.items()if not ok(named(C[a].face),named(C[b].face),k,rev)}for rev in (False,True)]
        return Es,ok
    Es,ok=evaluations(basic)
    byZL=side_rows(docs['ZL'])
    strict={n for n,c in C.items() if n not in CROSS}
    direct={n for n in strict if C[n].direct and n not in SEEN}
    simple={n for n in direct if re.fullmatch('f[0-9]+[rv]',C[n].face)and
            {r.panel for r in byZL.get(C[n].face,())}=={C[n].face}and
            {r.genre for r in byZL.get(C[n].face,())} <= {'P0','Pt'}}
    for nm,S in [('all',set(C)),('clean',strict),('direct_unseen',direct),('simple',simple)]:
        nums=[]
        for E in Es:
            E2={q for q in E if set(q)<=S}
            nums.append((len(E2),lower(E2)))
        for mode,E in zip(('any','either'),Es):
            fset={tuple(e)for q in frozen[nm+'_'+mode]['components']for e in q['edges']}
            assert fset=={e for e in E if set(e)<=S}, (nm,mode)
        print('graph pool',nm,len(S), 'forward, either:',nums)
        o=nums[-1]
        assert (len(S),o[0],o[1][0])=={'all':(100,62,26),'clean':(93,51,22),'direct_unseen':(60,12,10),'simple':(29,2,2)}[nm]
    broad={k:basic.get(k,set())|past.get(k,set())for k in basic.keys()|past.keys()}
    Bs,ext=evaluations(broad)
    for nm,S in [('all',set(C)),('clean',strict),('direct_unseen',direct),('simple',simple)]:
        candidates=[{q for q in E if set(q)<=S}for E in Bs]
        print('with earlier witnesses',nm,[(len(e),lower(e))for e in candidates])
    for a,b in [(6,40),(42,52)]:
        f,g=named(C[a].face),named(C[b].face);k=tests[a,b]
        s=lambda x:(len(x[f,k]),len(x[g,k]))
        print('short contradiction',a,b,f,g,k, s(basic),s(broad),ok(f,g,k,True),ext(f,g,k,True))
    assert not(Bs[1]-Es[1])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('original',type=Path)
    ap.add_argument('transcription_root',type=Path)
    ap.add_argument('article_cache',type=Path)
    ap.add_argument('older_cache',type=Path)
    args=ap.parse_args()
    p=args.original
    hashes=pin(p/'SHA256SUMS',LOCK).decode().splitlines()
    for L in hashes:
        h,n=L.split(maxsplit=1)
        pin(p/n,h)
    files=json.loads((p/'SOURCES.json').read_text())
    data={}
    for fn,d in files.items():
        a=args.article_cache if fn.startswith('44og')else (args.older_cache if fn.endswith('.gz')else args.transcription_root)
        data[fn]=pin(a/fn,d['sha256'])
    print('manifest entries',len(hashes),'inputs',len(data),'all byte-exact')
    meta=json.loads(data['44ogdc.json'])['data']['attributes']
    print('distinct metadata title',meta['titles'][0]['title'])
    A,B,C=table(data['44og.htm'])
    print('A/B/C',len(A),len(B),len(C),'C four columns',C_LOCK, 'C flagged rows',sorted(CROSS))
    docs={k:trans(data[n])for k,n in [('ZL','ZL3b-n.txt'),('IT','calendar/IT2a-n.txt'),('RF','calendar/RF1b-er.txt')]}
    old=oldtrans(data['text16e6.evt.gz'])
    cont=left_and_right_sequences(C)
    for k,rows in docs.items():
        panels={r.panel for r in rows};side=side_rows(rows)
        miss=[(n,c.face)for n,c in C.items()if named(c.face) not in side]
        lc=literal_checks(rows,C);cond=matches(rows,C)
        print(k,'named exact opportunities',sum(c.face in panels for c in C.values()),
              'mapped',100-len(miss),'missing',miss,
              'strict split/join named/others/named unordered/book unordered',lc)
        print(k,'boundaryless one-unknown',len(cond[1][1]),len(cond[1][2]),
              '0-3 unknown expansion',len(cond[3][1]),len(cond[3][2]))
        print(k,'repeat exact written token length/site/longest cross-side clean length',repeat_mss(rows,cont))
        print(k,'loci with any substring bito/bity/pete',[(w,sum(w in r.text for r in rows))for w in ['bito','bity','pete']],
             'clean daiin',sum(th(r.text).count('daiin')for r in rows))
        assert len(cond[1][1])==len(cond[1][2])==len(cond[3][1])==0
    controls(docs,C)
    mapping(A,B,C)
    graph(docs,old,C,json.loads((p/'cover.json').read_text()))
    print('No inferred text meaning or composition process; photographs not recounted.')
if __name__=='__main__':main()
