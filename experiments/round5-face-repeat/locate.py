"""Coordinate audit only. Yale images for visual assessment; no whole pages in distributed files.
Ryan Allen, glyph-map (2026-11-22 snapshot, CC BY 4.0), used solely as word locator.
"""
from triples import C,D,sys,sha,json,subprocess,Path
from PIL import Image
import zipfile,csv,io
IN={
'10r':(1006094,'8d8d5636691bae1be1ff908afad1388c25c53154e8808be572675ae8500c2ac5'),
'10v':(1006095,'5cff25a923f5e8173a2a8ad21ec247d7c9bd090ac379322d5dda4d17be916403'),
'9v':(1006093,'790a7493a31133cf9375fb7471d1d1167df4988bcadeb74ea2528a0ba562e693'),
'57r':(1006186,'c040461eb25a6060c318bd91ca7eeed502e19003afc55f67809c9be0ce79a4b7','full/2200,'),
'57v':(1006187,'e70316bbf27032ba01dfc49caaf2be52a824554395773eba0106fc11806e830d','full/2200,'),
'58v':(1006189,'7319cd29982e6ac56192d02b8546a4b65aace9f2e65f3c782a1c019a94d3b3fc'),
'75v':(1006209,'654edf15a65d1a2bb0d7bb4995f8f6fba1625d5eed847c9b6969d1c44e385a23'),
'79v':(1006217,'81d647bbc752211d5bf671f7791c59fc8dceaa60e20e7f7a075319b44ed879c1'),
'80r':(1006218,'81223a0b0aa0a24fe821cf62a9bdf4ac504f222ab3cfcb89fcedd7946bceada0'),
'80v':(1006219,'66f36c80ff18e20d7b87f9a220e81cb67aa7ab0a360b8093e15d6011a9170333','full/1500,'),
'top':(1006219,'f5b37da0ea4289302182f12efb37bbe92e2cc94cf792e85f85f89876242d425a','1040,505,880,195/full'),
'low':(1006219,'e3975386f91df11a2f7428beb15b4762929392593501e72792dc9d09b40fc9df','1260,2250,640,210/full'),
'108r':(1006264,'afad28189500567259ef2041cd1c591644bf6d6c86ac6a39cd1c09503693ad76'),
'108v':(1006265,'df3fce237ad489c5fcdc1c8dab2a5b21b7c338bc3b88ca588cc79434f9499a7b'),
'111v':(1006267,'00729a36de336f57b387fc364441057b31b4bc51f6c5e915352d9185121cbcbf')}
BASE='https://collections.library.yale.edu/iiif/2/'
def get(name,url,h,options=()):
 for p in [C/name,*options]:
  if p.is_file()and sha(p.read_bytes())==h:return p
 if '--fetch'not in sys.argv:raise FileNotFoundError(name)
 C.mkdir(exist_ok=True,parents=True);p=C/name
 data=subprocess.check_output(['curl','-fsSL','--max-time','360','--retry','2',url]);assert sha(data)==h,name
 with p.open('xb')as fh:fh.write(data)
 return p
def url(label):
 i,h,*opt=IN[label]
 return BASE+str(i)+'/'+(opt[0]if opt else 'full/full')+'/0/default.jpg'
def img(label):
 n=label+'.jpg';options=[Path('/tmp/vm-units/raw')/('f'+n),D.parent/'round5-pivot-attachment'/'inputs'/('yale'+label+'-full.jpg')]
 if label=='80v':options=[C/'whole.jpg']
 return Image.open(get(n,url(label),IN[label][1],options))
# label, folio marker, first position in independent map and exact wanted tokens.
CASES={
'A':('f10r.12','f10v.5',2,2,'daiin qotchy qotor'),
'B':('f80r.16','f80v.31',4,4,'ol chedy qokain'),
'C':('f80r.13','f80v.4',8,2,'qokar qokain chedy'),
'D':('f108r.42','f108v.13',2,3,'qokeey qokeedy qokeey')}
MANUAL={'f80r.13.w10':('chedy',[1900,605,2023,667]),'f80v.4.w4':('chedy',[1610,574,1745,635])}
def locate():
 m=get('glyph.zip','https://ryanallen.com/voynich/glyph-map/glyph-map.zip','d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e',[Path('/tmp/vm-units/glyph.zip')])
 locs={l for u in CASES.values() for l in u[:2]}
 boxes={}
 with zipfile.ZipFile(m) as z:
  for r in csv.DictReader(io.TextIOWrapper(z.open('glyph-map/words.tsv')),delimiter='\t'):
   if r['locus'] not in locs:continue
   coords=[int(r['ink_'+x])for x in ('x0','y0','x1','y1')]
   coords[2]+=1;coords[3]+=1
   boxes[r['word_id']]=(r['reading'].replace(' ','').replace('+',''),coords)
 assert not set(boxes)&set(MANUAL);boxes.update(MANUAL);out={}
 for k,(a,b,i,j,t) in CASES.items():
  for loc,pos in ((a,i),(b,j)):
   f=loc[1:].split('.')[0]
   ids=[loc+'.w'+str(pos+l)for l in range(3)]
   assert [boxes[x][0]for x in ids]==t.split()
   coords=[boxes[x][1]for x in ids]
   rect=[fn(v)for fn,v in zip((min,min,max,max),zip(*coords))]
   for u in range(1,1+max(int(x.split('.w')[1])for x in boxes if x.startswith(loc+'.w'))):
    if u!=pos:assert [boxes.get(loc+'.w'+str(u+l),(None,))[0] for l in range(3)]!=t.split()
   out[k+f[-1]]=dict(locus=loc,image=f,words=t,word_ids=ids,manual=[x for x in ids if x in MANUAL],boxes=coords,box=rect)
 return out
def inspect():
 out=locate()
 for key,it in out.items():
  f=it['image'];l,t,r,b=it['box'];im=img(f);orig=im.size
  if f=='80v':orig=(2837,3712)
  it['original_size']=list(orig)
  q=im.height/orig[1]
  box=[round(q*x)for x in (l-34,t-36,r+34,b+36)]
  if f=='80v':z=img('low'if key=='Bv'else'top')
  else:z=im.crop(box)
  z.save(C/(key+'.png'));print(key,f,it['box'],it['manual'])
 # Extra exploratory comparison of the two ends of B; not added to the same-folio count.
 for name,loc,box in [('left0','79v',(2018,2836,2610,3020)),('left1','80r',(370,704,1275,906)),('right1','75v',(420,2400,1139,2630))]:
  img(loc).crop(box).save(C/(name+'.png'))
 im=img('80v');box=[round(a*b)for a,b in zip((1240,2220,2200,2450),(im.width/2837,im.height/3712)*2)]
 im.crop(box).save(C/'right0.png')
 data=json.dumps(out,indent=1,sort_keys=True)+'\n';path=D/'boxes.json'
 if '--make'in sys.argv:path.write_text(data)
 else:assert path.read_text()==data
if __name__=='__main__':C.mkdir(exist_ok=True,parents=True);inspect()
