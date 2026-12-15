"""Post hoc whole-line contrasts among the exact same pages and forms; not fresh tests."""
from map import *
def analyse():
    d=examples();b=json.loads((D/'boxes.json').read_text())
    src={s:pull(s)for s in SRC};meta,anchors=readmap(b)
    details=[];extra=[];error=[];within=Counter()
    for g in d['matched']:
        p=g['page'];start=g['label']['no'];page=meta[p]
        wid=int(page['width']);hgt=int(page['height'])
        box=b[p]['rows'];base=g['base'];L=box[str(start)]['word_roi'][0]/wid
        for r in g['body']:
            i=r['no'];x,y,X,Y=box[str(i)]['word_roi'];qx=x/wid
            v=anchors[p].get((i,1));e=None;z=r['unanimous'] and g['label']['unanimous']
            if v and v[0]==r['versions']['ZL']:
                e=round(math.hypot((x+X)*.5-v[1],(y+Y)*.5-v[2]),2)
                if z:error.append(e)
            prior={s:t.get((p,i-1),dict(vals=['?']))['vals'][-1][-1:]for s,t in src.items()}
            details.append(dict(page=p,label=start,body=i,four_agree=z,
                  prior_locus_end=prior,paragraph_start=r['paragraph_start'],
                  label_left=round(L,4),body_left=round(qx,4),dx=round(abs(L-qx),4),
                  distance_from_map_center_px=e))
        # All post-opening same-row paired contrasts; require an agreed word at the same
        # token index in four sources, not necessarily agreement on unrelated words.
        coord=locate(p,src['VT']);T=np.array(b[p]['registration']['fitted'])
        for (a,i),r in src['ZL'].items():
            if a!=p or r['typ']!='P0' or r['hand']!=g['hand']:continue
            row=[]
            for j,w in enumerate(r['vals'],1):
                if j<2 or w not in (base,'q'+base):continue
                if not all((p,i)in t and t[p,i]['vals'][j-1:j]==[w]for t in src.values()):continue
                row.append((j,w));within[(p,base,w)]+=1
            if len({w for j,w in row})<2:continue
            rect=[]
            for j,w in row:
                term,(u,v,l,h)=coord[i,j];assert w==term
                rect.extend([[r,s,1]for r in(u,u+l)for s in(v,v+h)])
            z=np.array(rect)@T
            x,y=np.maximum(0,np.floor(z.min(0)).astype(int)-[60,36])
            X,Y=np.minimum([wid,hgt],np.ceil(z.max(0)).astype(int)+[60,36])
            area=list(map(int,[x,y,X-x,Y-y]))
            u=b[p]['iiif'].replace('full/full',','.join(map(str,area))+'/full')
            extra.append(dict(page=p,number=i,label=start,terms=row,estimate_crop=area,iiif=u))
    put(dict(contrasts=details,mid_row_contrasts=extra,
        locations_within_rows_same_index_not_first=[dict(page=p,normalized=base,form=w,n=n)
                    for(p,base,w),n in sorted(within.items())],
        rows_with_4way_agreement_and_ink_center=len(error),
        center_distance_median_on_agreeing=round(float(np.median(error)),2)),
        'context.json')
    print('Ink map corroboration',len(error), min(error),max(error))
    print('Inside same rows:',extra)
if __name__=='__main__':analyse()
