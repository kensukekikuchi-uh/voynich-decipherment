"""A standard-library-only proof checker, independent of the proposed prefix-search implementation.
Run: python verify_tree.py /path/to/ZL3b-n.txt, no corpus copies or language dependencies needed.
The alternate branch is a *specified one-character sensitivity input*, not an instruction to change ZL.
"""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import re,json,sys,itertools
if not __debug__:raise SystemExit('Do not disable Python assertions for the verifier')
D=Path(__file__).resolve().parent
abc=set('dseayqoirlnmfpktgch')
def extract(path,detail=False):
    buf=path.read_bytes()
    assert sha256(buf).hexdigest()=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
    records={}
    for line in buf.decode('latin-1').splitlines():
        if not line.startswith('<'):continue
        header=line[1:].partition('>')[0]
        if ',' not in header:
            t=dict(re.findall(r'\$(\w)=([^ >]+)',line))
            if {'Q','B'}<=set(t):records[header]=t['Q']+'/'+t['B']
    split={}
    for page,q in records.items():
        if int.from_bytes(sha256(q.encode()).digest(),'big')%5!=0:split[page]=q
    order=sorted(set(split.values()),key=lambda b:sha256(('R2-PFX/2026:'+b).encode()).digest())
    assert len(order)==37
    folds=json.loads((D/'r2_folds.json').read_text())
    for page,b in records.items():
        f='excluded' if page not in split else 'test' if b in order[:8]else 'validation'if b in order[8:16] else 'train'
        assert folds[page]['bifolium']==b and folds[page]['phase']==f
    out=[]
    for line in buf.decode('latin-1').splitlines():
        if not line.startswith('<'):continue
        hdr,sep,txt=line[1:].partition('>')
        p,_,tail=hdr.partition('.');loc,comma,klass=tail.partition(',')
        if not sep or p not in split or comma!=',' or len(klass)!=3 or klass[1]!='P':continue
        txt=txt.replace('<->','.').replace('<~>','.')
        txt=re.sub(r'<[^>]*>','',txt)
        cells=[t for t in txt.strip().split('.')if t]
        if len(cells)<4 or any(not (set(w)-{','}) or (set(w)-{','})-abc for w in cells):continue
        raw=''.join(cells[1:-1]).replace(',','')
        out.append((p,loc,raw,klass[1:],'.'.join(cells[1:-1])) if detail else (p,loc,raw))
    return out
def check(data,proof):
    # Pending prefixes are reached only after a sequence of *already forced* leaves.
    # Every distinct pending prefix requires at least one future leaf. If it cannot
    # be expanded, a proposed forced leaf is valid. Otherwise both cases must be present.
    cap=proof['cap']
    assert cap==23 and proof['depth_limit'] is None
    values=sorted(data,key=lambda x:(len(x),x))
    visited=[];sets=set()
    def state(prefixes,chosen):
        frontier=defaultdict(set);observed=Counter()
        for j,text in enumerate(values):
            tail=text
            while tail:
                u=tail[:1];tail=tail[1:]
                while u in prefixes:
                    if not tail:return j,frontier,observed
                    u+=tail[:1];tail=tail[1:]
                if u in chosen:
                    observed[u]+=1
                    continue
                frontier[u].add(tail[:1])
                break
        return None,frontier,observed
    def verify(node,prefixes,chosen):
        assert not (prefixes & chosen)
        tr,fr,c=state(prefixes,chosen)
        if tr is not None:
            assert node=={'truncated_index':tr}
            return
        assert set(c)==chosen
        cuts=set(fr)|chosen
        # A prefix-free frontier, disjoint from all fixed leaves.
        assert not (set(fr)&chosen)
        assert all(not any(w[:k] in cuts for k in range(1,len(w)))for w in cuts)
        assert all(any(w.startswith(p) for w in cuts)for p in prefixes)
        bound=len(cuts)
        if bound>cap:
            assert node=={'overflow':bound}
            return
        if not fr:
            assert set(node)=={'solution'}
            i=node['solution'];visited.append(i);solution=proof['solutions'][i]
            assert sorted(prefixes)==solution['internal'] and sorted(chosen)==solution['leaf']
            assert dict(c)==solution['observed'] and c.total()==solution['occurrences']
            assert len(c)==solution['types'] and max(map(len,c))==solution['longest']
            size=sum(map(len,values))
            assert size==solution['raw']==sum(len(k)*v for k,v in c.items())
            assert abs(solution['multi_fraction']-sum(len(k)*v for k,v in c.items() if len(k)>1)/size)<1e-12
            assert abs(solution['ratio_units_per_raw']-c.total()/size)<1e-12
            f=frozenset(chosen);assert f not in sets;sets.add(f)
            return
        if 'must'in node:
            assert set(node)=={'must','after'}
            must=set(node['must'])
            assert must and must<=set(fr)
            for w in must:
                # One occurrence ends here, or *each* distinct longer branch would
                # need at least one different leaf and exceed the capacity.
                assert '' in fr[w] or bound-1+len(fr[w])>cap
            verify(node['after'],prefixes,chosen|must)
        else:
            assert set(node)=={'choice','stop','extend'}
            w=node['choice'];assert w in fr
            verify(node['stop'],prefixes,chosen|{w})
            verify(node['extend'],prefixes|{w},chosen)
    verify(proof['proof'],set(),set())
    assert sorted(visited)==list(range(len(proof['solutions'])))
    return sets
def main(path):
    rows=extract(path);out={}
    assert len(rows)==1958
    for label in ('literal','variant','robust'):
        y=[]
        for pg,i,s in rows:
            if label=='robust' and ('g' in s or (pg,i)==('f68v2','2')):continue
            if label=='variant' and (pg,i)==('f68v2','2'):
                assert s.count('shckeey')==1
                s=s.replace('shckeey','shekeey')
            y.append(s)
        proof=json.loads((D/('tree_'+label+'.json')).read_text())
        dictionaries=check(y,proof)
        expected={frozenset(set(''.join(y)))}
        for a,b,c,d in itertools.product([0,1],repeat=4):
            if a and label=='literal':continue
            words=set(''.join(y))-{'c'}
            expected.add(frozenset(words|{'ch'}|{'c'+z+'h'*flag for z,flag in zip('ktpf',(a,b,c,d))}))
        assert expected==dictionaries
        solutions=proof['solutions']
        out[label]=dict(lines=len(y),raw=sum(map(len,y)),possible_observed_dictionaries=len(dictionaries),
          longest_possible=max(z['longest']for z in solutions),minimum_codeword_count=min(z['occurrences']for z in solutions),
          max_raw_fraction_in_long_codes=max(z['multi_fraction']for z in solutions))
    print(json.dumps(out,indent=2))
if __name__=='__main__':main(Path(sys.argv[1]) if len(sys.argv)>1 else D.parent/'ZL3b-n.txt')

