"""Use full-width Yale MP crops around the first row; some full leaf photos are previews."""
from photos import *
def locked():
 reg=json.loads((D.parent/'round11-italian-key'/'images.json').read_text())
 with zipfile.ZipFile(u.glyph())as z:
  pics={r['image']:r for r in u.prepare.table(z,'pages')}
  boxes={pg:[]for pg in focus}
  locus={pg+'.1':pg for pg in focus}
  for w in u.prepare.table(z,'words'):
   if w['locus'] in locus:boxes[locus[w['locus']]].append([int(w['ink_'+a]) for a in ['x0','y0','x1','y1']])
 def one(pg):
  r=pics[pg];tp=reg[pg]
  p0=D.parent.parent/'voy_marginal'/'m11imgs'/(pg+'.jpg')
  p=p0 if p0.exists()else u.resolve(pg,tp['sha256'])
  if not p:p=u.get(u.C/('bax-yale-'+pg+'.jpg'),tp['url'],tp['sha256'])
  assert sha(p)==tp['sha256']
  return p,dict(url=tp['url'],sha256=sha(p),wh=list(Image.open(p).size),native_wh=[int(r['width']),int(r['height'])],first_line_locator=sorted(boxes[pg]))
 return {pg:one(pg)for pg in focus},pics
def main():
 d,pics=locked()
 if '--preview'in sys.argv:preview(d)
 crops0={}
 for pg in focus[:3]:
  p,r=d[pg]
  url=r['url'];y=0
  if pg=='f3v':
   y=313;url=pics[pg]['iiif_image'].replace('/full/full/','/0,313,2762,330/full/')
   p=u.get(C/'bax-f3v-first.jpg',url)
  im=Image.open(p);assert im.width==r['native_wh'][0]
  crops0[pg]=dict(url=url,sha256=sha(p),wh=list(im.size),offset_y=y)
  # These are *whole* first-line bands. The first located word is not necessarily first written.
  band={'f3v':(385,555),'f10v':(330,597),'f23r':(295,498)}[pg]
  crops0[pg]['horizontal_band_y']=list(band)
  if '--preview' in sys.argv:im.crop((0,band[0]-y,im.width,band[1]-y)).save(C/('bax-'+pg+'-row.jpg'),quality=94)
 o={'selected':{pg:r for pg,(p,r)in d.items()},'line':crops0,'word_locator_sha256':sha(u.glyph())};a=json.dumps(o,sort_keys=True,indent=1)+'\n'
 if '--make'in sys.argv:(D/'selected.json').write_text(a)
 else:assert a==(D/'selected.json').read_text()
 print([(pg,len(t[1]['first_line_locator']))for pg,t in d.items()])
if __name__=='__main__':main()
