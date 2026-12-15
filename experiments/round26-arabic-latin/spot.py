"""Post hoc where to inspect actual printed text; no therapeutic content."""
from check import *
def refs(b,la):
    page=pending=ln=seg=''
    for tag,v in events(b):
        if tag=='pb':pending=v['n']
        if tag=='lb':page=pending;ln=v['n']
        if tag=='milestone' and 'n'in v:seg=v['n']
        if tag=='t':
            yield (page+ln if la else page+':'+ln),seg,v
def localizes(b,la):
    w=[];prev=None
    for lid,seg,v in refs(b,la):
        if lid!=prev:w.append([lid,seg,'']);prev=lid
        w[-1][2]+=v
    return [(i,a,words(s.lower())) for i,a,s in w]
def run2():
    maps,u,w=alignment(); keys=rows()
    out={}
    for v,a in [('شاى','شاي'),('طلى','طلي')]:
        ls=variants(v,True,True)[0]
        out[v]={'exact':sum(s.count(v) for _,t,s in w), 'with_prefix':sum(x in ls for _,t,s in w for x in s),'spans':sum(any(x in ls for x in row['a']) for row in u)}
    la,ar=src('la'),src('ar')
    arw=[localizes(x,False)for x in ar];law=[localizes(x,True)for x in la]
    o=variants('oleum,oleo,olei,oleis,olea,oleorum',False,True)[0]
    out['ty_oil']=[r['fr'] for r in u if set(r['a'])&variants('طلى',True,True)[0] and set(r['l'])&o]
    out['darij']=[dict(b=i+1,loc=lid,n=t.count('darij'))for i,b in enumerate(law)for lid,seg,t in b if 'darij'in t]
    out['moon']={'latin':[lid for lid,sg,ts in law[3] if 'reuolutio'in ts and 'lune'in ts],
                 'arabic':[lid for lid,sg,ts in arw[3] if 'دور'in ts and 'القمر'in ts]}
    out['darw']=[lid for lid,sg,ts in arw[4] if 'دارو'in ts]
    for idd in ['d_alt','sh_alt','o_alt']:
        k=next(x for x in keys if x['id']==idd)
        lv,av=tags('latin',[k],True),tags('arabic',[k],True)
        hits=[i for i in u if any(t in lv for t in i['l']) and any(t in av for t in i['a'])]
        calls=[]
        for e in hits[:3]:
            b=e['b']-1
            lawb=law[b];i=next(i for i,t in enumerate(lawb)if t[0]==e['fr']);j=next(i for i,t in enumerate(lawb)if t[0]==e['to'])
            ex=dict(fr=e['fr'],to=e['to'],book=b+1,
                    latin=[lid for lid,sg,ts in lawb[i:j] if any(z in lv for z in ts)],
                    arabic=[lid for lid,sg,ts in arw[b] if sg==e['fr'] and any(z in av for z in ts)])
            calls.append(ex)
        out[idd]=calls
    return out
if __name__=='__main__':print(json.dumps(run2(),ensure_ascii=False,indent=2,sort_keys=True))

