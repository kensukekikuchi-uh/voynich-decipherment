"""Fast stdlib independent recomputation of reported mask burdens & section transfer.
Checks every saved winning null set on ZL, not optimality. C++ exhaustive rerun for latter.
"""
from pathlib import Path
import collections,math,json,re,sys,hashlib
D=Path(__file__).resolve().parent
V=D.parent/'round2-variable'
if not V.exists():V=D.parent/'pfx'
sys.path.insert(0,str(V))
from verify_atoms import extract,load
if not __debug__:raise SystemExit("Assertions required")
def partition(rows,path):
    meta={}
    for line in path.read_text('latin-1').splitlines():
        m=re.match('<([^>,.]+)>',line)
        if not m:continue
        z=dict(re.findall(r'\$(\w)=([^ >]+)',line))
        if z.get('I')=='H'and 'A'<=z['Q']<='H':meta[m[1]]='herbal'
        elif z.get('I')=='B'and z['Q']=='M':meta[m[1]]='bathing'
        elif z.get('I')=='S'and z['Q']=='T':meta[m[1]]='stars'
    return {k:[s for p,i,s in rows if meta.get(p)==k]for k in ('herbal','bathing','stars')}
def measure(lines,mask,z):
    kept=0;left=collections.Counter();pairs=collections.Counter()
    for s in lines:
        row=[x for x in s if x not in mask];kept+=len(row)
        for a,b in zip(row,row[1:]):left[a]+=1;pairs[a,b]+=1
    n=pairs.total()
    h=-sum(m*math.log2(m/left[a])for (a,b),m in pairs.items())/n
    if 'kept'in z:assert z['kept']==kept
    assert z['pairs']==n and z['dropped']==sum(map(len,lines))-kept and abs(z['H']-h)<1e-10
    assert z['mask']==list(mask)
    return h
def parse(text,internal):
    words=[];buf=''
    for ch in text:
        buf+=ch
        if buf not in internal:words.append(buf);buf=''
    assert not buf
    return words
def main(path):
    data=json.loads((D/'fixed.json').read_text());three=json.loads((D/'three.json').read_text())
    rows=extract(path,detail=True)
    groups=partition(load(rows,'raw','literal'),path)
    strict=partition(load(rows,'strict_p0','literal'),path)
    proof=json.loads((V/'tree_literal.json').read_text())['solutions']
    sums=collections.Counter();out={}
    for name,result in data.items():
        if name=='strict_p0':original=strict
        else:
            symbols=proof[int(name[3:])]['internal']
            assert symbols==result['internal']
            original={sec:[parse(s,symbols)for s in x]for sec,x in groups.items()}
        for sec,x in original.items():
            record=result['scans'][sec];alphabet=sorted(set().union(*map(set,x)))
            assert alphabet==record['symbols'] and record['enumerated']==2**len(alphabet)
            assert len(x)==record['lines'] and sum(map(len,x))==record['positions']
            sums[sec]+=record['enumerated']
            for limit,z in record['best'].items():
                assert z['dropped']<=z['ceiling']
                measure(x,z['mask'],z)
                q=result['transfer'][sec][limit]
                measure(x,result['scans']['herbal']['best'][limit]['mask'],q)
            measure(x,record['best']['any']['mask'],result['oracle'][sec])
            trial=three['manuscript'][name]
            assert len(trial['herbal']['mask'])==3
            measure(x,trial['herbal']['mask'],trial[sec])
    for sec in groups:
        out[sec]=dict(rows=len(groups[sec]),raw=sum(map(len,groups[sec])),mask_instances=sums[sec],
            best_transferred=max(a['H']for t in data.values()for a in t['transfer'][sec].values()),
            best_section_specific=max(t['oracle'][sec]['H']for t in data.values()),
            best_three_transferred=max(t[sec]['H']for t in three['manuscript'].values()))
    out['mask_instances']=sums.total()
    print(json.dumps(out,indent=2))
if __name__=='__main__':main(Path(sys.argv[1])if len(sys.argv)>1 else D.parent/'ZL3b-n.txt')
