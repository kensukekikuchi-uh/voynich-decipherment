"""No key, no language scores: freeze matched pages, observation indices and lengths."""
from layout import *
from cipher import D as previous
from collections import defaultdict,Counter
assert sha(D/'PLAN.txt')=='297a436b2e9109637e0e81502b5903dc26a52f1561b48d98b9abdec7cdef9c3e'
assert sha(D/'layout.py')=='0f219d7b61bcede4cb805a666aadf335a6d5a871cc100cab26d6030eb72d20c1'
def runs(rows,alt=False):
    z=[]
    for i,words,used in rows:
        if alt and used:continue
        part=[]
        for w in words[1:-1]+(None,):
            if w:part.append(w)
            elif part:z.append(tuple(part));part=[]
    return z
def windows(data,n,mode='',old=()):
    offsets=[]
    for i,run in enumerate(data):
        start=0
        for w in run:
            if mode=='novel':
                if w not in old:offsets.extend((i,j)for j in range(start,start+len(w)-n+1))
            elif mode=='edge':
                if start>=n-1:offsets.append((i,start-n+1))
            else:offsets.extend((i,j)for j in range(max(start,n-1)-n+1,start+len(w)-n+1))
            start+=len(w)
    seen=set(offsets);assert len(seen)==len(offsets)
    if mode=='':assert len(offsets)==sum(max(0,sum(map(len,r))-n+1)for r in data)
    return offsets
def salt(purpose):
    return int(hashlib.sha256(purpose.encode()).hexdigest()[:15],16)
def cap(groups,purpose):
    n=min(map(len,groups.values()))
    return {p:sorted(sorted(rows,key=lambda z:salt(f'sheet-m1:{purpose}:{p}:{z}'))[:n])for p,rows in groups.items()}
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def plan(mode='inner'):
    assert mode in ('inner','outer','unused')
    alt=mode=='unused'
    tags=metadata()
    def key(pg):return ''.join(tags[pg].get(c,'?')for c in 'HIL')
    pages={p:runs(u,alt)for p,u in material().items()}
    bins=defaultdict(list);reason=[];strata=[]
    for q,these in SHEETS.items():
        for left,right in these:
            if mode=='outer':left=left[:-1]+'r';right=right[:-1]+'v'
            assert (tags[left]['Q'],tags[left]['B'])==(tags[right]['Q'],tags[right]['B'])
            good=key(left)
            if good!=key(right) or '@' in good or '?' in good or 'f115r' in (left,right):
                reason.append((left,right,'mixed, unknown, or different hand/topic/Currier'));continue
            if alt and previous[left]['phase']=='test':
                reason.append((left,right,'old test bifolium'));continue
            if len(windows(pages.get(left,[]),3))<40 or len(windows(pages.get(right,[]),4))<40:
                reason.append((left,right,'insufficient eligible windows'));continue
            bins[(q,good)].append((left,right))
    for (q,label),pairs in sorted(bins.items()):
        if len(pairs)<2:reason.append((*pairs[0],'no alternatives'));continue
        left=[a for a,b in pairs];right=[b for a,b in pairs]
        vocab=set(w for p in left for r in pages[p]for w in r)
        train=cap({p:windows(pages[p],3)for p in left},'trigram')
        score=cap({p:windows(pages[p],4)for p in right},'quad')
        edge=cap({p:windows(pages[p],4,'edge')for p in right},'edge')
        novel=cap({p:windows(pages[p],4,'novel',vocab)for p in right},'novel')
        shape={p:[[len(w)for w in r]for r in pages[p]] for p in left+right}
        z=dict(quire=q,hand_topic_currier=label,left=left,right=right,
               training= len(train[left[0]]),evaluation=len(score[right[0]]),edge=len(edge[right[0]]),
               novel=len(novel[right[0]]),shape_hash=digest(shape),
               windows_hash=digest([train,score,edge,novel]))
        strata.append((z,train,score,edge,novel))
    brief=dict(strata=[s[0]for s in strata],exclusions=reason)
    return pages,strata,brief
if __name__=='__main__':
    out={}
    for mode in ('inner','outer','unused'):
        _,s,b=plan(mode);out[mode]=b
        print(mode,len(s),sum(len(g[0]['left'])for g in s),
           [(g[0]['quire'],len(g[0]['left']),g[0]['training'],g[0]['evaluation'],g[0]['edge'],g[0]['novel'])for g in s])
    f=D/'design.json';write(f,out);print(sha(f))
