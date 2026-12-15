"""Raw-blanks test. Full row centerlines supplied by glyph-map, no per-letter masks in raw imagery."""
from pathlib import Path
import sys,os,zipfile,json,io,math,subprocess,collections,hashlib
from collections import Counter
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent; U=P.parent/'round2-units'; F=P.parent/'round5-face-repeat'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'before.md')=='86982c8a3142a27028c51004a30d82e860c79eb1910e2104c90c5b8fd0ac2c86'
assert sha(U/'ink.py')=='a9ccd5a67b3548350e65a3aa18b24ba0d575300b85fd1bdb2b84a43eacf0aa84'
assert sha(U/'prepare.py')=='01f2692f2df2cd466f7b6ed1cb7cf04e4a07534f25872830c730f5b7132c58c2'
sys.path[:0]=[str(U),str(F)]
import ink,prepare,triples
C=triples.C
TGT={'f78r.18':'o,l,chedy.qokain','f80r.15':'olchedy.qokain','f80r.16':'ol.chedy.qokain','f80v.31':'ol.chedy.qokain'}
SHEETS='f75r f75v f76r f76v f77v f79r f79v f81r f81v f82r f82v f83r f83v f84r'.split()
BASE='https://collections.library.yale.edu/iiif/2/'
band={
 'f78r':(1300,'1006214/0,1300,2793,340/full','86f45f9ec0422c235f1f70e53e5cd2f81f21277e5785616ceadea0e5e5f100e6'),
 'f80v':(2160,'1006219/0,2160,2837,375/full','ba401907b8b407d57b8129be9648ab31fe566eed62bc1dcdbb82ba06dca0c825')}
def obtain(n,url,key,extras=()):
 for f in (C/n,*extras):
  if f.is_file()and sha(f)==key:return f
 if '--fetch'not in sys.argv:raise FileNotFoundError(n)
 C.mkdir(parents=True,exist_ok=True)
 if not url.startswith((BASE,'https://ryanallen.com/voynich/glyph-map/')):raise ValueError(url)
 b=subprocess.check_output(['curl','-fsSL','--max-time','280','--retry','2','--max-filesize','180000000',url])
 assert hashlib.sha256(b).hexdigest()==key
 with (C/n).open('xb')as h:h.write(b)
 return C/n
def fetch_photo(pg,row):
 if pg in band:
  offset,s,key=band[pg];fn=pg[1:]+'-band.jpg';q=obtain(fn,BASE+s+'/0/default.jpg',key)
 else:
  fn=pg+'.jpg';offset=0;q=obtain(fn,row['iiif_image'],row['sha256'],[Path('/tmp/vm-units/raw')/fn,prepare.DATA/'raw'/fn])
 raw=np.asarray(Image.open(q).convert('L'))
 assert raw.shape[1]==int(row['width'])
 return raw,offset
def ratio(z):
 t=[z[k]for k in ('raw','dark','light')]
 if all(a['gap']>=.75 and a['bridge']==0 for a in t):return 'wide'
 if all(a['gap']<.525 for a in t):return 'narrow'
 return 'borderline'
def cutoff(z):
 return 'gap' if z['raw']['gap']>=.525 else 'no_gap'
def measure():
 A=ink.parse(triples.source('ZL3b-n.txt'));B=ink.parse(triples.source('IT2a-n.txt'))
 t=obtain('glyph.zip',prepare.MAPURL,prepare.MAPSHA,[Path('/tmp/vm-units/glyph.zip'),prepare.MAP])
 with zipfile.ZipFile(t)as z:
  meta=ink.read_allen(z);pages={r['image']:r for r in prepare.table(z,'pages')}
  result=[];checks=[];count=Counter()
  for pg in SHEETS+['f78r','f80r','f80v']:
   actual=pg not in SHEETS
   raw,dy=fetch_photo(pg,pages[pg]);sname='glyph-map/masks/'+pg+'.npz'
   lines={}
   with np.load(io.BytesIO(z.read(sname)),allow_pickle=False)as mask:
    for loc,ph,x,y in ink.groups_mask(mask):
     if ph==pg and loc.startswith(pg+'.'):lines[loc]=(x,y.astype('int32')-dy)
   for loc,L in A.items():
    if not loc.startswith(pg+'.')or L.hand!='2' or (actual and loc not in TGT):continue
    it,whole=ink.aligned(L,B.get(loc));s=L.letters
    if actual:
     term='olchedyqokain'
     assert s.count(term)==1
     ia=s.index(term)
     assess=[(ia+j,key)for j,key in ((0,'o|l'),(1,'l|c'),(6,'y|q'))]
    else:
     assess=[(i,'l|c')for i in range(1,len(s)-2)if s[i:i+2]=='lc'and '?'not in s[i-1:i+3]
        and all(u not in (ink.FIGURE,ink.UNKNOWN)for u in L.mark[i-1:i+2])
        and L.mark[i]in (0,1) and it[i]==L.mark[i]]
    if not assess:continue
    lane=None;centers,_,_=ink.anchors(L,meta,pg,count)
    if loc in lines:
     X,Y=lines[loc]
     if Y.min()>=44 and Y.max()<raw.shape[0]-44:
      lane=ink.measure_line(X,Y,raw)
    if lane is not None:
     x0,h,dice,imgs=lane
     d=np.diff(centers);safe=np.nan_to_num(centers,nan=-1000)-x0
     channels={k:ink.probe(group,safe,h)for k,group in imgs.items()}
    for i,kind in assess:
     four=s[max(0,i-1):i+3];seven=s[max(0,i-1):i+6]
     u=dict(locus=loc,page=pg,position=i+1,interval=kind,zl=L.mark[i],it=int(it[i]),whole=whole,word=L.index[i][0],j=L.index[i][1],
              context4=four,context7=seven)
     if actual:u.update(published=TGT[loc])
     if lane is None:u['why']='no_lane'
     elif not np.isfinite(d[i])or d[i]<max(2,.12*h)or d[i]>6*h:u['why']='no_usable_center_interval'
     else:
      u['centers']=np.round(centers[i:i+2],2).tolist();u['height']=round(h,4);u['dice']=round(dice,4)
      for k,v in channels.items():
       gap,weak,bridge,span=v[i]
       u[k]=dict(gap=round(float(gap),6),px=int(round(h*gap)),bridge=int(bridge))
      u['why']='low_dice'if dice<.7 else 'ok'
      if u['why']=='ok':
       u['at_525']=cutoff(u);u['support']=ratio(u)
     (checks if actual else result).append(u)
  assert {r['locus']for r in checks}==set(TGT) and len(checks)==12
  return checks,result
def table(pool):
 eligible=[r for r in pool if r['why']=='ok']
 values=[[a for a in eligible if a['zl']==i]for i in (0,1)]
 leaves=[len({r['page'][:-1]for r in cls})for cls in values];n=list(map(len,values))
 sens=acc=auc=None
 if all(values):
  sens=[sum((r['at_525']=='gap')==bool(i)for r in cls)/len(cls)for i,cls in enumerate(values)]
  acc=round(sum(sens)/2,5)
  auc=round(sum((x['raw']['gap']>y['raw']['gap'])+.5*(x['raw']['gap']==y['raw']['gap'])for x in values[1]for y in values[0])/math.prod(n),5)
  sens=[round(x,5)for x in sens]
 return dict(candidate_counts=[sum(r['zl']==i for r in pool)for i in (0,1)],why=dict(Counter(r['why']for r in pool)),
        n=n,leaves=leaves,accuracy_by_class=sens,balanced=acc,auc=auc,support=[dict(Counter(r['support']for r in cls))for cls in values],
        numeric_pass=bool(min(n)>=5 and min(leaves)>=3 and acc>=.8 and auc>=.8))
def main():
 checks,pool=measure()
 summaries={}
 for name,k in [('ol|ch',lambda u:u['context4']=='olch'),('ol|chedy',lambda u:u['context7']=='olchedy'),('l|c',lambda u:True)]:
  cls=[u for u in pool if k(u)]
  summaries[name]=dict(all=table(cls),without76r=table([r for r in cls if r['page']!='f76r']),whole=table([r for r in cls if r['whole']]))
 print('Targets in key, gap classified only when all quality requirements hold')
 for row in checks:
  print(row['locus'],row['interval'],row['why'],row.get('dice'),row.get('height'),[row.get(k,{}).get('gap')for k in ('light','raw','dark','mask')],row.get('at_525'),row.get('support'))
 for k,d in summaries.items():print(k,d['all'])
 primary=[(r['locus'],r['interval'],r.get('support'),r['it'])for r in checks if r['interval']!='o|l'or r['locus']=='f78r.18']
 assert len(primary)==9
 matched=all(r[2]==('wide'if r[3]==1 else'narrow')for r in primary if r[3]in(0,1))and all(r[3]in(0,1)for r in primary)
 o=dict(target=checks,calibration=pool,metrics=summaries,robust_all=matched,calibrated_target=matched and summaries['ol|ch']['all']['numeric_pass'])
 data=json.dumps(o,indent=1,sort_keys=True)+'\n';p=P/'out.json'
 if '--make'in sys.argv:p.write_text(data)
 else:assert data==p.read_text()
if __name__=='__main__':main()
