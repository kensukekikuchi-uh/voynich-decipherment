"""Preselected native-image probes. No photo data or crops exported in the packet."""
from fetch import *
assert sha(U/'prepare.py')=='01f2692f2df2cd466f7b6ed1cb7cf04e4a07534f25872830c730f5b7132c58c2'
def rounded(x):
 return round(float(x),6)
def probe(row,ZL,meta,z,files,side):
 ref=row[side];loc=ref['loc'];pg=loc.split('.')[0];t=ZL[loc];letters=row['letters']
 start=t.index.index(tuple(ref['first']));stop=t.index.index(tuple(ref['last']))+1
 assert t.letters[start:stop]==letters
 cuts=sorted(set(row['left']['cuts'])|set(row['right']['cuts']))
 u=dict(loc=loc,first=start+1,last=stop,IT=row['IT'][side]['samecuts'],intervals=[])
 if loc not in files:return dict(u,why='no_photo_or_anchors')
 path,dy=files[loc];photo=Image.open(path);raw=np.asarray(photo.convert('L'))
 with np.load(io.BytesIO(z.read('glyph-map/masks/'+pg+'.npz')),allow_pickle=False)as m:
  xy=next(((x,y.astype('int32')-dy)for mark,ph,x,y in ink.groups_mask(m)if mark==loc and ph==pg),None)
 if xy is None:return dict(u,why='no_lane')
 X,Y=xy
 if min(Y)<44 or max(Y)>=raw.shape[0]-44:return dict(u,why='strip_too_narrow')
 cent,_,_=ink.anchors(t,meta,pg,Counter())
 lane=ink.measure_line(X,Y,raw)
 if lane is None:return dict(u,why='no_lane')
 x0,h,dice,gs=lane
 e={k:ink.probe(group,np.nan_to_num(cent,nan=-1000)-x0,h)for k,group in gs.items()}
 u.update(dice=rounded(dice),h=rounded(h),laneY=rounded(np.median(Y)+dy),why='ok' if dice>=.7 else 'low_dice')
 if np.isfinite(cent[start])and np.isfinite(cent[stop-1])and cent[stop-1]>cent[start]:
  a,b=cent[start],cent[stop-1]
  u['extent']=[rounded(a),rounded(b)]
  pick=Y[(X>=a-35)&(X<=b+35)]
  if len(pick):
   x,y,x1,y1=max(0,int(a)-40),max(0,int(pick.min()-.65*h)),min(photo.width,int(b)+41),min(photo.height,int(pick.max()+.65*h)+1)
   u['crop']=[x,y+dy,x1-x,y1-y];u['localY']=rounded(np.median(pick)+dy)
   if '--view'in sys.argv:photo.crop((x,y,x1,y1)).save(C/('adj-view-'+loc+'.png'))
 for cut in cuts:
  idx=start+cut-1;spaced=cut in ref['cuts'];assert int(spaced)==t.mark[idx]
  g=dict(cut=cut,interval=letters[cut-1]+'|'+letters[cut],changed=cut in row['delta'],spaced=spaced,studied=False)
  u['intervals'].append(g);l,r=cent[idx:idx+2]
  if not np.isfinite(r-l)or r-l<max(2,.12*h)or r-l>6*h:g['why']='unreliable_centers';continue
  g['x']=[rounded(l),rounded(r)];g['blanks']=[]
  for k in ('light','raw','dark'):
   gap,weak,bridge,span=e[k][idx];g['blanks'].append(dict(contrast=k,gap=rounded(gap),px=int(round(gap*h)),bridge=int(bridge)))
  if dice<.7:g['why']='low_dice';continue
  if all(g0['gap']>=.75 and not g0['bridge']for g0 in g['blanks']):status='wide'
  elif all(g0['gap']<.525 for g0 in g['blanks']):status='narrow'
  else:status='borderline'
  g.update(studied=True,status=status,support=(status==('wide'if spaced else'narrow')))
 return u
def run():
 files=imagepaths();a=ink.parse(triples.source(V['ZL']));results=[]
 with zipfile.ZipFile(glyph())as z:
  meta=ink.read_allen(z)
  for cls,rows in Z['ZL']['budget'].items():
   for r in rows:
    L,R=[probe(r,a,meta,z,files,side)for side in ('left','right')];items=(L,R);good=all(g['why']=='ok'for g in items)
    o=dict(selection=cls,letters=r['letters'],lag=r['lag'],changed=r['delta'],left=L,right=R,IT=all(g['IT']for g in items),whole=r['mode']=='whole')
    if good and r['lag']==1 and all('extent'in g for g in items):
     x,y=L['extent'];u,v=R['extent']
     dh=L['h']+R['h'];dx=abs((x+y-u-v)*.5);over=max(0,min(y,v)-max(x,u))/min(y-x,v-u)
     o['geometry']=dict(offset_px=rounded(dx),offset_h=rounded(2*dx/dh),overlap=rounded(over),sameX=bool(over>=.75 and dx<=dh))
    if r['delta']:
     changed=[t for g in items for t in g['intervals']if t['changed']]
     assert len(changed)==len(r['delta'])*2
     o['all_changed_supported']=all(t.get('support',False)for t in changed)
    results.append(o)
    print(cls,r['letters'],o.get('geometry'),o.get('all_changed_supported'),o['IT'])
    for g in items:print(g['loc'],g.get('dice'),g.get('h'),g.get('crop'),[(d['interval'],[b['px']for b in d.get('blanks',[])],d.get('status','-'))for d in g['intervals']])
 s=json.dumps(results,sort_keys=True,indent=1)+'\n';out=P/'photo.json'
 if '--make'in sys.argv:out.write_text(s)
 else:assert out.read_text()==s
if __name__=='__main__':run()
