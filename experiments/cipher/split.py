"""Assay stability across disjoint training bifolia, with no holdout fit."""
from conditional import *
from time import time
def stable(rows,lang,truth=None):
    train=phase(rows,'train');test=phase(rows,'test')
    groups=sorted(set(D[pg]['bifolium'] for pg,i,t,w in train),key=lambda x:hashlib.sha256(('stability:'+x).encode()).hexdigest())
    halves=[groups[::2],groups[1::2]]
    out=[];lexes=[]
    for idx,gs in enumerate(halves):
        half=[r for r in train if D[r[0]]['bifolium'] in gs]
        mix=half+test
        res,key=attack_many(mix,lang,'learned',truth=truth,runs=6,steps=75000,seed=75841+idx,reg=1.04,shuffled=False,reps=49)
        slots,(g,names)=infer(half);keys=key['state_keys']
        perm=''.join(keys[ST[k]][name] for k,name in zip(g,names))
        lexes.append({w:''.join(perm[i] for i in ids) for w,ids in slots.items()})
        out.append(dict(training_bifolia=gs,stats=res))
    both=C.Counter(w for pg,i,t,ws in test for w in ws if w in lexes[0] and w in lexes[1])
    equal=sum(n for w,n in both.items() if lexes[0][w]==lexes[1][w])
    return dict(half=out,mutually_decodable=sum(both.values()),same_word_reading=equal,agreement=equal/sum(both.values()))
if __name__=='__main__':
    import sys
    lang=sys.argv[1];obs=list(read());enc,truth,_=encrypted(obs,lang,45619 if lang=='la' else 63292)
    r={}
    for case,rows,gold in [('positive',enc,truth),('manuscript',obs,None)]:
        r[case]=stable(rows,lang,gold)
        print(lang,case,r[case],flush=True)
        write('split_'+lang+'.json',r)

