"""Triggered decomposition after noting that one-symbol edge transitions dominated.
Preserve *both* edge glyphs at each slot; never change the proposed reading order or keys.
Within the same physical sheet and upper/lower lane, exchange words of the same edge class.
Does NOT additionally condition on exact ordinal or length. Report movement on each control.
"""
from score import *
def edge_template(rows,words,section):
    train,pick,_,edges,owner,meta=templates(rows,section,'position')
    parts=defaultdict(list);flat=[];check=[]
    for idx in pick:
        strip=rows[idx]
        for j,w in enumerate(words[idx]):
            k=(strip.sheet,int(j>=len(strip.a)),w[0],w[-1])
            parts[k].append(len(flat));flat.append(w);check.append(w[0]+w[-1])
    n=len(flat);assert n==meta['test_words']
    rng=np.random.default_rng(788036+ord(section))
    shifts=np.tile(np.arange(n,dtype=np.int16),(REPS+1,1))
    for group in parts.values():
        if len(group)==1:continue
        ix=np.array(group);shifts[1:,ix]=ix[np.argsort(rng.random((REPS,len(ix))),axis=1)]
    assert np.all(np.sort(shifts,axis=1)==shifts[0])
    label={a:i for i,a in enumerate(sorted(set(check)))}
    codes=np.array([label[a]for a in check])
    assert np.all(codes[shifts]==codes)
    meta.update(group_sizes=dict(sorted(Counter(map(len,parts.values())).items())),
          slot_movement=float((shifts[1:]!=shifts[0]).mean()),
          permutation_digest=hashlib.sha256(shifts.tobytes()).hexdigest())
    return train,pick,shifts,edges,owner,meta
if __name__=='__main__':
    rows,_=strips();check(rows)
    out={};orig=json.loads((D/'tests.json').read_text())
    for src,case,words in fixtures(rows):
        name=src+'_'+case
        out[name]={s:score(rows,words,edge_template(rows,words,s))for s in 'BS'}
        for s,q in out[name].items():
            assert abs(q['primary']['observed']-orig[name]['position'][s]['primary']['observed'])<1e-10
        print(name,[(s,round(z['primary']['excess'],5),z['primary']['p_lower'],z['primary']['p_upper'],round(z['moved'],4)) for s,z in out[name].items()],flush=True)
    dump(out,'endpoints.json')
