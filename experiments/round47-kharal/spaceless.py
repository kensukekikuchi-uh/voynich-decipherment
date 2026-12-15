"""Exact substring test; counts C (start + six internal cuts + end), not all A/B placements."""
from common import *
from itertools import combinations
import random
def text(v,mode):
    g=rows(v)
    def emit(word):
        if simple(word):return word
        # diagnostic first alternative, unroll editorial braces, retain one
        # unresolved symbol for each extension, hook or unknown. Never erase it.
        r=re.sub(r'\[([^:\]]+)[^\]]*\]',r'\1',word)
        r=re.sub(r'@\d+;','?',r.replace('{','').replace('}',''))
        r=re.sub(r'[^a-z]','?',r)
        if mode=='strict':return '#'*max(1,len(r)) # gap only
        if mode=='first':return r.replace('?','#')
        assert mode=='wildA' and v!='ZL'
        return r
    ans=[''.join(emit(w[-1])for w in streams(g[f]))for f in faces]
    assert all(set(s)<=set('abcdefghijklmnopqrstuvwxyz?#')for s in ans)
    assert '?'not in ans[1]+ans[2]
    return ans
def makeindex(a,b,c):
    # Only A contains '?' wildcards; C never does. '#' blocks every match;
    # unshared material can span any indicator as a nonempty place.
    def masks(x):
        t=defaultdict(int)
        for i,ch in enumerate(x):t[ch]|=1<<i
        return {cc:(t[cc]|t['?'] if cc!='#' else 0) for cc in set(c)}
    ma,mb=masks(a),masks(b)
    ix=[]
    for i in range(len(c)+1):
        ma0=mb0=-1;curr=[]
        for j in range(i,len(c)):
            ma0&=ma[c[j]]>>(j-i)
            mb0&=mb[c[j]]>>(j-i)
            if not (ma0 or mb0):break
            curr.append((j+1,ma0,mb0))
        ix.append(curr)
    return ix
def firstpos(x):
    assert x>0
    return (x&-x).bit_length()-1
def fmt(c,item):
    if not item:return None
    e,a,b=item
    return dict(Ccuts=e,words=[c[i:j]for i,j in zip(e,e[1:])],Astarts_2_517_6=a,Bstart_6374=b)
def solve(a,b,c,m,savecuts=False):
    idx=makeindex(a,b,c)
    one=[[(j,u) for j,u,v in r[m-1:] if u] for r in idx]
    two=[[(j,v) for j,u,v in r[m-1:] if v] for r in idx]
    both=[[(j,u,v) for j,u,v in r[m-1:] if u and v] for r in idx]
    n=0;hist=Counter(); witness=longest=None; maxL=0; starts=set(); allcuts=set()
    keepB=-(1<<(2*m))
    # L letters 6374 from start s must leave m or more:
    # s <= len(b)-L-m --> count of allowed low bits = len(b)-L-m+1.
    suffix_masks=[(1<<max(0,len(b)-L-m+1))-1 for L in range(len(c)+1)]
    for i in range(len(c)-7*m+1):
        for j,u1 in one[i]:
            l1=j-i
            for k,u2 in one[j]:
                first2=firstpos(u2); earliest5=first2+(k-j)+m
                # any feasible X2 may be replaced by the earliest.
                leftA=-(1<<earliest5)
                for l,v3 in two[k]:
                    l3=l-k
                    for h,v4 in two[l]:
                        l4=h-l
                        for p,u5 in one[h]:
                            l5=p-h
                            u51=u5&(u1>>l5)&leftA
                            if not u51: continue
                            l51=l5+l1
                            for q,u6,v6 in both[p]:
                                l6=q-p;last6=u6.bit_length()-1
                                # any feasible X6 occurrence in A can be pushed to the latest.
                                # starts of X5X1X7 must be <= last6-m-l51-l7.
                                if last6<earliest5+l51+2*m:continue
                                l63=l6+l3
                                v63=v6&(v3>>l6)&keepB
                                if not v63:continue
                                for r,u7,v7 in both[q]:
                                    l7=r-q
                                    if last6<earliest5+l51+l7+m:break
                                    ar=u51&(u7>>l51)&((1<<(last6-m-l51-l7+1))-1)
                                    if not ar: break # longer 7 cannot restore
                                    br=v63&(v7>>l63)
                                    if not br: break
                                    br&=(v4>>(l63+l7))&suffix_masks[l63+l7+l4]
                                    if not br:continue
                                    n+=1;starts.add(i);hist[r-i]+=1
                                    if not witness or r-i>maxL or savecuts:
                                        e=(i,j,k,l,h,p,q,r)
                                        if savecuts:allcuts.add(e)
                                        rec=(e,(first2,firstpos(ar),last6),firstpos(br))
                                        if not witness:witness=rec
                                        if r-i>maxL:
                                            maxL=r-i;longest=rec
    return dict(m=m,segmentations=n,distinctStarts=len(starts),nCHist=hist,
                example=fmt(c,witness),longest=fmt(c,longest)),allcuts
def brute(a,b,c,m):
    ok=set()
    def at(text,what):
        return [i for i in range(len(text)-len(what)+1)
                if all(x!='#'and (x==y or y=='?')for x,y in zip(what,text[i:]))]
    for cuts in combinations(range(len(c)+1),8):
        w=['']+[c[i:j]for i,j in zip(cuts,cuts[1:])]
        if min(map(len,w[1:]))<m:continue
        s=w[6]+w[3]+w[7]+w[4]
        if not any(2*m<=u<=len(b)-len(s)-m for u in at(b,s)):continue
        mid=w[5]+w[1]+w[7]
        if any(i+len(w[2])+m<=j and j+len(mid)+m<=k for i in at(a,w[2])for j in at(a,mid)for k in at(a,w[6])):
            ok.add(cuts)
    return ok
def selftest():
    rng=random.Random(470023)
    tested=positive=ntuples=0
    for m in (1,2):
        for i in range(28 if m==1 else 5):
            def rand(n):return ''.join(rng.choice('aab')for j in range(n))
            words=[rand(m)for j in range(12)]
            a,b,c=[''.join(words[key-1]for key in r)for r in ids]
            if i%3==1:a='?'+a[1:];c=rand(1)+c
            if i%3==2:b=b[:3]+'#'+b[4:];a=rand(len(a)+1)
            control=brute(a,b,c,m)
            result,sol=solve(a,b,c,m,True)
            assert control==sol and result['segmentations']==len(control)
            tested+=1;positive+=bool(control);ntuples+=len(control)
    return dict(independentBruteToys=tested,atLeastOneSolution=positive,validCuts=ntuples)
def main():
    verify()
    out={};controls=json.loads(Path("controls.json").read_text())
    for v in editions:
        for mode in (['strict','first']if v=='ZL'else ['strict','wildA']):
            ss=text(v,mode)
            rep=dict(lengths=list(map(len,ss)),gaps=[s.count('#')for s in ss],wild=[s.count('?')for s in ss])
            rep['scores']=[]
            for m in (3,2,1):
                ans,_=solve(*ss,m)
                rep['scores'].append(ans);print(v,mode,m,ans['segmentations'],ans['distinctStarts'],max(ans['nCHist'],default=0),flush=True)
            out[v+'/'+mode]=rep
        # Same carrier as controls.json: first 7 units on first intact row.
        g=rows(v);seeds=controls[v]['seed']; positions=[];fields=[]
        for face,vec in zip(faces,ids):
            rr=streams(g[face]);base=next(i for i in range(len(rr)-6) if rr[i][0]==rr[i+6][0])
            data=[s[2] if simple(s[2]) else '#' for s in rr]
            pos=len(''.join(data[:base]))
            cuts=[pos]
            for j,k in enumerate(vec):
                data[base+j]=seeds[k-1]
                cuts.append(cuts[-1]+len(seeds[k-1]))
            fields.append(''.join(data));positions.append(tuple(cuts))
        ans,sol=solve(*fields,3,True)
        assert positions[2] in sol
        out[v+'/planted']=dict(expectedCuts=positions,score=ans)
    out['control']=selftest()
    store('spaceless.json',out)
if __name__=='__main__': main()
