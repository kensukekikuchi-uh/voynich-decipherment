"""Can labels identify their own adjacent paragraph better than other paragraphs of the SAME panel?
Also stress-test label recognition against within-line position. See README-ja.md.
"""
from visual_roles import *
# Every quartet: first and last locus of lateral label group; first and last locus of nearby paragraph.
# Chosen from layout before running local tests; f88r.15 "okol" seen in .19 prior to design.
# f89r2 has four label groups and three paragraphs. Last group is not assigned.
# f102r1/2 and f100v/101r/101v excluded: insufficient paired paragraph/label groups on panel.
ROWS={'88r':[(1,6,7,11),(12,17,18,22),(23,25,26,31)],
'88v':[(1,5,6,10),(11,14,15,20),(27,30,21,26)],
'89r1':[(1,5,6,10),(11,14,15,18),(24,27,19,23)],
'89r2':[(1,5,6,8),(9,11,12,15),(16,21,22,28)],
'89v2':[(1,6,7,10),(11,14,15,18),(23,28,19,22)],
'89v1':[(1,4,5,12),(21,24,13,20)],
'99r':[(1,14,15,18),(19,27,28,31),(32,40,41,44),(45,46,47,52)],
'99v':[(1,9,10,13),(14,20,21,24),(25,31,32,35),(36,36,37,43)],
'100r':[(1,11,12,15),(16,21,22,27)],
'102v2':[(1,16,17,23),(24,29,30,39)],
'102v1':[(1,6,7,14),(15,18,19,24)]}
def row_data(t):
    meta,loc,para,labels=corpus(t)
    out=[]
    for pp,rows in ROWS.items():
        p='f'+pp
        for ri,(a,b,c,d) in enumerate(rows,1):
            ls=[(i,loc[p,i][0],''.join(loc[p,i][1])) for i in range(a,b+1) if (p,i) in loc and loc[p,i][1] and loc[p,i][0] in ('Lf','Lc')]
            if p=='f99v' and ri==4:ls.append((44,'Lf',''.join(loc[p,44][1])))
            ws=[w for j in range(c,d+1) for w in loc[p,j][1]]
            assert all(loc[p,j][0].startswith('P') for j in range(c,d+1))
            out.append((p,ri,ls,ws,meta[p]['Q'],(c,d)))
    return out
def ordered(A):
    # Highest average monotone one-to-one assignment similarity of all labels to a subsequence of words.
    L,T=A.shape
    if L>T:return 0.
    d=A[0].copy()
    for x in A[1:]:
        d=x+np.r_[-np.inf,np.maximum.accumulate(d)[:-1]]
    return np.max(d)/L
def run_local(rows,kind,para,skip_amb=False):
    tt=defaultdict(list)
    for p,ri,ls,ws,q,txt in rows:
        if skip_amb and (p in ('f88r','f89r2') or txt[0]<ls[0][0] or (p=='f99v' and ri==4)):continue
        l=[w for i,r,w in ls if r==kind and w]
        if l:tt[p].append((p,ri,l,ws))
    tt={k:v for k,v in tt.items() if len(v)>1}
    rows=[z for v in tt.values() for z in v]
    n=len(rows);idf=idfs(para,'ng')
    stats_names=['equals_per_label','stem_per_label','first_word','best_word','ngram_cosine','ordered','reverse_ordered']
    x=np.zeros((n,n,len(stats_names)));exact=[]
    for i,(p,ri,L,_) in enumerate(rows):
        for j,(q,rj,_,W) in enumerate(rows):
            if p!=q:continue
            v=np.asarray([link_stats([w],W) for w in L])
            cm=cos(vector(L,idf,'ng'),vector(W,idf,'ng'))
            M=np.asarray([[ed(pack(l),pack(w)) for w in W] for l in L])
            x[i,j]=[v[:,1].sum(),v[:,4].sum(),v[:,2].mean(),v[:,3].mean(),cm,ordered(M),ordered(M[::-1])]
            for w in sorted(set(L)&set(W)):exact.append(dict(page=p,labels=ri,para=rj,w=w,on_target=ri==rj))
    a=permute(x,[z[0] for z in rows],stats_names,seed=41015,nsim=19999)
    return dict(panels=len(tt),rows=n,labels=sum(len(z[2]) for z in rows),tests=a,exact=exact)
def role_by_position(t):
    meta,loc,para,labels=corpus(t);teams={'O':[],'S':[]}
    for (p,i),(r,ws,raw) in loc.items():
        if meta[p].get('I')!='P':continue
        if r=='Lf':
            if len(ws)!=1 or re.search(r'[,.?@\[\]]',re.sub(r'<[^>]+>','',raw)):continue
            teams[meta[p]['Q']].append((p,ws[0],1,'L'))
        if r.startswith('P'):
            for j,w in enumerate(ws):
                position='alone' if len(ws)==1 else 'line_start' if j==0 else 'line_end' if j==len(ws)-1 else 'middle'
                teams[meta[p]['Q']].append((p,w,0,position))
    def test(a,b):
        yy=np.asarray([y for p,w,y,k in b])
        grp=np.asarray([p+':'+str(len(pack(w))) for p,w,y,k in b]);pos=np.asarray([k for p,w,t,k in b])
        results={}
        # Fit a full model and an ablation omitting first AND last packed units.
        for mode in ('full','no_ends','ends_only','first','last'):
            def fe(w):
                w=pack(w)
                if mode=='no_ends':return w[1:-1]
                if mode=='ends_only':return w[0]+'_'+w[-1]
                if mode=='first':return w[0]
                if mode=='last':return w[-1]
                return w
            sc=fit([fe(w) for p,w,y,k in a],[fe(w) for p,w,y,k in b])([y for p,w,y,k in a])
            results[mode]={}
            for k in ('all','line_start','middle','line_end','alone'):
                c=(pos=='L')|(pos==k)|(k=='all')
                results[mode][k]=cmauc(sc[c],yy[c],grp[c])
        return results
    return {'Q15_to_Q19':test(teams['O'],teams['S']),'Q19_to_Q15':test(teams['S'],teams['O'])}
def main(t):
    rows=row_data(t)
    ans={'line_position':role_by_position(t)}
    para=corpus(t)[2]
    with open(ROOT/(t+'-groups.csv'),'w',encoding='utf-8-sig') as f:
        c=csv.writer(f);c.writerow(['panel','group','label_loci','fragment_labels','container_labels','paragraph_loci','words'])
        for p,ri,ls,ws,q,txt in rows:
            c.writerow([p,ri,';'.join(str(i) for i,r,w in ls),';'.join(w for i,r,w in ls if r=='Lf'),';'.join(w for i,r,w in ls if r=='Lc'),'-'.join(map(str,txt)),len(ws)])
    for kind in ('Lf','Lc'):
        for q in ('O','S','all','robust'):
            keep=[z for z in rows if q in ('all','robust') or q==z[4]]
            ans[kind+'_'+q]=run_local(keep,kind,para,skip_amb=q=='robust')
            a=ans[kind+'_'+q]
            print(t,kind,q,a['panels'],a['rows'],a['labels'],[(v['z'],v['p_maxT']) for v in a['tests'].values()])
    json.dump(ans,open(ROOT/(t+'-local.json'),'w'),indent=2,default=float)
if __name__=='__main__':
    for t in DIGEST:main(t)
