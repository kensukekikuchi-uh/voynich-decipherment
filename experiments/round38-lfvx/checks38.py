from norm2 import *
F=Path('checksum-settings.json')
assert sha256(F.read_bytes()).hexdigest() in Path('CB').read_text()
M=json.loads(F.read_text())
required=set(M['known']);banned=set(M['excluded'])
ns=['type_n','token_n','faces','loci','self_2','self_3']
ad=['pos.first','pos.middle','pos.last','pos.only']+[k+'.'+w for k in ('left','right')for w in M[k]]
def getgoal():
    return Counter(dict(zip(ns+ad,[M[k]for k in ns]+M['pos']+[n for k in ('left','right')for n in M[k].values()])))
def score38(rows,sel):
    f=Counter({k:0 for k in ns+ad})
    loc=set();pp=set();seen=set()
    for k,q,j,w in rows:
        if w not in sel:continue
        seen.add(w);loc.add(k);pp.add(k.split('.')[0]);f['token_n']+=1
        f[ad[3 if len(q)==1 else 0 if j==0 else 2 if j==len(q)-1 else 1]]+=1
        for side,v in [('left',j-1),('right',j+1)]:
            if 0<=v<len(q)and q[v]in M[side]:f[side+'.'+q[v]]+=1
        for n in (2,3):
            if j+n<=len(q)and all(q[v]in sel for v in range(j+1,j+n)):f['self_'+str(n)]+=1
    f.update(type_n=len(seen),loci=len(loc),faces=len(pp))
    return f
def pack(wds,g,key,d,n):
    # exact maximum token count at fixed n removals costing d units of resource key
    table={(0,0):0}
    for w in wds:
        a=g[w][key];b=g[w]['token_n']
        for (i,j),t in list(table.items()):
            if i<n and j+a<=d:table[i+1,j+a]=max(t+b,table.get((i+1,j+a),-1))
    return table.get((n,d),-1)
def necessary(rows,whole,g,goal,planted=None):
    assert required<=whole
    upper=score38(rows,whole);lo=score38(rows,required)
    fail=[];n=upper['type_n']-goal['type_n'];rem=upper['token_n']-goal['token_n']
    top=sum(sorted([g[w]['token_n']for w in whole],reverse=True)[:goal['type_n']])
    if top<goal['token_n']:fail.append('largest_token_capacity')
    for key in upper:
        if upper[key]<goal[key]:fail.append('cap.'+key)
        if lo[key]>goal[key]:fail.append('floor.'+key)
    data=dict(upper=upper,top=top,fail=fail,remove_types=n,remove_tokens=rem)
    if n<0 or rem<0:return data
    cost={'token_n':rem,**{k:upper[k]-goal[k]for k in ad}}
    if min(cost.values())<0:return data
    opts=sorted(w for w in whole-required if all(g[w][key]<=d for key,d in cost.items()))
    if planted is not None:assert set(planted)<=set(opts)
    cap=sum(sorted((g[w]['token_n']for w in opts),reverse=True)[:n])
    data.update(eligible_omissions=len(opts),cap_if_omit=cap,deficits=cost)
    if cap<rem or len(opts)<n:fail.append('omission_capacity')
    if not fail:
        pairwise={k:pack(opts,g,k,cost[k],n)for k in ad if cost[k]}
        data.update(pairwise_omit_max=pairwise)
        for key,allowed in pairwise.items():
            if rem>allowed:fail.append('conditional_cap.'+key)
    if planted is not None:assert not fail
    return data
def run(code):
    t=parse('ZL',code)
    d=defaultdict(list)
    for k,q in t.items():
        for j,w in enumerate(q):
            if w.startswith('qok'):d[w].append((k,q,j,w))
    rows=sum(d.values(),[])
    full=set(d);pool=full-banned
    g={w:score38(v,{w})for w,v in d.items()}
    assert required<=pool
    goal=getgoal()
    a=necessary(rows,pool,g,goal)
    b=necessary(rows,full,g,goal)
    omitted=sorted(pool-required,key=lambda w:hc(w))[:5]
    zg=score38(rows,pool-set(omitted))
    z=necessary(rows,pool,g,zg,omitted)
    return dict(primary=a,overlap=b,positive=dict(omit=omitted,goal=zg,passed=not z['fail']))
if __name__=='__main__':
    trials={code:run(code)for code in grid}
    print(json.dumps(dict(goal=getgoal(),trials=trials,not_excluded={key:[k for k,v in trials.items()if not v[key]['fail']]for key in ['primary','overlap']}),indent=1))

