"""Independent window construction, rank capacity, and second stronger known-key validation."""
from streams import *
from math import fsum,log2
from collections import defaultdict
from itertools import accumulate
from bisect import bisect_left
from random import Random
def load(p):return json.loads((HERE/(p+'.json')).read_text())
def rnd(z):return round(float(z),9)
def alloc(data):
    q=defaultdict(list)
    for k,ct in data.items():q[k[0]].append(ct)
    return fsum(v*log2(t/v)for row in q.values()for t in (sum(row),)for v in row)/sum(data.values())
def hstate(a,b):
    return (a*log2((a+b)/a) if a else 0)+(b*log2((a+b)/b) if b else 0)
def stats(seq):
    # Direct conditional entropies: represent counts by disjoint first-sign bins.
    allwords=Counter(q for s,q in seq);tot=len(seq)
    h=alloc(Counter({(w[0],w[1:]):v for w,v in allwords.items()}))
    hs=alloc(Counter(((s,w[0]),w[1:]) for s,w in seq))
    starts=[Counter(w[0]for s,w in seq if s==k)for k in(0,1)]
    a,b=[sorted(c.values(),reverse=True)+[0]*(len(set(starts[0])|set(starts[1]))-len(c))for c in starts]
    bound=hs+fsum(hstate(i,j)for i,j in zip(a,b))/tot
    return h,hs,bound,Counter(allwords.values())
def faststats(seq):
    allwords=Counter(w for s,w in seq)
    # direct identity via counts; avoid nested per-key summation in long rows
    n=Counter()
    for w,v in allwords.items():n[w[0]]+=v
    h=fsum(v*log2(n[w[0]]/v)for w,v in allwords.items())/len(seq)
    return h,Counter(allwords.values())
def cdf(hist):
    return list(accumulate([k for k,v in sorted(hist.items(),reverse=True)for _ in range(v)]))
def compare(x,y):
    assert x[-1]==y[-1]
    # If d positions change, mass of a top-r set can fall by at most d.
    out=[];lb=1
    for a,b in ((x,y),(y,x)):
        excess=0;where=0
        for r,m in enumerate(a,1):
            need=bisect_left(b,m)+1
            lb=max(lb,(need+r-1)//r)
            z=m-b[min(len(b),2*r)-1]
            if z>excess:excess=z;where=r
        out.append((excess,where))
    return dict(min_K=lb,need_change=max(out[0][0],out[1][0]),both=out)
def convert(text,edges,trig,T,undo=False):
    out=[];states=[];state=0
    for i,ch in enumerate(text):
        g=T[ch] if state and T else ch
        out.append(g);states.append(state)
        if i<len(edges):state=int((ch if undo else g)==trig[int(edges[i])])
    return ''.join(out),states
def windows(rows,trig,T=None):
    table={k:[] for k in('00','01','10','000','001','010','100')}
    altered=Counter()
    for words in rows:
        # Build directly with positions of word starts, independent of profiles.pack.
        w=''.join(words);offsets=set(accumulate(map(len,words)))
        B=''.join('1'if j in offsets else '0'for j in range(1,len(w)))
        if trig:
            u,states=convert(w,B,trig,T)
        else:
            u,states=w,[0]*len(w)
        if T:
            assert convert(u,B,trig,{v:k for k,v in T.items()},True)==(w,states)
            for h,(a,b)in enumerate(zip(w,u)):
                if a!=b:altered[B[h-1]]+=1
        for m in (3,4):
            for j in range(0,len(w)-m+1):
                pat=B[j:j+m-1]
                if pat in table:table[pat].append((states[j],u[j:j+m],w[j:j+m]if T else ''))
    return table,dict(altered)
def audit(rows,entry,trig=None,T=None,orig=None):
    tab,altered=windows(rows,trig,T)
    out={'altered':altered,'samples':{}}
    for pat,z in tab.items():
        spec=entry['conditions'][pat]
        assert spec['n_available']==len(z)
        sample=out['samples'][pat]=[]
        for j,old in enumerate(spec['draws']):
            ids=Random(910332+100*j+int('1'+pat,2)).sample(range(len(z)),spec['required'])
            assert sha(','.join(map(str,ids)).encode())==old['selected_index_sha']
            seq=[(z[k][0],z[k][1]) for k in ids]
            if trig:h,hs,bound,hist=stats(seq)
            else:h,hist=faststats(seq)
            a=dict(H=rnd(h),frequencies=dict(hist));sample.append(a)
            if not T or orig:
                assert abs(h-old['empirical'])<1e-7
                if trig:
                    assert abs(hs-old['conditional_given_state'])<1e-7
                    assert abs(bound-old['sharp_upper'])<1e-7
            if T:
                P=[(z[k][0],z[k][2])for k in ids]
                hp,hsp,_,histp=stats(P)
                q=old['original_H'] if orig else old['empirical']
                assert abs(hp-q)<1e-7
                comp=compare(cdf(hist),cdf(histp))
                assert comp['need_change']==0 and comp['min_K']<=2
                assert abs(hp-h)<=1.0000001 and abs(hs-hsp)<1e-7 and hp<bound+1e-7
                a.update(original_H=rnd(hp),sharp_H=rnd(bound),change=rnd(h-hp),min_K=comp['min_K'])
    return out
def main():
    key=load('fixed');V=load('cipher_profiles');R=load('reference_profiles');P=load('planted_profiles')
    out={'cipher':{},'reference':{},'normal':{},'cycle':{}}
    for name,entry in V.items():
        tag,m,b=name.split('-');rows=groups(tag,m=='grouped')[b]
        out['cipher'][name]=audit(rows,entry,key['vms'][tag][m]['trigger'])
        print('Audited',name,flush=True)
    for tag in ('F001','F292','F167','French','PPEA-F','PPEA-L','udante','ittb'):
        pairs=[(tag,latin(tag))]if tag in ('udante','ittb')else list(zip([tag+'-mark',tag+'-expand'],refs(tag)))
        for name,rows in pairs:
            out['reference'][name]=audit(rows,R[name]);print('Audited',name,flush=True)
        if tag in P:
            c=key['control'];sym=c['fit']['symbols'];trig=c['trigger']
            u,v=c['transposition'];key1={t:t for t in sym};key1[u]=v;key1[v]=u
            key2=dict(zip(sym,sym[1:]+sym[0]))
            name,rows=pairs[0]
            out['normal'][tag]=audit(rows,P[tag],trig,key1,True)
            out['cycle'][tag]=audit(rows,R[name],trig,key2)
            for mode in ('normal','cycle'):
                test=out[mode][tag];print('Positive',mode,tag,test['altered'],flush=True)
                if mode=='normal':
                    assert test['altered']['1']==P[tag]['modified']['changed_after_gap']
                    assert test['altered']['0']==P[tag]['modified']['changed_inside']
    put(out,'audit.json')
if __name__=='__main__':main()
