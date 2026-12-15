"""Photo checks. Carrier mask data attribution: Ryan Allen, Voynich Manuscript
Glyph Map, 2026-11-22 https://ryanallen.com/voynich/ (CC BY 4.0).
Angular summaries from word boxes adapted for the present diagnostic. Many
boxes are auto placements; not asserted to be independent manual readings.
No need to distribute the photos or corpus. See READERS.md for pilot limits."""
from stations import *
import csv,io,math,numpy as np
from PIL import Image
def angular(a,b):return abs((a-b+180)%360-180)
def main():
    source=Path(os.environ.get('VOY_GLYPH',str(src)))/'glyph.zip'
    photo=Path(os.environ.get('VOY_PLATE',str(src)))/'f69v+f70r.jpg'
    for p in (source,photo):
        digest=next(r.split()[2]for r in Path('sources.txt').read_text().splitlines()if r.split()[1]==p.name)
        assert sha(p.read_bytes())==digest
    g=defaultdict(list); masks={}
    with zipfile.ZipFile(source)as z:
        for r in csv.DictReader(io.StringIO(z.read('glyph-map/words.tsv').decode()),delimiter='\t'):
            if r['page'] not in ('f70r1','f69v'):continue
            box=[int(r['ink_'+a])for a in ('x0','y0','x1','y1')]
            n=int(r['locus'].split('.')[1])
            if r['page']=='f69v' and n>=4:g[n].append(box)
            if r['word_id'] in ('f70r1.15.w1','f70r1.6.w2','f70r1.13.w1','f70r1.13.w11'):masks[r['word_id']]=[r['trust'],box]
    assert len(g)==21 and len(masks)==4
    pts=np.array([np.array(g[k]).reshape(-1,2).mean(0)for k in sorted(g)])
    center=np.linalg.lstsq(np.c_[2*pts,np.ones(len(pts))],(pts*pts).sum(1),rcond=None)[0][:2]
    full=np.unwrap(np.arctan2((pts-center)[:,0],-(pts-center)[:,1]))
    assert (np.diff(full)>0).all() and full[-1]-full[0]<math.tau
    deg={k:round(float(np.rad2deg(v)%360),2)for k,v in zip(sorted(g),full)}
    inferred=np.rad2deg(np.interp(np.arange(4,32),sorted(g),full))%360
    stamps=re.findall(r'^<f69v\.(\d+),@Ri>\s*<!(\d\d):(\d\d)>',(iv/'ZL3b-n.txt').read_text('latin1'),re.M)
    assert len(stamps)==28
    clock={int(n):(int(h)*30+int(m)/2)%360 for n,h,m in stamps}
    rd=json.loads(Path('READERS.json').read_text())
    supp=zipfile.ZipFile(src/'m30supp6.zip').read('supplementary/COSMO_EXHAUSTIVE_ANALYSIS.md').decode().splitlines()
    table={}
    for r in supp[451:473]:
        t=r.split('|');q=t[3].lower().strip()
        if 'blue' in q or 'green'in q:table[int(t[1].strip()[1:])]='B'if'blue'in q else'G'
    assert len(table)==13
    K6=[5,8,12,21,22,23]
    report={'center':center.tolist(),'angle_where_mapped':deg,'ZL_clock_angle':clock,'color_claims':table,'f70r1_sample_boxes':masks}
    for name,t in rd.items():
        a=t['degrees'];c=t['main']; assert len(a)==len(c)==28
        def register(angles):
            # Map ZL4 to s, then increase one position per ZL row.
            errs=[(sum(angular(y,a[(start+d*(k-4))%28]) for k,y in angles.items())/len(angles),start,d) for d in (1,-1)for start in range(28)]
            return sorted(errs)
        def summ(start,d):
            comp={n:c[(start+d*(n-1))%28]for n in table}
            return {'observed_for_K6':''.join(comp[n]for n in K6),'observed_all13':comp,
                    'correct13':sum(comp[i]==v for i,v in table.items()),'uncertain13':sum(x=='?' for x in comp.values())}
        geo=register(deg);st=register(clock)
        best=geo[0][1];direction=geo[0][2]
        # For old H L1, clockwise offset +3 from ZL4 => ZL7.
        assert (best,direction)==st[0][1:]
        r=report[name]={'anglefit_mean_error_deg_start0_direction':geo[:2],'clockfit_mean_error_deg_start0_direction':st[:2],
                'printed_CCW':summ(27,-1),'printed_other_side':summ(0,-1),'measured':summ((best+direction*3)%28,direction)}
        r['target_arrays1']=[]
        for n in K6:
            z=4+(n+2)%28; pos=(best+direction*(z-4))%28
            r['target_arrays1'].append({'H':n,'IV':z,'ZL_clock_deg':clock[z],'box_or_null':deg.get(z),'inspection_angle_not_box_when_null':round(float(inferred[z-4]),2),'shaft1':pos+1,'reader_angle':a[pos],'main':c[pos]})
    # Quantitative support diagnostic, AFTER looking at bands/thresholds.
    # B-R from manuscript color JPEG; no calibration of chemistry or age.
    patch=np.asarray(Image.open(photo).crop((1191,1028,2591,2428)).convert('RGB'),int)
    bands=[]
    for lo,hi in [(282,360),(340,380),(360,401)]:
        rad=np.arange(lo,hi)[:,None];th=np.deg2rad(np.arange(360))[None,:]
        pix=patch[np.rint(700-np.cos(th)*rad).astype(int),np.rint(700+np.sin(th)*rad).astype(int)]
        signal=np.median(pix[:,:,2]-pix[:,:,0],axis=0)
        ticks=np.where(signal>10)[0]
        runs=[r.tolist()for r in np.split(ticks,np.where(np.diff(ticks)>1)[0]+1)]
        if runs[0][0]==0 and runs[-1][-1]==359:runs=[runs[-1]+runs[0]]+runs[1:-1]
        runs=[[p[0],p[-1]]for p in runs if len(p)>=4]
        bands.append([lo,hi,runs])
    report['median_blue_minus_red_gt10_at_least4deg']=bands
    Path('geometry.json').write_text(json.dumps(report,indent=1)+'\n')
    for n in rd:print(n,report[n]['anglefit_mean_error_deg_start0_direction'],{k:(report[n][k]['correct13'],report[n][k]['observed_for_K6'])for k in ('printed_CCW','printed_other_side','measured')})
    print('names',masks.keys(),len(table))
if __name__=='__main__':main()
