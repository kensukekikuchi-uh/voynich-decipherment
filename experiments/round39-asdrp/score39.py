from rank39 import *
from fractions import Fraction
def calc(L,R,sel,filtering):
    # L is the public-order occurrence index; R pulls the local anonymized plate ID.
    visited=set()
    dp=[1]
    rows=[]
    for key,d in L.items():
        target=d['target']
        if not target:continue
        if d['leaf'] in visited and filtering!='all':continue
        visited.add(d['leaf'])
        n=len(d['xy'])
        dom=list(range(1,n+1))
        if filtering=='interior':
            dom=dom[1:-1]
            if len(dom)<2 or target not in dom:continue
        vote=sel[R[key]]
        choices=[i for i in dom if i in vote]
        w=[d['xy'][j][2]-d['xy'][j][0] if filtering=='width' else 1 for j in range(n)]
        a=sum(w[i-1]for i in choices)
        b=sum(w[i-1]for i in dom)
        # multiply by factor b-a + a*x
        dp=[u*(b-a)+v*a for u,v in zip(dp+[0],[0]+dp)]
        rows.append(dict(id=R[key],key=key,n=n,available=dom,selected=choices,
                         truth=target,hits=int(target in choices),outcomes=[a,b]))
    t=sum(z['hits'] for z in rows)
    tail=Fraction(sum(dp[t:]),sum(dp))
    return dict(count=len(rows),targets=t,rows_with_candidate=sum(bool(x['selected']) for x in rows),
      opportunity_slots=sum(len(z['available'])for z in rows),
      favorable=sum(dp[t:]),total=sum(dp),upper_tail=str(tail),fraction=float(tail),distribution=dp,rows=rows)
def main():
    L=json.loads((H/'rows.json').read_text())
    P=json.loads((H/'plates.json').read_text())
    R={loc:str(j).zfill(2) for j,loc in enumerate(sum([p['rows'] for p in P],[]),1)}
    V=json.loads((H/'votes.json').read_text())
    out={}
    for mode in ('confirmed','any_including_uncertain'):
        readings={}
        for loc,i in R.items():
            cl=[set(x['clear'].get(i,[])) for x in V.values()]
            q=[set(x['question'].get(i,[])) for x in V.values()]
            vids=set.intersection(*cl) if mode=='confirmed' else set.union(*cl,*q)
            readings[i]={int(v[1:]) for v in vids}
            assert all(1<=j<=len(L[loc]['xy']) for j in readings[i])
        out[mode]={k:calc(L,R,readings,k) for k in ('primary','width','interior','all')}
    return out
if __name__=='__main__':print(json.dumps(main(),indent=1))
