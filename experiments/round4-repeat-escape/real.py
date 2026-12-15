"""Run-length checks on actual rows, followed by the locked mask/quota stress test."""
from core import *
def test():
    count=0
    for n in range(1,7):
        for w in itertools.product(('','a','b'),repeat=n):
            for m in itertools.product('.|',repeat=n-1):
                l=Line('f75r',1,'M/1','?',w,m)
                r,d,events=scan(l)
                assert inflate(r,d)==l
                assert all(not(u and u==v and k=='.')for u,v,k in zip(r.words,r.words[1:],r.marks))
                assert sum(d)==n
                for e in events:
                    assert e.x==w[e.j]and(e.outgoing==(e.j+1<n and m[e.j]=='.' and bool(w[e.j+1])))
                    if e.outgoing:assert (e.d>1)==(w[e.j]==w[e.j+1])
                count+=1
    return count
def raw_vms():
    out={}
    src=source.ROOT/'ZL3b-n.txt'
    for t in src.read_text('latin1').splitlines():
        head=re.match('^<([^,.>]+)>',t)
        if head:section=dict(re.findall(r'\$(\w)=([^ >]+)',t))['Q']
        m=re.match(r'^<([^.>]+)\.(\d+),.P0>\s*(.*)',t)
        if not m or section not in('M','T'):continue
        s=re.sub('<[^>]*>','',m[3].replace('<->','|').replace('<~>','?')).strip()
        slots=re.split('([.,|])',s)
        for i in range(1,len(slots),2):
            a,k,b=slots[i-1:i+2]
            v=out.setdefault(section+k,dict(opportunities=0,equalities=0))
            if not re.fullmatch('[a-z]+',a)or not re.fullmatch('[a-z]+',b):continue
            v['opportunities']+=1;v['equalities']+=int(a==b)
    return out
def compare(data,donors,old):
    details={};summary={}
    for z in ('M','T'):
        rows=frame(data)[z];pr,_,ev=collapse(rows)
        F=Layout(pr);c=features(F,F.obs);assert c[0]['adj']==0
        records=details[z]={};q=old['ZL'][z]['results']
        assert len(q)==6
        allrec=[]
        for n,draws in q.items():
            r=records[n]=[]
            for rec in draws:
                start=rec['start0'];stream=donors[n]
                p=F.project(stream,start);show=trial(F,F.obs,p,c)
                entry=dict(start0=start,visible_digest=code(' '.join(p)),**show)
                r.append(entry);allrec.append(entry)
        assert len(allrec)==72
        summary[z]=dict(projected=c[0],original=old['ZL'][z]['cipher'],quota=F.prefix,n=len(allrec),
              exclusions={k:sum(v['bound'][k]>0 for v in allrec)for k in allrec[0]['bound']},
              prior_exclusions={k:sum(v['bound'][k]>0 for ds in q.values()for v in ds)for k in allrec[0]['bound']},
              aligned_min_range=[f(v['paired']['aligned_min']for v in allrec)for f in(min,max)])
    return summary,details
def main():
    corp,files=source.corpus();m=prepare()
    assert source.manifest(corp,files,m)==source.fetch('masks.json')
    prior=json.loads(gzip.decompress((W/'all.json.gz').read_bytes()))
    res={};audit={};pred={}
    for tag,d in m.items():
        for z in ('M','T'):
            label=tag+'_'+z;rows=frame(d)[z]
            projected,ds,runs=collapse(rows)
            z0=prior[tag][z]['cipher']
            assert sum(v.d for v in runs)==z0['n']
            assert sum(v.d-1 for v in runs)==z0['raw_adjacencies']
            assert sum(v.d//2 for v in runs)==z0['adj']
            fit0=fit(runs)
            fit0['followers']=followers(runs)
            fit0['projected_slots']=sum(len(l.words)for l in projected)
            fit0['verified_rows']=len(rows)
            res[label]=fit0
            audit[label]=witness(runs)
            if tag=='ZL':
                print(label,fit0['all_table_min'],fit0['A_codes_repeat'],fit0['predict'],fit0['followers']['repeated'])
            pred[label]=[dict(id=code(r.x),loc=r.loc(),d=r.d,left=r.left,right=r.right,opp=r.outgoing)for r in runs if not r.train and r.d>1]
    s,b=compare(m['ZL'],corp,prior)
    print('remaining constraints',[(k,p['exclusions'])for k,p in s.items()])
    write('projection.json.gz',b,True)
    write('locations.json.gz',dict(conflicts=audit,observed_B_repeats=pred),True)
    write('real.json',dict(section=res,projected=s,raw_separators=raw_vms(),small_round_trips=test()))
if __name__=='__main__':main()

