"""Post-inspection sensitivity to page geometry and to the next glyph.
No hypothesis p-values: small number of within-page matches, scripts did not preregister this comparison.
"""
from context import *
def estimate(rows,classes,criterion):
    # Nearest y matched t onset without reuse on same page (and optionally same next glyph).
    candidates=[]
    for pg,items in rows.items():
        ps=[x for x in items if classes.get(x[0])=='p'];ts=[x for x in items if classes.get(x[0])=='t']
        for a in ps:
            for b in ts:
                if criterion=='same_next' and a[2]!=b[2]:continue
                candidates.append((abs(a[1]-b[1]),a,b))
    used=set();pairs=[]
    for d,a,b in sorted(candidates):
        if a[0]in used or b[0]in used:continue
        pairs.append(dict(p=a[0],t=b[0],p_minus_t_first=a[3]-b[3],p_minus_t_second=a[4]-b[4]))
        used.update((a[0],b[0]))
    if not pairs:return dict(n=0)
    return dict(n=len(pairs),pairs=pairs,median_first=median(i['p_minus_t_first']for i in pairs),
                median_second=median(i['p_minus_t_second']for i in pairs),p_left_of_t=sum(i['p_minus_t_first']<0 for i in pairs))
def main(D):
    geo=open_data('margins.json.gz')
    meta=open_data('clearance.json.gz');keys={r['loc']:r['chars']for r in meta['rows']if r['kind']=='first'}
    v=D/'ZL3b-n.txt'
    raw=check(v,IVTFF['ZL3b-n.txt']).read_text('latin1').splitlines()
    cont={m[1]for l in raw if (m:=re.fullmatch(r'<(f[0-9]+[rv]\.[0-9]+),.P0>\s*(.*)',l))and '<%>'not in m[2]}
    a,_,_=vms(v);fit,test,s=assign(a['Q20'],'Q20');out={}
    for label,group in [('fit',fit),('test',test)]:
        classes={r.key:r.words[0][0]for r in group if len(r.words)>=15 and len(r.words[0])>1 and keys.get(r.key)==r.words[0][:2]}
        rows=defaultdict(list)
        for pg,ls in geo.items():
            pool=[r for r in ls if r['loc'] in cont]
            for r in ls:
                k=r['loc']
                if k not in classes:continue
                value=robust_offset(r,pool,'x')
                if value is None:continue
                rows[pg].append((k,r['y'],keys[k][1],*value))
        out[label]={typ:estimate(rows,classes,typ)for typ in ['same_page','same_next']}
    write(HOME/'matched.json',out)
    for k,xs in out.items():print(k,[(typ,{k:y for k,y in v.items()if k!='pairs'})for typ,v in xs.items()])
if __name__=='__main__':main(Path(sys.argv[1]))
