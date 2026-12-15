from sources import BASE
import numpy as np,json
def run():
    d=json.loads((BASE/'segments.json').read_text())
    out={}
    for key,pts in d['pixel_traces'].items():
        data=np.array(pts,dtype='float64')
        angle=int(key[4:])-5+data[:,0]/24
        r=1089-data[:,1]*(574/432)
        X=d['image_seed'][0]+r*np.sin(np.deg2rad(angle))
        Y=d['image_seed'][1]-r*np.cos(np.deg2rad(angle))
        a=np.column_stack([X,Y])
        mean=a.mean(axis=0)
        u,s,v=np.linalg.svd(a-mean)
        ix=(a-mean)@v[-1,:]
        out[key]=dict(points_xy=a.tolist(),straight_line_orthogonal_RMS=float(np.sqrt(np.mean(ix**2))),track_length_px=float(np.ptp((a-mean)@v[0,:])),
                      note='Manual points; straightness is consistent with a ruled line, not proof a straightedge was employed')
    g=d['tick_local_centers_deg']
    ticks=np.diff(g[0]+g[1])
    def stat(w):return (float(w.min()),float(w.max()),float(w.mean()))
    w=np.r_[ticks[:3],ticks[4:]]
    (BASE/'segment-results.json').write_text(json.dumps(dict(traces=out,tick_local_gaps_deg=ticks.tolist(),
        tick_within_min_max_mean=stat(w),tick_between_gap=float(ticks[3]),ratio_between_to_within_average=float(ticks[3]/w.mean()),
        notes='Sampling limited to visible groups. Missing/worn pen strokes cannot be excluded.'),indent=2,sort_keys=True)+'\n')
    print({k:(round(x['straight_line_orthogonal_RMS'],2),round(x['track_length_px'],2)) for k,x in out.items()},ticks)
if __name__=='__main__':run()
