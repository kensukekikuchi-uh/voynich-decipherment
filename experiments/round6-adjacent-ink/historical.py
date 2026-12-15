"""Descriptive pixel checks in hand-localized historical examples; not blind letter location or a semantic key."""
from fetch import *
# Native (x,y,w,h) for the passage; (x0,y0,x1,y1) focused on each interval.
R={
'F219-f3r.4':((140,500,1180,270),[('r|l',True,1205,638,1236,662)]),
'F219-f7v.23':((85,1440,1120,230),[('r|l',False,518,1565,542,1588)]),
'F069-f17va.2':((358,226,1010,238),[('d|d',True,689,363,736,396),('n|ſ',True,812,369,855,395)]),
'F069-f18vb.1':((1460,142,1020,206),[('d|d',False,1744,225,1774,258),('n|ſ',False,1835,235,1869,259)]),
'F001-f9va.35':((279,1830,845,308),[('n|d',False,636,2055,666,2088)]),
'F001-f14rb.12':((900,626,840,314),[('n|d',True,1232,770,1277,801)])}
def width(block,t):
 # Longest wholly blank columns flanked by at least one nonblank column on each side.
 z=(block>t).all(axis=0);i=np.flatnonzero(~z)
 if len(i)<2:return None
 return int(np.diff(i).max()-1)
def main():
 imgs=imagepaths();res={};scripts=json.loads((P/'editor.json').read_text());tlist=[100,135,165]
 for label,(region,blocks)in R.items():
  p,dy=imgs[label];assert dy==0
  raw=Image.open(p);gray=np.asarray(raw.convert('L'));v,w,h,e=region
  if '--view'in sys.argv:raw.crop((v,w,v+h,w+e)).save(C/(label+'-crop.png'))
  key,loc=label.split('-',1);src=Z[key]['example']
  letters=src['letters'];d=next(src[s]for s in ('left','right')if src[s]['loc']==loc)
  assert len(blocks)==len(src['delta']);o=[]
  for num,(iv,sp,x,y,x1,y1)in enumerate(blocks):
   k=src['delta'][num]
   assert iv==letters[k-1]+'|'+letters[k]and sp==(k in d['cuts'])
   assert v<=x<x1<=v+h and w<=y<y1<=w+e
   blank=[width(gray[y:y1,x:x1],t)for t in tlist]
   o.append(dict(letters=iv,separate_dipl=sp,xyxy=[x,y,x1,y1],blank_px=blank));print(label,iv,sp,blank)
  res[label]=dict(crop_xywh=region,intervals=o,gray_cutoffs=tlist)
 out=P/'historical.json';txt=json.dumps(res,sort_keys=True,ensure_ascii=False,indent=1)+'\n'
 if '--make'in sys.argv:out.write_text(txt)
 else:assert txt==out.read_text()
if __name__=='__main__':main()
