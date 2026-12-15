#!/usr/bin/env python3
"""Direct replay of specified nulls. Python 3 standard library. See PLAN.md."""
from pathlib import Path
from hashlib import sha256
from collections import Counter, defaultdict
import json, os, re
root=Path(os.environ.get('VM_ROOT','..'))
checked={n:h for h,n in (line.split() for line in Path('LOCK').read_text().splitlines())}
assert sha256(Path('PLAN.md').read_bytes()).hexdigest()==checked['PLAN.md']
names=['ZL3b-n.txt','calendar/IT2a-n.txt','calendar/RF1b-er.txt','calendar/GC2a-n.txt','calendar/CD2a-n.txt']
outer={'f70v2':(2,20),'f70v1':(2,11),'f71r':(2,11),'f71v':(2,11),'f72r1':(2,11),'f72r2':(7,21),'f72r3':(2,13),'f72v3':(2,19),'f72v2':(2,19),'f72v1':(2,21),'f73r':(6,21),'f73v':(6,21)}
pred=[(page,n)for page,(b,e)in outer.items() for n in range(b,e+1)]
def load(fn):
    data=(root/fn).read_bytes()
    assert sha256(data).hexdigest()==checked[fn]
    out={}; meta={}
    for l in data.decode('ascii',errors='replace').splitlines():
        if not l or l.startswith('#'):continue
        mh=re.match(r'^<(f[^.>]+)>\s+<!(.*)>',l)
        if mh:
            page=mh[1]
            meta[page]=dict(re.findall(r'\$(.)=(\S+)',mh[2]))
            continue
        m=re.fullmatch(r'<(f[^.>]+)\.(\d+),.(..)>\s*(.*)',l)
        assert m and m[1]==page,l
        id=page,int(m[2])
        assert id not in out
        # Editorial metadata and paragraph signs have no alphabetic width.
        # Treat split/discontinuity as a boundary, not implicit concatenation.
        t=re.sub(r'<![^>]*>|<[%$]>|<@H=[23]>','',m[4]).replace('<->','.').replace('<~>','.')
        assert not re.search(r'[<>]',t),t
        out[id]=(m[3],t)
    return out,meta
def remove_nulls(s,q='q',d='d',y='y',o='o',*,allpos=False):
    if allpos:return ''.join(x for x in s if x not in (q,y,o))
    return s.removeprefix(q).removesuffix(y).replace(o,'')
def undo(source,clear,q,d,y,o): # independent mask on source coordinates
    marked={i:c for i,c in enumerate(source)if c==o or (i==0 and c==q) or (i==len(source)-1 and c==y)}
    it=iter(clear)
    z=''.join(marked[i] if i in marked else next(it) for i in range(len(source)))
    assert next(it,None) is None
    return z
def name(pg,n):return pg+'.'+str(n)
def compact(s):return re.sub(r'c[ktpf]h|ch|sh','B',s)
def counts(wds,code):
    q,d,y,o=code
    return {'n':len(wds),'start':sum(w.startswith(q)for w in wds),'end':sum(w.endswith(y)for w in wds),
        'both':sum(w.startswith(q) and w.endswith(y) for w in wds),'both_anywhere':sum(q in w and y in w for w in wds)}
def run(fn):
    rows,meta=load(fn); v=Path(fn).name[:2]
    eva=v in ('ZL','IT','RF')
    code={'GC':'489o','CD':'489O'}.get(v,'qdyo');q,d,y,o=code
    g=re.compile(r'[a-z]+' if eva else (r'[A-Z0-9]+' if v=='CD' else r'[a-zA-Z0-9]+'))
    lit=q+o+d+o+d+y
    cepu=q+o+('CEPU' if v=='CD' else 'cepu')+y
    # Calibrate marker values on f2r, irrespective of proposed f33v page.
    assert rows['f2r',3][1].startswith(q+o)
    assert q+o+y in rows['f2r',8][1].split('.')
    assert remove_nulls(lit,*code)==d+d and remove_nulls(o+d+y,*code)==d
    def ok(w):return bool(g.fullmatch(w))
    def words(s,mode=0):
        if mode==1:s=s.replace(',','.')
        if mode==2:s=s.replace(',','')
        return [w for w in s.split('.') if w]
    def strict(s,mode=0):return [w for w in words(s,mode)if ok(w)]
    def label(ids):
        obs={i:rows[i][1]for i in ids if i in rows and rows[i][0]=='Lz'}
        weak={i for i,t in obs.items()if not t or not ok(t.replace('.',''))}
        good={i:t.replace('.','') for i,t in obs.items()if i not in weak}
        tot=len(ids); missed=tot-len(obs)
        a=counts(list(good.values()),code)
        b=counts([w for t in obs.values()for w in strict(t)],code)
        c=counts([w for t in obs.values()for w in strict(t,1)],code)
        eff=missed+len(weak)+a['both_anywhere']
        return dict(slots=tot,missing=missed,uncertain=len(weak),firm_label=a,
                    hard_words=b,split_words=c,generous_upper=eff,
                    candidates=[name(*i)for i,w in good.items()if q in w and y in w],
                    all_visual_flags=[name(*i)for i,t in obs.items()if q in re.sub(r'@\d+;','?',t)])
    def tokens(ids,mode=0):
        return [(i,w) for i in ids for w in strict(rows[i][1],mode)]
    def named(ids,mode=0):
        a=tokens(ids,mode)
        result={'words':counts([w for i,w in a],code)}
        for s in [lit,cepu,o+d+y,q+o+('R' if v=='CD' else 'r')+y]:
            hits=[name(*i)for i,w in a if w==s]
            result[s]=[len(hits),hits[:4]]
        dd=[(name(*i),w)for i,w in a if remove_nulls(w,*code)==d+d]
        result['dd']=[len(dd),dd[:6]]
        result['wrapped_dd']=[h for h in dd if h[1].startswith(q) and h[1].endswith(y)][:20]
        return result
    def span(ids,rewritten):
        # No guessed signs: skip over ordinary spaces but retain all disruptions/alternatives as blockers.
        h=[]
        for i in ids:
            s=rows[i][1]
            if rewritten:s=re.sub('[.,]','',s)
            if lit in s:h.append(name(*i))
        return h
    def lengths(ids,wrapped=False):
        a=tokens(ids)
        if wrapped:a=[(i,w)for i,w in a if w.startswith(q) and w.endswith(y)]
        n0=sum(len(w) for i,w in a)
        bank=defaultdict(Counter);h={};cases={}
        for i,w in a:
            base=remove_nulls(w,*code)
            assert undo(w,base,*code)==w
            # Compact before null masking; erasure cannot create new letter groups.
            a0=compact(w)if eva else w
            col=remove_nulls(a0,*code)
            ext=remove_nulls(a0,*code,allpos=True)
            bank[base][w]+=1
            for key,u in [('characters',base),('benches',col),('anywhere',ext)]:
                h.setdefault(key,Counter())[len(u)]+=1
                if len(u)>3:cases.setdefault(key,[name(*i),w,u])
        def hdr(cnt):
            return dict(removed=n0-sum(l*m for l,m in cnt.items()),empty=cnt[0],
                    n13=sum(cnt[l]for l in (1,2,3)),above=sum(m for l,m in cnt.items()if l>3),hist={str(k):cnt[k]for k in sorted(cnt)})
        return dict(words=len(a),source_chars=n0,histograms={k:hdr(cnt)for k,cnt in h.items()},
              witnesses=cases,distinct_input=sum(len(b)for b in bank.values()),
              distinct_core=len(bank),multiform_cores=sum(len(b)>1 for b in bank.values()),
              common_collisions=[[b,len(bank[b]),bank[b].most_common(3)]for b in sorted(bank,key=lambda b:(-len(bank[b]),b)) if b and len(bank[b])>1][:3])
    f=[i for i in rows if i[0]=='f33v']
    z=[i for i in rows if rows[i][0]=='Lz' and i[0] in outer]
    circ=[i for i in rows if rows[i][0]=='Cc' and i[0] in outer]
    if v=='ZL':
        assert len(z)==299 and set(pred)<=set(z)
    def fsummary():
        return dict(nlines=len(f),groups={mode:named(f,t) for t,mode in enumerate(('hard','split','join'))},
            q_attestations=[[name(*i),w]for i,w in tokens(f,1)if q in w],
            q_rows=[name(*i)for i in f if q in re.sub(r'@\d+;','?',rows[i][1])],
            inner_literal=span(f,False),line_crossgaps=span(f,True))
    def choose(quire,illustration):
        return [i for i in rows if rows[i][0]=='P0' and meta[i[0]].get('Q')==quire and meta[i[0]].get('I')==illustration]
    s=choose('T','S');b=choose('M','B')
    return {'f33v':fsummary(),'book':named(rows),'book_inner_literal':span(rows,False),'book_line_crossgaps':span(rows,True)[:25],
            'zodiac':{ 'outer':label(pred), 'by_page':{pg:label([i for i in pred if i[0]==pg])for pg in outer},
                        'all_Lz':label(z),'all_Cc_words':named(circ),'all_Lz_words':named(z)},
            'lines_S_B':[len(s),len(b)],
            'limits':{k:{'all':lengths(ids),'both':lengths(ids,True)} for k,ids in [('T_S_P0',s),('M_B_P0',b),('f33v',f),('outer_Lz',[i for i in pred if i in z]),('book',rows)]},
            'code':code}
if __name__=='__main__':
    all_results={Path(fn).name[:2]:run(fn)for fn in names}
    print(json.dumps(all_results,ensure_ascii=False,indent=1,sort_keys=True))
