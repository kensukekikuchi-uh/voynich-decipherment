"""Pin unedited facsimile positions; announce only preselected glyph contrasts."""
from loci import *
from study import strict_index
from fetch import yale
from PIL import Image
import io
rects={
 'f1r':[[500,333,1764,625]],
 'f1v':[[471,1757,2530,2093]],
 'f88r':[[505,173,2410,851],[540,1205,2510,1838],[568,2170,2464,2687]]}
def authenticate():
 out={}
 for page,regions in rects.items():
  p=Path(os.environ.get('VM_YALE',D)) if page!='f88r'else Path(os.environ.get('VM_88',D))
  oid,digest=yale[page]
  img=Image.open(io.BytesIO(get(p/(page+'.jpg'),digest)))
  W,H=img.size
  for i,r in enumerate(regions):
   assert 0<=r[0]<r[2]<=W and 0<=r[1]<r[3]<=H
   if 'VM_PREVIEW' in os.environ:
    folder=Path(os.environ['VM_PREVIEW']); folder.mkdir(parents=True,exist_ok=True)
    with(folder/f'{page}_{i+1}.png').open('xb')as w:img.crop(r).save(w,'PNG')
  out[page]=dict(oid=oid,sha256=digest,wh=[W,H],contexts=regions)
 return out
def one_relaxed():
 # A control counted separately: one uncertain comma boundary deliberately split.
 k='f1v.9'
 f=list(strict_fragments('ZL'))
 wildcard,spaced='shorokolcholdolkydar','shor.okol.chol.dol,ky.dar'
 assert (k,1,spaced)in f
 wc=tuple(iv.terms(spaced,False));assert len(wc)==len(samples[0][1])==6 and ''.join(wc)==wildcard
 hits=strict_index(f,[6],False).get(wc,[])
 assert (k,1,1)in hits and k in iv.multimask({wildcard},iv.sample('ZL'))[wildcard]['named']
 return dict(control=k,words_after_comma_split=wc,positions=hits)
def eligible():
 o={}
 for f in ['IT','ZL']:
  d=iv.sample(f)['f88r']; names={}
  for band,sites in enumerate([[2,3,4,5,6],[13,14,15,16,17],[24,25]],1):
   for col,num in enumerate(sites,1):
    k=f'f88r.{num}';w=d[k]
    rec=dict(band=band,column=col,word=w)
    if iv.clear(w):
     r,g,t=structure(w)
     rec.update(root=r,mask=g,lexical=r in L or t=='exception')
    names[k]=rec
  o[f]=names
 loci=['f88r.5','f88r.15','f88r.25']
 assert [o['IT'][k] for k in loci]==[o['ZL'][k] for k in loci]
 assert [o['IT'][k]['mask'] for k in loci]==['kt','k','f']
 return o
if __name__=='__main__':
 out=dict(plates=authenticate(),supplemental=one_relaxed(),candidate_captions=eligible(),
   signed_first={e:{p:iv.sample(e)[p][p+'.1']for p in ['f1r','f1v']}for e in iv.files})
 print(json.dumps(out,indent=2,ensure_ascii=False,sort_keys=True))
