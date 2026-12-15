"""Independent interval checks without invoking the core run scanner or fitted table."""
from core import *
import random
def read_frame(lines):
    out=[];baselines=[]
    for row in lines:
        z=row.words;p=row.marks
        # Split each row into figure-delimited segments first, then use groupby.
        pins=[0]+[i+1 for i,a in enumerate(p)if a=='|']+[len(z)]
        vec=[];marks=[]
        for q,(a,b)in enumerate(zip(pins,pins[1:])):
            t=a
            for x,ite in itertools.groupby(z[a:b]):
                n=sum(1 for v in ite)
                if x:
                    out.append((row.page,row.no,t+1,x,n,lower(row),t==a or bool(z[t-1]),
                                t+n==b or bool(z[t+n]),t+1<b and bool(z[t+1]),
                                z[t+n]if t+n<b else''))
                for k in range(1 if x else n):
                    if vec:marks.append('|'if not k and t==a else'.')
                    vec.append(x)
                t+=n
            assert t==b
        baselines.append(replace(row,words=tuple(vec),marks=tuple(marks)))
    return out,baselines
def lookup(tuples):
    h=defaultdict(Counter)
    for x,d,tr,l,r,o in tuples:
        if l and r:h[x][d]+=1
    return h
def sk(table):return {x:sorted(z,key=lambda d:(-z[d],d))[0]for x,z in table.items()}
def minerr(z):
    return sum(sum(n for d,n in values.items()if d!=choice)for values,choice in zip(z.values(),sk(z).values()))
def verify_entries(tuples,stats,sim):
    aa=[v for v in tuples if v[2]];bb=[v for v in tuples if not v[2]]
    a=lookup(aa);c=lookup(tuples);K=sk(a)
    assert len(a)==stats['A_codes']and sum(len(d)>1 for d in c.values())==stats['ambiguous_codes']
    assert minerr(c)==stats['all_table_min']
    if sim:
        assert stats['inputs']==sum(v[1]for v in tuples)and stats['base_visible']==len(tuples)
    else:
        assert minerr(a)==stats['A_table_min']and minerr(lookup(bb))==stats['B_table_min']
        assert code(json.dumps(sorted(K.items())))==stats['A_modes_digest']
    for status in ('known','novel','all'):
        st=stats[status]if sim else stats['predict'][status]
        pos=Counter();full=Counter()
        for x,d,tr,l,r,o in bb:
            if (status=='known'and x not in K)or(status=='novel'and x in K):continue
            a0=K[x]if x in K else 1
            if l and o:
                k=('t'if (a0==1)==(d==1)else'f')+('p'if a0>1 else'n')
                pos[k]+=1;pos['n']+=1
            if l and r:
                full['n']+=1;full['matches']+=int(a0==d);full['repeat']+=int(d>1)
                full['repeat_matches']+=int(a0==d and d>1)
        assert all(st[k]==pos[k]for k in st)
        if not sim:assert all(v==full[k]for k,v in stats['whole'][status].items())
def checknext(items,stats):
    states={x for pg,no,j,x,d,t,l,r,opp,y in items if t}
    h=Counter((x,y)for pg,no,j,x,d,t,l,r,opp,y in items if t and l and y)
    xk=Counter();yk=Counter();best={}
    for (x,y),n in h.items():
        xk[x]+=n;yk[y]+=n;best[x]=min(best.get(x,(float('inf'),'')),(-n,y))
    total=yk.total()
    val=defaultdict(list);pooled=defaultdict(list)
    for pg,no,j,x,d,t,l,r,opp,y in items:
        if t or not l or not y:continue
        assert r
        u=(yk[y]+.5)/(total-yk[x]+.5*(len(states|{x})-1+1))
        bit=math.log2((h[x,y]/u+8)/(xk[x]+8))
        back=min((-n,f)for f,n in yk.items()if f!=x)[1]
        est=best[x][1]if x in best else back
        val['repeated'if d>1 else 'single'].append((x,bit,est==y,back==y))
        pooled[x].append(bit)
    for k,v in val.items():
        s=stats[k]
        assert len(v)==s['n']and abs(math.fsum(b for _,b,*_ in v)-s['bits'])<1e-7
        contrast=math.fsum(math.fsum(pooled[x])/len(pooled[x])for x,*_ in v)
        assert abs(contrast-s['expected_if_duration_exchanged_within_x'])<1e-7
        assert sum(u for x,b,u,w in v)==s['correct']and sum(w for x,b,u,w in v)==s['baseline']
def simcheck(rows,raw,zone,origin,spec):
    # Canonical positions only: never expand, parse, or derive lengths from synthetic ciphertext.
    i=spec['prefix0'];codes={};tab=[];touched=0
    for r in rows:
        vals=[];e=r.marks;w=r.words
        for j,x in enumerate(w):
            if x:
                repeat=j>0 and w[j-1]and e[j-1]=='.'and raw[i-1]==raw[i]
                if repeat:touched+=1
                parity=1-parity if repeat else 0
                k=(raw[i],parity);ident=codes.setdefault(k,code(f'alias-v1|{raw[i]}|{parity}'))
                left=j==0 or e[j-1]=='|'or bool(w[j-1])
                right=j+1==len(w)or e[j]=='|'or bool(w[j+1])
                follow=j+1<len(w)and e[j]=='.'and bool(w[j+1])
                vals.append((ident,lower(r),left,right,follow))
            i+=1
        tab.append(vals)
    assert touched==spec['true_lexical_repeats']
    assert spec['ids']==code(' '.join(raw[spec['prefix0']:i]))
    for seed,pair in enumerate(spec['runs']):
        r=random.Random(int(code(f'repeat-null-v1|{seed}|{zone}|{origin}'),16))
        pick={}
        for z in codes.values():
            v=int(code(f'duration-v1|{seed}|{z}')[-3:],16)&511
            pick[z]=1+int(v<8)+int(v==0)
        fixed=[];control=[]
        for row in tab:
            lengths=[pick[it[0]]for it in row];r.shuffle(lengths)
            for (x,tr,l,rt,o),d0 in zip(row,lengths):
                fixed.append((x,pick[x],tr,l,rt,o or pick[x]>1))
                control.append((x,d0,tr,l,rt,o or d0>1))
        verify_entries(fixed,pair['fixed'],True);verify_entries(control,pair['permuted'],True)
def main():
    data=prepare();text,f=source.corpus()
    assert source.manifest(text,f,data)==source.fetch('masks.json')
    base=load('real.json');sim=load('simulation.json.gz');p=load('projection.json.gz')
    physical=0;count=0;passages=0
    for tag,D0 in data.items():
        for z in('M','T'):
            runs,reduced=read_frame(frame(D0)[z])
            s=base['section'][tag+'_'+z]
            verify_entries([(x,d,t,l,r,o)for pg,no,j,x,d,t,l,r,o,y in runs],s,False)
            checknext(runs,s['followers']);physical+=len(runs)
            if tag!='ZL':continue
            allslots=[x for r in reduced for x in r.words]
            assert len(allslots)==base['projected'][z]['quota']
            for name,record in p[z].items():
                for d in record:
                    orig=text[name];a=d['start0']
                    pg=[orig[a+j]for j,x in enumerate(allslots)if x]
                    assert d['visible_digest']==code(' '.join(pg))
                    assert d['bound']['adj']==0
                    T=Counter(zip([x for x in allslots if x],pg));best=Counter()
                    for (x,u),n in T.items():best[x]=max(best[x],n)
                    assert len(pg)-best.total()==d['paired']['aligned_min'];passages+=1
            for name,trial in sim[z].items():
                simcheck(reduced,text[name],z,name,trial);count+=len(trial['runs'])*2
            print('OK',z,count,flush=True)
    write('checks.json',dict(actual_runs_with_reused_masks=physical,synthetic_arms=count,projection_offsets=passages))
if __name__=='__main__':main()

