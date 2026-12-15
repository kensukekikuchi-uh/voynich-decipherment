"""Check locked script against author releases, not an unknown proper plaintext."""
from project import *
from cut import *
from native import CODES
import bisect,unicodedata as un,random,itertools,collections,functools
def normalize(raw):
    return ['.'.join(CODES[c] for c in un.normalize('NFKC',w) if un.category(c)!='Mn') for w in re.sub('[.۔]','',raw).split()]
def read_blind(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()=='13ec7a5944a3c518f44286bb6a5ab7978adf90a55518a9d93d9819c4d9c255b5'
    raw=[v.split('\t')[1] for v in path.read_text().splitlines()]
    assert normalize(raw[4])[-3:]==normalize(raw[5])
    assert len(raw)==6 and len(normalize(raw[4]))==13
    return [normalize(t) for t in raw[:4]]+[normalize(raw[4])[:-3],normalize(raw[5])]
def enc(s):return bytes(255 if x=='?' else int(x) for x in s.split('.'))
def rowseq(groups):return [b''.join(map(enc,r)) for r in groups]
def actual(groups):
    # 5th long row split using the first printed sentence period.
    return rowseq(groups)
def windows(b,k=6):
    return [b[i:i+k] for i in range(len(b)-k+1)]
def validset(b,k=6):return {w for w in windows(b,k) if 255 not in w}
def collect(a,b):
    found=[]
    for i in range(len(a)):
        for j in range(len(b)):
            if i>0 and j>0 and a[i-1]==b[j-1] and a[i-1]!=255: continue
            k=0
            while i+k<len(a) and j+k<len(b) and a[i+k]==b[j+k] and a[i+k]!=255:k+=1
            if k>=1:found.append([k,i+1,j+1,'.'.join(map(str,a[i:i+k]))])
    return sorted(found,key=lambda v:(-v[0],v[1],v[2]))
def run(dec,groups):
    target=actual(groups);y=b''.join(target);ws=[enc(w) for g in groups for w in g]
    all_grams=[windows(row) for row in dec]
    reference=[validset(z) for z in target]
    table=[[sum(w in e for w in query) for e in reference] for query in all_grams]
    orders=[sum(table[i][j] for i,j in enumerate(order)) for order in itertools.permutations(range(5))]
    pair=collect
    def pieces():
        for i,row in enumerate(dec):
            found=collect(row,y)
            yield {'source_count':len(row),'target_count':len(target[i]),'source_6':len(all_grams[i]),'matches_6':sum(w in validset(y) for w in all_grams[i]),'unverified_6':sum(255 in w for w in all_grams[i]),'matches_to_row':sum(w in reference[i] for w in all_grams[i]),'exact':row==target[i] and 255 not in row,
                   'longest':found[0][0] if found else 0, 'maximal_runs_ge_6':[m for m in found if m[0]>=6]}
    fs=[w for s in all_grams for w in s]
    def count(z):
        valid=validset(z)
        return sum(w in valid for w in fs)
    def null(mode):
        rng=random.Random(18404417)
        observed=count(y)
        sim=[]
        for _ in range(9999):
            a=list(y) if mode=='ranks' else list(ws)
            rng.shuffle(a)
            sim.append(count(bytes(a) if mode=='ranks' else b''.join(a)))
        exceed=sum(x>=observed for x in sim)
        return {'n':len(sim),'mean':sum(sim)/len(sim),'max':max(sim),'at_or_above':exceed,'plus1':(1+exceed)/10000,'times4':min(1,(1+exceed)*4/10000)}
    return {'all_exact':b''.join(dec)==y and 255 not in y,'source_n':sum(map(len,dec)),'target_n':len(y),'within_line':list(pieces()),'source_6':len(fs),'unverified_6':sum(255 in w for w in fs),'matches_6':count(y),'hit_matrix':table,'order':{'max':max(orders),'observed':orders[0],'at_or_better':sum(a>=orders[0] for a in orders),'ties':sum(a==orders[0] for a in orders),'orders':len(orders)},'nulls':{m:null(m) for m in ['ranks','words']}}
def score(locked,labels):
    result={}
    for key,rows in locked.items():
        dec=rowseq([r['fields'] for r in rows]);fields=[r['fields'] for r in rows]
        result[key]={label:run(dec,t) for label,t in labels.items()}
        result[key]['pipeline_only']=run(dec,fields)
    return result
def main():
    root=Path(sys.argv[1])
    for line in (HERE/'PRIOR.sha256').read_text().splitlines():
        digest,name=line.split()
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest
    data=project(root,'--fetch' in sys.argv)
    assert data==json.loads((HERE/'locked.json').read_text())
    labels=json.loads((HERE/'targets.json').read_text())
    assert labels['rechecked'][1][:5]+labels['rechecked'][1][6:]==labels['blind_initial'][1]
    for i in (0,2,3,4,5):assert labels['blind_initial'][i]==labels['rechecked'][i]
    print(json.dumps(score(data,labels),indent=1,sort_keys=True))
if __name__=='__main__':main()
