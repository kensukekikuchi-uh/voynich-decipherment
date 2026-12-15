"""Position-restricted transfer between the two divided circles; see PROTOCOL.md."""
from shared import *
from keys import audit,diagnostics
from itertools import product,permutations
from collections import Counter
from math import lcm
def av(x):return round(float(x),7)
ORDER=list(permutations(range(3)))
def code(p):return ''.join('HLR'[i] for i in p)
def matches(ref,tgt,p):
    per=[max(sim(w,tgt[j]) for w in ref[i]) for i,j in enumerate(p)]
    return dict(score=av(sum(per)),per=list(map(av,per)),exact=per.count(1))
def orientation(ref,tgt):
    x={code(p):matches(ref,tgt,p) for p in ORDER}
    for t in ['HLR','HRL']:
        x[t]['at_least_as_good']=sum(x[k]['score']>=x[t]['score'] for k in x)
    return x
def decoys(ref,tgt,candidates):
    # Preserve the ordered compact glyph lengths, excluding test loci. No scoring
    # optimization over real/decoy placement; reflection may only exchange quarters.
    def pools(pad):return [[(loc,w) for loc,w in candidates if abs(len(compact(w))-len(compact(t)))<=pad] for t in tgt]
    groups=pools(0);pad=0
    if not any(len(set(i for i,w in a))==3 for a in product(*groups)):groups=pools(1);pad=1
    scores={(i,w):max(sim(x,w) for x in words) for i,words in enumerate(ref) for _,w in candidates}
    scores.update({(i,w):max(sim(x,w) for x in words) for i,words in enumerate(ref) for w in tgt})
    scale=lcm(*(s.denominator for s in scores.values()))
    q={k:int(scale*s) for k,s in scores.items()}
    def vals(t):
        h,l,r=t
        return (q[0,h]+q[1,l]+q[2,r],q[0,h]+q[1,r]+q[2,l])
    actual=vals(tgt)
    cnt=[Counter(),Counter(),Counter()]
    for a in product(*groups):
        if len(set(i for i,w in a))!=3:continue
        s,t=vals([w for i,w in a])
        for k,n in enumerate([s,t,max(s,t)]):cnt[k][n]+=1
    def stat(z,c):
        count=sum(c.values());ge=sum(v for k,v in c.items() if k>=z)
        return dict(actual=av(z/scale),n=count,ge=ge,ge_share=av(ge/count),tied=c[z],max=av(max(c)/scale),
            mean=av(sum(k*v for k,v in c.items())/count/scale))
    return dict(pad=pad,pool_sizes=list(map(len,groups)),results={k:stat(z,c) for k,c,z in zip(
        ['nominal','reflected','best_of_two'],cnt,[*actual,max(actual)])})
def contrast(n,c,alts,unit):
    d=read(n,alts)
    scan=read(c,alts)['fRos']
    ref=d['f68v3']
    unitfn=compact if unit=='compact' else (lambda x:x)
    def words(data,loci):
        return tuple(unitfn(w) for i in loci for w in data[i]['words'] if valid(w))
    H=words(ref,[17,18,19]);l,r=words(ref,[16,15]);t=words(scan,[41,42,43])
    assert len(t)==3 and len(H)==11
    refdict={'first':(H[0],),'last':(H[-1],),'any':tuple(dict.fromkeys(H)),
             'joined':(''.join(H),),'joined_reverse_words':(''.join(reversed(H)),)}
    candidates=[]
    # Only standalone single-line single-token label loci, never pieces of split
    # labels, to avoid rewarding a gratuitous boundary. Punctuation [] alternatives
    # handled by the chosen variant, question marks / illegible forms excluded.
    for num,a in scan.items():
        if num in (41,42,43) or a['kind']!='L0' or a['lead']!='@' or len(a['words'])!=1:continue
        if scan.get(num+1,{}).get('lead') in ['+','/'] and scan[num+1]['kind']=='L0':continue
        w=a['words'][0]
        if valid(w):candidates.append((num,unitfn(w)))
    rec={shown(w):{p:[i for i,x in fol.items() if i not in masked for u in x['words'] if unitfn(u)==w]
           for p,fol,masked in [('f68v3',ref,range(15,20)),('fRos',scan,range(41,44))]}
           for w in (*H,l,r,*t)}
    sets={shown(w):(w,l,r) for w in H}
    sets.update({name:(refdict[name][0],l,r) for name in ['joined','joined_reverse_words']})
    trials=audit(sets,{'HLR':t,'HRL':(t[0],t[2],t[1])})
    probes={}
    for k,h in refdict.items():
        src=(h,(l,),(r,))
        probes[k]=dict(orientation=orientation(src,t),controls=decoys(src,t,candidates))
    return dict(corpus_reference=n,corpus_target=c,alt=alts,unit=unit,
        reference_half=[shown(w) for w in H],reference_quarters=[shown(l),shown(r)],foldout=[shown(w) for w in t],
        foldout_matched_pool='Single complete label per standalone @L0 locus',pool_size=len(candidates),recurrence=rec,
        probes=probes,keys=trials)
def run():
    coordinates=placa()[30]
    pairs=[('ZL3b-n.txt','ZL3b-n.txt',0),('ZL3b-n.txt','ZL3b-n.txt',-1),
          ('IT2a-n.txt','ZL3b-n.txt',0),('RF1b-e.txt','RF1b-e.txt',0),('RF1b-er.txt','RF1b-er.txt',0)]
    trials={}
    for (n,c,alt),unit in product(pairs,['raw','compact']):
        name=n[:-4]+('/last' if alt==-1 else '/first')+'/'+unit
        trials[name]=t=contrast(n,c,alt,unit)
        print(name,t['foldout'],t['probes']['any']['controls']['results']['nominal'],[k for k,x in t['keys'].items() if x['joint']],flush=True)
    # Historical positive control: preserve genuine BL affrica vs later Africa.
    # Normalize V/U for the comparator only; do not change experimental Latin names.
    control=orientation((('asia',),('europa',),('affrica',)),('asia','europa','africa'))
    assert control['HLR']['at_least_as_good']==1 and control['HLR']['exact']==2
    assert [k[0] for k in coordinates]==trials['ZL3b-n/first/raw']['foldout']
    save('inset.json',dict(labels_and_coords=coordinates,
        credit='Spatial annotation: Alessandro Placa (Uroboro), CC BY 4.0; underlying ZL3b; see README.',
        positive_control_real=control,positive_control_planted=diagnostics(),trials=trials))
if __name__=='__main__':run()
