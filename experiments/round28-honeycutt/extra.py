import json,statistics,re
from test import load,parse,slots,base,goals,Path,x2,x3,clean
from collections import defaultdict
def cross(x):
    h,z=parse(x)
    out={}
    for f in ('f58r','f103v'):
        out[f]={w:[int(k.split('.')[1])for k,(ff,t,r)in z.items() if ff==f and w in slots(r,'strict')]for w in base}
    out['target']={k:r for k,(f,t,r)in z.items()if k in {'f73r.1','f73r.6','f75v.50','f84r.47','f88r.6','f99v.6','f99v.27','f88v.14','f83v.35'}}
    return out
index={'IT2a-n':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5','VT0e-n':'e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426','RF1b-e':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'}
reports={name:cross(load(Path('../structure')/(name+'.txt'),key))for name,key in index.items()}
allpages=json.loads(Path('hubs.json').read_text())
dens={}
for edition,r in allpages.items():
    h,z=parse(x2 if edition=='ZL2b' else x3)
    for mode in ('strict','join','split'):
        groups=defaultdict(list)
        for k,(f,t,raw) in z.items():
            if t[1]=='P' and h[f] not in ('B','P'): groups[f].extend(w for w in slots(raw,mode) if clean(w))
        common=set(r[mode]['common']); named={'otal','otaly','okaiin'}
        rows={f:{'I':h[f],'types':len(set(words)),'tokens':len(words),
                 'G_count':len(common.intersection(words)),'G_tokens':sum(w in common for w in words),
                 'named_count':len(named.intersection(words)),'named_tokens':sum(w in named for w in words)}
              for f,words in groups.items()}
        if mode=='strict':
            for f,row in rows.items():assert all(r['strict']['rows'][f][k]==u for k,u in row.items())
        d=dens[edition+'_'+mode]={}
        for g in ('all','H'):
            p=[v for f,v in rows.items() if re.fullmatch(r'f\d+[rv]\d*',f) and int(re.match(r'f(\d+)',f)[1])<=57 and (g=='all' or v['I']=='H') and v['tokens']]
            t=rows['f58r'];part=d[g]={'n':len(p),'forms':{}}
            for k,den in [('named_tokens','tokens'),('G_tokens','tokens'),('named_count','types'),('G_count','types')]:
                a=t[k]/t[den];mean=statistics.mean(v[k]/v[den]for v in p);pool=sum(v[k]for v in p)/sum(v[den]for v in p)
                part['forms'][k]={'58r_pct':round(a*100,4),'mean_pct':round(mean*100,4),'pool_pct':round(pool*100,4),
                     'above_or_equal_58r':sum(v[k]*t[den]>=t[k]*v[den]for v in p)}
print(json.dumps({'text':reports,'density':dens},sort_keys=True,indent=2,ensure_ascii=False))
