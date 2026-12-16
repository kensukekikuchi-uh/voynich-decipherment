#!/usr/bin/env python3
from pathlib import Path
import sys,json,ast,hashlib

source=Path(sys.argv[1])
here=Path(__file__).parent
assert hashlib.sha256((source/'SHA256SUMS').read_bytes()).hexdigest()=='9d7c83153be231d8674f285cd1e3ba734359c17b5663062042901ca35bede44f'
r=json.loads((source/'results.json').read_text())
p=json.loads((source/'article.json').read_text())
u=json.loads((here/'published-check.json').read_text())
for f,d in u.items():
    assert d['lengths']==p[f]['lengths'],f
    if 'mapped' in p[f]:assert d['hits']==p[f]['mapped'],f
    else:assert [x[:2] for x in d['hits']]==p[f]['hits'],f
checks={}
def bump(k):checks[k]=checks.get(k,0)+1
for line in (here/'independent.tsv').read_text().splitlines():
    fields=line.split('\t')
    k=fields[0]
    if k=='vm':
        n,m,body,total,*vals,packed=fields[1:]
        f=r['transcription'][n][{'literal':'keep','divide':'split','conflate':'join'}[m]]
        assert (int(body),int(total))==(f['words']['body'],sum(f['words'].values()))
        assert [int(x) for x in vals]==[f['counts']['body'].get(v,0) for v in ('otal','otol','tal','tol','shor','shory')]
        expected=[(a,kind=='body',i,v.split('.')[0],v.split('.')[1],sep=='image') for v,rows in f['pairs'].items() for a,_,kind,i,sep in rows]
        assert ast.literal_eval(packed)==expected,(n,m)
        bump(k)
    elif k=='geometry':
        mode,d,t,l1,l2,l3,r1,r2,r3,offset,e1,e2=fields[1:]
        f=r[k][{'original':'first','green-mask':'mask','right-crop':'crop'}[mode]]
        p0=next(q for q in f if q[:2]==[int(d),int(t)])
        assert p0[2:5]==[[int(l1),int(l2),int(l3)],[int(r1),int(r2),int(r3)],float(offset)]
        assert p0[6]==[float(e1),float(e2)],(mode,d,t)
        bump(k)
    elif k=='ww_nominal':
        n,stem,kind,num,forms=fields[1:]
        wanted=r['WW'][n]['families'][{'one':'simple','all':'clusters'}[kind]][stem]
        assert int(num)==len(wanted) and set(forms.split(','))==set(wanted)
        bump(k)
    elif k=='ww_set':
        n,mode,num,forms=fields[1:]
        f=r['WW'][n]
        wanted=f['families']['clusters']['shor'] if mode=='unfiltered' else f['sensitivity'][{'active-nonDEP':'drop_DEP','gap':'drop_DEP_gap','short-ending':'drop_DEP_short','gap+short-ending':'drop_DEP_gap_short'}[mode]]
        assert int(num)==len(wanted) and set(forms.split(','))==set(wanted)
        bump(k)
    elif k=='latin':
        n,files,blocks,marg,primary,broad=fields[1:]
        f=r['CSEL' if n.endswith('all.zip') else 'CLTK']
        count=f['sizes'].get('files',f['sizes'].get('txt'))
        assert int(files)==count and int(blocks)==f['sizes'].get('tags',count)
        assert ast.literal_eval(marg)==dict(f['margins'])
        assert [list(x) for x in ast.literal_eval(primary)]==f['positions']
        assert [list(x) for x in ast.literal_eval(broad)]==f['broad']
        bump(k)
expected={'vm':18,'geometry':27,'ww_nominal':8,'ww_set':10,'latin':2}
assert checks==expected,checks
print('Original manifest pinned; four public column extracts align; independent count groups:', json.dumps(checks,sort_keys=True))
