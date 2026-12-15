"""Open measured outcomes only after verifying the fixed prediction ledger."""
from seams import *
from fetch import glyph,resolve,get
from PIL import Image
import zipfile,io
assert sha(BASE/'BEFORE-INK')=='773c8066c685f55792a5560dbffcde0cf92034aceb4f271955c37c43306c63c1'
for row in (BASE/'BEFORE-INK').read_text().splitlines():
 h,n=row.split('  ');assert h==sha(BASE/n)
benchmark=json.loads((BASE/'ref.json').read_text())['benchmark']
assert benchmark['passing']
def confidence(h,dice,gaps):
 if dice<.70:return 'low_dice'
 if all(v[0]>=.75 and v[2]==0 for v in gaps):return 'wide'
 if all(v[0]<.525 for v in gaps):return 'narrow'
 return 'indeterminate'
def produce(rec):
 Z=ink.parse(triples.source(V['ZL']))
 I=ink.parse(triples.source(V['IT']))
 byline=defaultdict(list);images={}
 for r in rec:
  line,pos=r['loc'].split(':');j=int(pos)
  assert line.split('.')[0]in FACES and Z[line].letters[j-3:j+5]==r['word']
  byline[line].append((j,r['word']))
 rows={}
 with zipfile.ZipFile(glyph())as z:
  meta=ink.read_allen(z);imgs={r['image']:r for r in prepare.table(z,'pages')}
  for pg in FACES:
   im=imgs[pg];path=resolve(pg,im['sha256'])
   if path is None:path=get(C/(pg+'.jpg'),im['iiif_image'],im['sha256'])
   images[pg]=dict(url=im['iiif_image'],sha256=im['sha256'],pixels=[int(im['width']),int(im['height'])])
   photo=Image.open(path);assert list(photo.size)==images[pg]['pixels']
   raw=np.asarray(photo.convert('L'))
   with np.load(io.BytesIO(z.read('glyph-map/masks/'+pg+'.npz')),allow_pickle=False)as m:
    xy={line:(x,y.astype('int32'))for line,p,x,y in ink.groups_mask(m)if p==pg and line in byline}
   for line,req in byline.items():
    if not line.startswith(pg+'.'):continue
    src=Z[line]
    lane=None;inv=[]
    if line in I:
     t=I[line]
     inv=[t.letters[k:k+8]for k in range(len(t.letters)-7)if ink.FIGURE not in t.mark[k:k+7]]
    if line in xy:
     X,Y=xy[line];lane=ink.measure_line(X,Y,raw)
    if lane is not None:
     x0,h,dice,ch=lane
     cent,_,_=ink.anchors(src,meta,pg,Counter())
     d=np.diff(cent)
     probes=[ink.probe(ch[name],np.nan_to_num(cent,nan=-1000)-x0,h)for name in ('light','raw','dark')]
    for j,w in req:
     tag=line+':'+str(j)
     assert tag not in rows
     u=rows[tag]=dict(loc=tag,it=inv.count(w)==1)
     if lane is None:u['status']='no_lane';continue
     u.update(h=round(h,5),dice=round(float(dice),7))
     if not np.isfinite(d[j])or d[j]<max(2,.12*h)or d[j]>6*h:u['status']='unreliable_centers';continue
     x1,x2=cent[j:j+2];zsel=(X>=x1-24)&(X<=x2+24)
     y=round(float(np.median(Y[zsel])))if zsel.any()else None
     gaps=[a[j]for a in probes]
     u.update(x=[round(float(x1),2),round(float(x2),2)],y=y,blank=[int(round(g[0]*h))for g in gaps],bridge=[int(g[2])for g in gaps])
     u['status']=confidence(h,dice,gaps)
 assert len(rec)==len(rows)
 return [rows[r['loc']]for r in rec],images
def adjusted(t):
 valid=[]
 for name in benchmark['passing']:
  if name not in t.get('contrasts',{}):continue
  v=t['contrasts'][name];valid.append((v['p'],name))
 res={}
 for rank,(p,name)in enumerate(sorted(valid)):
  v=t['contrasts'][name]
  res[name]=bool(v['pass_gate']and p<=.05/(len(valid)-rank)and all(res.values()))
 return res
def main():
 pred=read('vo-prediction')
 if '--recalculate'in sys.argv:
  values,imgs=produce(pred);store('outcomes',values);dumps(BASE/'images.json',imgs)
 else:values=read('outcomes')
 flags=Counter();joined=[];classes=defaultdict(Counter)
 for r,z in zip(pred,values,strict=True):
  assert r['loc']==z['loc'];s=z['status'];flags[s]+=1;classes[r['block']][s]+=1
  if s in ('wide','narrow'):joined.append(dict(r,answer=int(s=='wide'),it=z['it']))
 print('quality:',flags)
 ans={'all':evaluate(joined),'IT_letters_only':evaluate([r for r in joined if r['it']]),'quality':dict(flags),'byblock':{n:dict(q)for n,q in classes.items()}}
 ans['confirmatory']=adjusted(ans['all'])
 print('confirmed:',ans['confirmatory'])
 dumps(BASE/'scores.json',ans)
if __name__=='__main__':main()
