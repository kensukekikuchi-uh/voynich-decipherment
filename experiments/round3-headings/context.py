"""Follow-up: overhang, raw component distance and margin geometry. See MARGIN.md and CLEARANCE.md."""
from score import *
from PIL import Image
from statistics import median
import urllib.request,hashlib
from itertools import combinations
PICTURE='https://piers.chass.ncsu.edu/media/images/manuscripts/B/F/folios/B_F1V.JPG'
PHASH='0c992449f084ee5a1f2062bc9b6fec3c1e2e4c14fdf949d0d1339c44adcd4b44'
def paraph(path):
    if not path.exists():
        b=urllib.request.urlopen(PICTURE,timeout=90).read()
        if hashlib.sha256(b).hexdigest()!=PHASH:raise ValueError('PPEA image changed')
        with path.open('xb')as f:f.write(b)
    check(path,PHASH);b=np.asarray(Image.open(path),int);r,g,h=b.transpose((2,0,1))
    red=(r-g>38)&(r-h>32)&(r>108)&(g<145)
    black=(r<117)&(g<100)&(h<105)&(r-g<35)
    def left(m,y):return int(np.flatnonzero(m[y-12:y+13,205:365].sum(0)>=4).min()+205)
    ans=[]
    for y,neighbors in [(323,[200,243,282,365,412,449]),(1003,[923,957,1044,1082,1120]),(1738,[1596,1642,1685,1783])]:
        a=left(red,y);b=left(black,y);m=median([left(black,q)for q in neighbors])
        ans.append(dict(y=y,red_x=a,text_x=b,neighbor_text_x=m,red_minus_neighbor=a-m,black_minus_neighbor=b-m))
    return ans
def open_data(file):return json.loads(gzip.decompress((HOME/file).read_bytes()))
def summarize(rows,mode='raw'):
    r=[x[mode]for x in rows if x[mode]['valid'] and x[mode]['component_gap']is not None]
    ds=[x['component_gap']for x in r]
    if not ds:return dict(n=0)
    return dict(n=len(r),q25_50_75=np.quantile(ds,[.25,.5,.75]).tolist(),n_ge0525=sum(x>=.525 for x in ds),
        n_shared=sum(a['shared']for a in r),n_band=sum('bandsep'in a for a in r),n_band_clear=sum(a.get('bandsep',False)for a in r))
def robust_offset(r,pool,xname):
    key=xname+'1';other=xname+'2'
    if r[key]is None or r[other]is None:return
    arr=sorted((q for q in pool if q['loc']!=r['loc']and q[key]is not None),key=lambda q:abs(q['y']-r['y']))[:8]
    if len(arr)<4:return
    dt=[(q[key]-t[key])/(q['y']-t['y'])for q,t in combinations(arr,2)if abs(q['y']-t['y'])>5]
    if not dt:return
    slope=median(dt);base=median(q[key]+(r['y']-q['y'])*slope for q in arr)
    return [(r[key]-base)/r['h'],(r[other]-base)/r['h']]
def offsets(cases):
    if not cases:return dict(n=0)
    first,second=zip(*cases)
    return dict(n=len(cases),first_q25_50_75=np.quantile(first,[.25,.5,.75]).tolist(),second_q25_50_75=np.quantile(second,[.25,.5,.75]).tolist(),
       first_out_by_half=sum(d<=-.5 for d in first),second_out_by_half=sum(d<=-.5 for d in second),
       closer_first=sum(abs(a)<abs(b)for a,b in cases),median_absolute_first=median(map(abs,first)),median_absolute_second=median(map(abs,second)))
def main(D,P):
    v=D/'ZL3b-n.txt';a,_,_=vms(v);fit,test,s=assign(a['Q20'],'Q20')
    split=s['groups'];groups=getgroups();cts=open_data('clearance.json.gz')['rows'];geo=open_data('margins.json.gz')
    raw=check(v,IVTFF['ZL3b-n.txt']).read_text('latin1').splitlines()
    cont={m[1]for l in raw if (m:=re.fullmatch(r'<(f[0-9]+[rv]\.[0-9]+),.P0>\s*(.*)',l))and '<%>'not in m[2]}
    folds=lambda pg:split[groups[pg]['bifolium']]
    out={'PPEA_paraph':paraph(P)}
    for phase,data in [('fit',fit),('test',test)]:
        keys={r.key:r.words[0][:1]for r in data if len(r.words)>=15}
        S={k for k,u in keys.items()if u=='p'}
        allrows=[r for r in cts if folds(r['loc'].split('.')[0])==phase]
        ct={k:[r for r in allrows if r['kind']==k] for k in ['inside','between']}
        for letter in ['p','t']:
            ct[letter]=[r for r in allrows if r['kind']=='first' and keys.get(r['loc'])==letter and r['chars'][0]==letter]
        found=set(r['loc']for r in ct['p'])
        out[phase]={'clearance':{k:{mode:summarize(items,mode)for mode in ['raw','dark','light']}for k,items in ct.items()},
                    'residual_missing':sorted(S-found),
                    'above_cutoff_p':[r['loc']for r in ct['p']if r['raw']['component_gap'] is not None and r['raw']['component_gap']>=.525]}
        margins={}
        for typ in ('x','extent'):
            buckets=defaultdict(list)
            for pg,ls in geo.items():
                if folds(pg)!=phase:continue
                pool=[r for r in ls if r['loc']in cont]
                for r in ls:
                    key=r['loc'];value=robust_offset(r,pool,typ)
                    if value is None:continue
                    if key in cont:buckets['continuation'].append(value)
                    elif key in keys:
                        if keys[key]=='p' and key not in found:continue
                        buckets[keys[key] if keys[key]in ['p','t']else 'other'].append(value)
                        if keys[key]=='p':buckets['p_'+groups[pg]['bifolium']].append(value)
            margins[typ]={k:offsets(vs)for k,vs in buckets.items()}
        out[phase]['margins']=margins
    write(HOME/'context.json',out)
    print('p test',out['test']['clearance']['p'])
    for kind,ds in out['test']['margins'].items():
        for k,r in ds.items():
            if '_'not in k:print(kind,k,r['n'],round(r['first_q25_50_75'][1],2),round(r['second_q25_50_75'][1],2),r['closer_first'])
    print(out['PPEA_paraph'])
if __name__=='__main__':
    data=Path(sys.argv[1]);main(data,Path(sys.argv[2])if len(sys.argv)>2 else data/'F1v.jpg')
