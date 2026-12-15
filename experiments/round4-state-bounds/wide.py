"""One specified physical restriction and an explanatory motif count. No box matching here."""
from streams import *
from random import Random
from collections import defaultdict
import gzip
def code(w,g):
    return re.sub('^qo(?=[a-z])','Q',w).replace('ch','C').replace('sh','S') if g else w
def windows(rows):
    return [a[-2:]+b[:1]for r in rows for a,b in zip(r,r[1:])if len(a)>=2]
def select(v,n,j):
    ids=Random(910332+100*j+5).sample(range(len(v)),n)
    return [v[k]for k in ids]
def mass(z,n):return sum(k for w,k in Counter(z).most_common(n))
def sets():
    raw=gzip.decompress((ROOT/'round3-physical-edges'/'slots.json.gz').read_bytes())
    assert sha(raw)=='2d7b9f35b7c5e82ae1066b9c9ffa70dbd49fe747df498599b4cc68a14dc2aa7b'
    q=json.loads(raw)
    d={ (l.page,l.no):l for l in read('ZL')}
    out=defaultdict(list);n=0
    for r in q['slots']:
        if r[7]!='wide':continue
        n+=1
        p,i,k=r[3:6];l=d[p,i]
        assert l.marks[k-1]=='.'
        a,b=l.words[k-1:k+1]
        assert a and b and len(a)==r[6]+1
        assert (len(code(a,True))>=2)==(len(a)>=2)
        if len(a)<2:continue
        v=(p,i,k,a,b)
        out['all'].append(v);out[l.block].append(v)
        if r[13]:out['strong'].append(v)
        if r[10]and r[12]:out['exact_and_whole'].append(v)
    assert n==999 and len(set(out['all']))==994
    return out
def study():
    out={};d=sets()
    for key,rows in d.items():
        n=len(rows);observed={}
        for mode in (True,False):
            z=[code(x,mode)[-2:]+code(y,mode)[:1]for p,i,k,x,y in rows]
            observed['grouped'if mode else 'raw']=mass(z,10)
        out[key]=dict(n=n,top10=observed,reference_top20={},ids_sha=sha(','.join(f'{p}.{i}.{k}'for p,i,k,x,y in rows).encode()))
    for tag in ('F001','F292','F167','PPEA-F','PPEA-L','French','udante','ittb'):
        v=windows(latin(tag)if tag in('ittb','udante')else refs(tag)[0])
        for key,g in out.items():
            g['reference_top20'][tag]=[mass(select(v,g['n'],j),20) for j in range(12)]
    for key,g in out.items():
        w=[i for scores in g['reference_top20'].values()for i in scores];g['range']=[min(w),max(w)]
        print(key,g['n'],g['top10'],g['range'],flush=True)
    example={}
    for region in ('M','T'):
        sample=select(windows(groups('ZL',True)[region]),3000,0)
        example[region]=dict(motif_dy_Q=sample.count('dyQ'),mass10=mass(sample,10))
        old=json.loads((HERE/'tables.json').read_text())
        assert example[region]['mass10']==old['primary_and_sensitivity']['01'][region]['top10']
    print('Example main sample',example)
    put(dict(physical=out,explanation=example),'wide.json')
if __name__=='__main__':study()
