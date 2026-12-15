"""Post-run sensitivity: match only original anchors; separately borrow ZL coordinates for RF."""
import itertools,json
from pathlib import Path
from hashlib import sha256
from collections import Counter
from check import HOME,read,paragraphs,key,counts,summary,ABC,combine,rank3

def main():
    src=json.loads((HOME/'sources.json').read_text())
    cp={}
    for nm in ('ZL3b','IT2a','RF1b-e'):
        raw=(HOME.parent/src[nm]['path']).read_bytes()
        assert sha256(raw).hexdigest()==src[nm]['sha256']
        cp[nm]=read(raw.decode())[0]
    aps={nm:paragraphs(q,'keep')[0] for nm,q in cp.items()}
    lookup={a.id:a for a in cp['RF1b-e']}
    borrowed=[]
    for g in aps['ZL3b']:
        ids=key(g)
        if all(i in lookup and lookup[i].typ==l.typ for i,l in zip(ids,g)):
            borrowed.append([lookup[i] for i in ids])
    aps['RF1b-e_on_ZL']=borrowed
    allstats={}
    for mode in ('bare','narrow','broad','broade'):
        tabs={nm:counts(ps,'eva',False,mode) for nm,ps in aps.items()}
        defs={'independent_anchor_ZL_IT':('ZL3b','IT2a'), 'using_borrowed_RF':('ZL3b','IT2a','RF1b-e_on_ZL')}
        out={}
        for k,names in defs.items():
            m=set.intersection(*(set(tabs[n]) for n in names))
            rt=Counter()
            eq=[]; held_eq=[]
            for pos in m:
                arr=[tabs[n][pos] for n in names]
                residues=tuple(x[0]%3 for x in arr)
                rt[residues]+=1
                if len(set(residues))==1:
                    eq.append(arr[0][0])
                    if arr[0][1]=='held':held_eq.append(arr[0][0])
            out[k]={'matches':len(m),'agreement':summary(eq),'held_agreement':summary(held_eq),
                    'joint_count':{''.join(map(str,k)):v for k,v in sorted(rt.items())}}
        allstats[mode]={'all':{k:summary(t[0] for t in v.values()) for k,v in tabs.items()},'shared':out}
    print(json.dumps({'RF_borrowed_candidates':len(borrowed),'result':allstats},indent=2))

if __name__=='__main__':
    main()
