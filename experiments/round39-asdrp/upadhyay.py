from verify39 import *
from latin39 import canon,horace
from collections import Counter
terms={'1r':['pire','rerer'],'5r':['pire','imus','canal','inue']}
def ordinal():
    p=BASE/'a39_href.pdf'
    assert digest(p.read_bytes())=='b7306f6822a13342de47472a5928ea89cf22a5c82fed9d59b8e541927b8a6608'
    s=subprocess.check_output(['pdftotext','-layout','-f','44','-l','45',str(p),'-']).decode()
    data=re.findall(r'(?m)^\s*\S+\s+\d+\.\d+%\s+([a-z])\s+(\d+\.\d+)%',s)
    assert [j for j,pair in enumerate(data,1) if pair[0]=='o']==[9,13]
    assert not any(g=='p' for g,f in data)
    return [g for g,f in data]
def derive(t,facts,q):
    z=''
    for g in t:
        domain=[rank for rank,b in enumerate(facts,1) if b==g]
        if len(domain)!=1:return None
        rank=domain[0]
        choices=[u for u in q if interval(q,u)==(rank,rank)]
        if len(choices)!=1:return None
        z+=choices[0]
    return z
def run():
    _,rows=stream()
    freq,_=ranks(''.join(s for l,s in rows))
    groups={f:[(l,s) for l,s in rows if l.startswith(f+'.')] for f in ['1r','1v','2r','2v','3r','3v','4r','4v','5r','5v','6r']}
    refs=[Counter(sum(x,[])) for x in (canon(),horace())]
    out={}
    facts=ordinal()
    for method in ('Hu_unchanged','explicit_P_at_rank_13'):
        slots=facts.copy()
        if method=='explicit_P_at_rank_13':slots[12]='p'
        ans={}
        for f,items in terms.items():
            d={};hits=[]
            for t in items:
                w=derive(t,slots,freq)
                if w is None:d[t]=None;continue
                b=query(groups[f],w)
                b['merged_substrings']=sum(s.replace(',','').count(w) for l,s in groups[f])
                b['v101']=w
                b['latin_Canon_Carm']=[cc[t] for cc in refs]
                d[t]=b
            if all(v is not None for v in d.values()):
                for f0,g in groups.items():
                    available=Counter(w for l,s in g for w in tokens(s,'split'))
                    if all(available[v['v101']] for v in d.values()):hits.append(f0)
            else:hits=None
            ans[f]=dict(proposals=d,shared_faces=hits)
        out[method]=ans
    return out
if __name__=='__main__':print(json.dumps(run(),indent=1))
