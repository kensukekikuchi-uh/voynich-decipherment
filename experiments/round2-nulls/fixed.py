"""Fixed whole-type nulls. No symbol-to-language value is fitted in this test."""
from pathlib import Path
import sys,math,collections as C,itertools,json,subprocess,random,hashlib
D=Path(__file__).resolve().parent
V=D.parent/'round2-variable'
if not V.exists():V=D.parent/'pfx'
sys.path.insert(0,str(V))
from image_units import take,modes,decode,sha,write,ALPH
from attack import control_text
from entropy import reference
assert sha(D/'prereg.txt')=='9107433efa62ea71acea3a19c898558745b100338f801185089a98405be41399'
LIMITS=['none','05','10','20','third','any']
def plain_metric(lines,remove):
    pair=C.Counter();left=C.Counter();lens=[]
    for s in lines:
        y=[u for u in s if u not in remove];lens.append(len(y))
        left.update(y[:-1]);pair.update(zip(y,y[1:]))
    m=pair.total()
    h=-math.fsum(v*math.log2(v/left[a]) for (a,b),v in pair.items())/m if m else None
    return dict(kept=sum(lens),pairs=m,H=h,lengths=lens)
def enumerate_masks(lines):
    abc=sorted(set(itertools.chain.from_iterable(lines)))
    assert 1<=len(abc)<=23
    ix={u:chr(97+j)for j,u in enumerate(abc)}
    data=str(len(abc))+'\n'+'\n'.join(''.join(ix[u]for u in row)for row in lines)+'\n'
    result=subprocess.check_output([str(D/'nulls')],input=data.encode()).decode().splitlines()
    n,k,cnt,empty=map(int,result[0].split())
    assert n==sum(map(len,lines)) and k==len(abc) and cnt==(1<<k)
    best={}
    for name,row in zip(LIMITS,result[1:]):
        ceiling,lost,mask,pairs,h=row.split()
        subset=[a for j,a in enumerate(abc)if int(mask)>>j&1]
        m=plain_metric(lines,set(subset))
        assert m['kept']==n-int(lost) and m['pairs']==int(pairs) and abs(m['H']-float(h))<1e-9
        best[name]=dict(ceiling=int(ceiling),dropped=int(lost),mask=subset,H=m['H'],pairs=m['pairs'])
    assert len(best)==6
    return dict(symbols=abc,positions=n,lines=len(lines),enumerated=cnt,no_pair=empty,best=best)
def qa():
    rng=random.Random(82928)
    for j in range(40):
        k=1+j%8;seq=[rng.choices('abcdefgh'[:k],k=rng.randrange(3,20))for i in range(rng.randrange(1,11))]
        result=enumerate_masks(seq);alphabet=result['symbols']
        candidates=[]
        for n in range(len(alphabet)+1):
            for r in itertools.combinations(alphabet,n):
                q=plain_metric(seq,set(r))
                if q['pairs']:candidates.append((result['positions']-q['kept'],q['H']))
        for z in result['best'].values():
            assert abs(z['H']-max(h for cost,h in candidates if cost<=z['ceiling']))<1e-9
        assert result['no_pair']==result['enumerated']-len(candidates)
def category_map():
    import re
    tags={}
    for line in Path('ZL3b-n.txt').read_text('latin-1').splitlines():
        m=re.match(r'^<([^>,.]+)>',line)
        if not m:continue
        z=dict(re.findall(r'\$(\w)=([^ >]+)',line));i=z.get('I','?');q=z['Q']
        if i=='H'and q in 'ABCDEFGH':tags[m[1]]='herbal'
        if i=='B'and q=='M':tags[m[1]]='bathing'
        if i=='S'and q=='T':tags[m[1]]='stars'
    return tags
TAGS=category_map()
def split(rows):
    return {phase:[r for r in rows if TAGS.get(r.page)==phase]for phase in ('herbal','bathing','stars')}
def observations():
    rows=take()
    proof=json.loads((V/'tree_literal.json').read_text())
    for j,s in enumerate(proof['solutions']):
        inside=set(s['internal'])
        yield f'raw{j}',dict(internal=sorted(inside)),{z:[decode(r.raw,inside)for r in rr]for z,rr in split(rows).items()}
    yield 'strict_p0',{}, {z:[list(r.raw)for r in rr]for z,rr in split(modes(rows)['strict_p0']).items()}
def material(lines,remove,ref=True):
    n=sum(map(len,lines));z=plain_metric(lines,set(remove));lens=z.pop('lengths')
    assert z['pairs']>0 and z['pairs']==sum(max(0,x-1) for x in lens)
    if ref:
        # A fully deleted line contributes no pairs. Preserve nonempty order including singleton lines.
        ins=tuple(x for x in lens if x)
        v=reference(ins)
        z.update(reference_low=min(q['min']for q in v.values()),reference_high=max(q['max']for q in v.values()),
                 reference=v)
    z.update(mask=remove,dropped=n-z['kept'],fraction=1-z['kept']/n,empty_lines=lens.count(0))
    return z
def explore(data):
    scans={};fit={};worst={}
    for section,lines in data.items():
        scans[section]=enumerate_masks(lines)
        fit[section]={k:material(lines,z['mask'])for k,z in scans['herbal']['best'].items()}
        worst[section]=material(lines,scans[section]['best']['any']['mask'])
    return dict(scans=scans,transfer=fit,oracle=worst)
def display(name,z):
    print(name,';'.join(f"{s}: {v['none']['H']:.5f}->{v['any']['H']:.5f} {v['any']['fraction']:.1%} vs {z['oracle'][s]['H']:.5f}"for s,v in z['transfer'].items()),z['transfer']['herbal']['any']['mask'],flush=True)
if __name__=='__main__':
    qa();out={}
    for name,info,data in observations():
        z=explore(data);z.update(info);display(name,z)
        out[name]=z;write(D/'fixed.json',out)
        reference.cache_clear()
