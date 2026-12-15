"""Cross-check the enumerators on small artificial inputs, not plaintext evidence."""
import itertools as it
import json
import study as s

def exhaustive_traces(panel, n):
    # Enumerate every physical rotation and order, select any initial position.
    for order in it.permutations(panel):
        for blocks in it.product(*order):
            for rots in it.product(*[range(len(row)) for row in blocks]):
                seq=tuple(it.chain.from_iterable(row[i:]+row[:i] for row,i in zip(blocks,rots)))
                for start in range(len(blocks[0])):
                    if start+n<=len(seq):yield seq[start:start+n]

def compare_fish():
    cases=0
    for panel in [((('a','a','b'),('a','?')), (('a','b','c'),), (('b','b'),)),
                  ((('a','b','b'),), (('?','c','a'),), (('b','a','?'),))]:
        for pattern in ['ST.ST','S.TSD','ST.DMST.D','STDSTD','STD.STD']:
            for generous in [False,True]:
                candidate=set()
                for w in exhaustive_traces(panel,len(pattern)):
                    d={}; ok=True
                    for v,t in zip(pattern,w):
                        if v=='.':continue
                        if t=='?' and generous:continue
                        if t=='?' or d.setdefault(v,t)!=t:ok=False;break
                    if ok:candidate.add(tuple(d.get(c,'?') for c in 'STD'))
                assert s.fish(panel,pattern,generous,True)==candidate
                cases+=1
    return cases

def brute_cross(L,R):
    # Two unrelated filler characters, with two prescribed, disjoint matching
    # runs. Concatenate explicit independent rotations. One unknown only, on R.
    def set_all(panel,n):
        out=set()
        for i,A in enumerate(panel):
            for j,B in enumerate(panel):
                if i==j:continue
                a=A[0];b=B[0]
                for t in range(n+1):
                    ca={(a+a)[p:p+t] for p in range(len(a))}
                    cb={(b+b)[p:p+n-t] for p in range(len(b))}
                    out.update(x+y for x,y in it.product(ca,cb))
        return out
    actual=s.unspaced(L,R,'water')
    def matches(n):
        a=set_all(L,n)
        b=set_all(R,n)
        hits=a&b
        for v in b:
            if '?' in v:hits.update({v.replace('?',u) for u in 'edytosax'}&a)
        return hits
    count={i:len(xs) for i in range(17,23) if (xs:=matches(i))}
    assert count==dict(actual['common_count']),(count,actual)
    assert actual['any_order_crossing']==max(count)
    assert 'edyoteoteyoteteos' in actual['survivors']
    return count
def check_results():
    raw=json.loads((s.H/'results.json').read_text())
    for name,x in raw.items():
        if '.txt' not in name:continue
        z=name.startswith('Z')
        v=x['both'];p=v['parallel']
        for key in ('water','air','fire'):
            t=p[key]
            assert t['physical']['min_required_run']>t['longest_generous_unbroken']
            assert t['all_rings_upper']<t['needs']
        assert v['unordered']['bag_bound']==(8 if z else 6)
        assert not v['unordered']['in3_plus_one_pair']
        assert not any(sum(v['fish'][k][1].values()) for k in ('full','both_pairs_no_other_de'))
        assert not any(sum(w[1].values()) for w in v['probe']['stars']['gap7_24'].values())
        assert not any(v['probe']['crosscheck']['placements']['sc'].values())
        assert p['water']['unspaced_one_char_wild']['survivors']==(['edyoteoteyoteteos'] if z else [])
        assert not p['air']['unspaced_one_char_wild']['survivors']
        if z:
            w=v['probe']['crosscheck']['fire']
            assert not any(w['unbroken_suffix_count'].values()) and not w['possible']
    for k in ('full','both_pairs_no_other_de'):
        assert not sum(raw['pelling'][k][1].values())
if __name__=='__main__':
    print('brute circular blocks',compare_fish())
    for last in ('edyo','ed?o'):
        left=[['x'*43+'edyoteo'],['teyoteteos'+'x'*40]]
        right=[['a'*41+last+'teote'],['yoteteos'+'a'*42]]
        print('brute independent crossings',brute_cross(left,right))
    check_results()
    print('result invariants OK')

