"""Exact finite image of the visible Table A, not a proposed phonological model."""
import collections, functools, itertools, json, re
from pathlib import Path
from recover import data, dump, sha

def solver(A,column):
    rules={a[column]:tuple(a['runes']) for a in A}
    assert len(rules)==29
    letters=set(''.join(r for rs in rules.values()for r in rs))
    vowel=set(''.join(r for g in 'aeio' for r in rules[g]))
    vowels_plus=vowel|set(rules['ee']+rules['ii'])
    def splits(w):
        for g in (w[:1],w[:2]if len(w)>1 else ''):
            if g and g in rules:
                yield g,rules[g]
    @functools.lru_cache(None)
    def gen(w):
        if not w:return frozenset({''})
        return frozenset(out+rest for g,dest in splits(w) for out in dest for rest in gen(w[len(g):]))
    def exact(ws,target):
        # Token boundaries on the source are respected. Destination spaces free.
        cur={0}
        for w in ws:
            cur={j+len(q)for j in cur for q in gen(w)if target.startswith(q,j)}
            if not cur:return False
        return len(target)in cur
    def exactfree(w,t):
        @functools.lru_cache(None)
        def solve(i,j):
            if i==len(w):return j==len(t)
            return any(t.startswith(r,j) and solve(i+len(g),j+len(r))for g,rr in splits(w[i:])for r in rr)
        return solve(0,0)
    def literal(ws,tar):
        # Either word order and either logical/internal rune order.
        ts=tar.split()
        space=any(all(t[::d]in gen(w)for w,t in zip(s,ts))for s in (ws,ws[::-1])for d in [1,-1]) if len(ws)==len(ts)else False
        independent=any(all(t in gen(w)or t[::-1]in gen(w)for w,t in zip(s,ts))for s in (ws,ws[::-1]))if len(ws)==len(ts)else False
        assembled=''.join(ts)
        strip=any(exact(s,assembled[::d])for s in (ws,ws[::-1])for d in [1,-1])
        free=any(exactfree(''.join(s),assembled[::d])for s in (ws,ws[::-1])for d in [1,-1])
        return space,independent,strip,free
    def bags(ws,tar,omit,collapse=False):
        def key(w):return ''.join(sorted(c for c in w if c not in omit))
        total=key(tar.replace(' ',''))
        if set(total)-letters:return False
        if collapse:
            w=''.join(ws)
            @functools.lru_cache(None)
            def solve(i,rem):
                if i==len(w):return not rem
                for g,dest in splits(w[i:]):
                    for r in dest:
                        new=rem
                        for c in key(r):
                            if c not in new:break
                            new=new.replace(c,'',1)
                        else:
                            if solve(i+len(g),new):return True
                return False
            return solve(0,total)
        candidates=[]
        for w in ws:
            rr=tuple(set(key(q) for q in gen(w)))
            if not rr:return False
            candidates.append(rr)
        @functools.lru_cache(None)
        def search(i,rem):
            if i==len(candidates):return not rem
            for x in candidates[i]:
                new=rem
                for c in x:
                    if c not in new:break
                    new=new.replace(c,'',1)
                else:
                    if search(i+1,new):return True
            return False
        return search(0,total)
    def assess(source,targets):
        ws=source.split()
        parse=all(gen(w)for w in ws)
        no_mixed=all(all(c==' 'or 0x10C00<=ord(c)<=0x10C4F for c in t)for t in targets)
        flags=[]
        for t in targets:
            missing=''.join(set(t)-letters-{' '})
            strict,independent,strip,free=literal(ws,t) if parse and not missing else (False,)*4
            bag=bags(ws,t,vowel)if parse and not missing else False
            bag2=bags(ws,t,vowels_plus)if parse and not missing else False
            bag3=bags(ws,t,vowels_plus,True)if parse and not missing else False
            assert not strict or (independent and strip)
            assert not (strip or independent) or bag
            assert not bag or bag2
            assert not bag2 or bag3
            assert not strip or free
            flags.append(dict(all_in_A=not missing,exact_words=strict,independent=independent,strip=strip,free=free,
                              bag=bag,bag2=bag2,bag3=bag3))
        ans={k:any(f[k]for f in flags)for k in flags[0]}
        absent=sorted(set(''.join(targets))-letters-{' '})
        ans.update(parsable=parse,no_mixed=no_mixed,
           absent=['U+%04X'%ord(x)for x in absent],missing_source=sorted({c for c in source if c!=' 'and c not in rules}))
        if parse:
            t=' '.join(sorted(gen(w))[0] for w in ws)
            for x in (t,t[::-1]):
                strict,ind,strip,free=literal(ws,x)
                assert strict and ind and strip and free and bags(ws,x,vowel)
        return ans
    def brute(w):
        if not w:return {''}
        # Independent binary boundaries by bitmask
        q=set()
        for m in range(1<<(len(w)-1)):
            p=[0]+[i+1 for i in range(len(w)-1)if m&(1<<i)]+[len(w)]
            cells=[rules.get(w[i:j],())for i,j in zip(p,p[1:])]
            q.update(''.join(out)for out in itertools.product(*cells))
        return q
    toy=[''.join(w)for n in [1,2,3,4]for w in itertools.product('chsftep',repeat=n)]
    for w in toy:
        assert set(gen(w))==brute(w)
    def encprobe(w):
        outputs=sorted(gen(w))
        return dict(images=len(outputs),out_digest=sha(dump(outputs)))
    return assess,encprobe,len(toy),gen
def summary(rows):
    sub={'all':rows,'clean':[a for a in rows if a['clean']], 'nolatin':[a for a in rows if a['clean'] and a['no_mixed']],
         'not_seen':[a for a in rows if a['clean'] and not a['seen']],
         'direct':[a for a in rows if a['direct'] and a['clean'] and a['no_mixed']]}
    ans={}
    for key,rr in sub.items():
        ans[key]={'n':len(rr), **{k:sum(r[k] for r in rr) for k in rows[0] if type(rows[0][k])==bool}}
    return ans
def main():
    A,B,Z=data();out={}
    for col in ['right','left']:
        assess,probe,nt,gen=solver(A,col)
        keys={b['left']:b['id']for b in B}
        assert len(keys)==100
        out[col]={'brute_sources':nt}
        for branch in ['B','C','glyph']:
            assessed=[]
            for x in B if branch=='B'else Z:
                n=x['id'];src=x['left']if branch=='B'else x['eva'if branch=='C'else 'glyph']
                trg=x['runes']if branch=='B'else [x['runes']]
                row=assess(src,trg)
                row.update(id=n,clean=branch=='B'or n not in {7,53,54,68,83,91,96},
                           seen=n in ({1,2,3}if branch=='B'else {1,2,3,81,82,83}),
                           direct=branch=='B'or x['adjoins_number'])
                if branch=='B':
                    row.update(probe(src))
                assessed.append(row)
            out[col][branch]=dict(rows=assessed,summary=summary(assessed))
            print(col,branch,summary(assessed)['all'])
            if branch=='B':
                print('B exact',[a['id']for a in assessed if a['strip']], 'tokens in C',sum(x['left'] in set(' '.join(z['eva']for z in Z).split())for x in B))
        # Verify inverse collisions against the entire table, without engaging manuscript content.
        assert gen('k')==gen('h') and gen('sh')&gen('l')
        assert gen('cf')&gen('ct')
        assert gen('daiin').isdisjoint({r[::-1]for r in B[0]['runes']})
    Path('mapping.json').write_text(dump(out),encoding='utf8')
if __name__=='__main__':main()
