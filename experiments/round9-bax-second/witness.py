"""Inspect f2v and f29v only as spelling loci."""
from blind import *
def work():
 out={}
 for pg,off,url in [
   ('f2v',495,'https://collections.library.yale.edu/iiif/2/1006079/580,495,865,340/full/0/default.jpg'),
   ('f29v',0,'https://collections.library.yale.edu/iiif/2/1006131/full/full/0/default.jpg')]:
  if pg=='f29v':
   h='1739f36ccfddb9121b2acec4faea712136aeeb4ad5fb2889ba5484549d791503'
   p=D.parent.parent/'voy_marginal'/'m11imgs'/'f29v.jpg'
   if not p.exists():p=v.u.resolve(pg,h)or v.u.get(v.C/'bax-o-f29v.jpg',url,h)
   assert v.sha(p)==h
  else:p=v.u.get(v.C/'bax-f2v-top.jpg',url)
  im=Image.open(p);out[pg]={'url':url,'wh':list(im.size),'sha256':v.sha(p)}
  if pg=='f29v':im=im.crop((740,365,1185,650))
  if '--preview'in sys.argv:im.save(v.C/('bax-pair-'+pg+'.png'))
 save(out,'witness.json')
if __name__=='__main__':work()
