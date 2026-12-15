"""Check font identities against the article's vector paths, and handwritten witnesses separately."""
from contours import *
import fixed
sys.path.insert(0,str(D.parent/'round5-face-repeat'))
import triples
CHUNKS={'s':[25],'o':[8,8],'i':[11],'t':[64,11,9],'y':[19,8],'ch':[26,20],
 'f':[70,8,13,11],'a':[15,8],'r':[37],'l':[24,9],'e':[20],'n':[27],'m':[36,9],
 'cfh':[26,74,9,15,20],'d':[17,8,10]}
DIGITS={'8':'f100r.8','4':'f100r.4','28':'f99r.46','min':'f102v2.6','fish':'f70v2.33','11':'f88r.25',
 '2':'f100r.2','7':'f100r.7','14':'f100r.19','5':'f100r.5'}
BOX={'8':[176,385,405,458,458],'4':[176,607,63,712,123],
 '28':[174,227,950,359,1042],'min':[180,494,173,599,291],
 'fish':[126,1384,1166,2584,2366],'11':[160,775,870,888,947],
 '2':[176,285,35,391,110],'7':[176,231,414,363,482],
 '14':[176,551,771,656,848],'5':[176,701,41,940,153]}
def vectors():
 # Names of shapes are assigned from their visual appearance. Check exact contour signatures
 # against the repeated outlines, independent of the Latin-letter words they are made to mean.
 ds=paths();gold={idx:v for idx,v,_ in fixed.TRAIN+fixed.TEST}
 assert 'fish'not in ds
 gold['tl']='t'
 for a in ['4','8','28']:gold[a+'b']=gold[a]
 ledger={};ref={};errors=[]
 for idx,shape in ds.items():
  pg,i=IDS[idx]
  cells=contours(shape);letterdata=[]
  if idx=='5':assert len(cells.pop())==14 # a terminal printed comma
  for u in fixed.units(gold[idx],'E1'):
   n=len(CHUNKS[u]);b=cells[:n];cells=cells[n:]
   assert [len(y)for y in b]==CHUNKS[u],(idx,u)
   v=np.vstack([pts(c)for c in b]);v=v-v[0]
   if u not in ref:ref[u]=(idx,v)
   d=float(np.max(np.abs(ref[u][1]-v)))
   errors.append(d)
   letterdata.append(dict(visual=u,contours=CHUNKS[u],ref=ref[u][0],max_abs_pt=round(d,6)))
  assert not cells
  ledger[idx]=dict(page=pg-1,pdf_page=pg+1,vector_index_zero=i,outline=letterdata)
 return dict(by_row=ledger,largest_discrepancy_pt=round(max(errors),6),
  final_y_8vs4=ledger['4']['outline'][-1],note='The printed fish label is plain Latin letters, not an outlined word.')
def readings():
 data={}
 for e in ('ZL3b-n.txt','IT2a-n.txt','RF1b-e.txt','GC2a-n.txt'):
  p=triples.source(e);L=p.read_text('latin1').splitlines()
  data[e]={'sha':sha(p),'source':'https://www.voynich.nu/data/'+e,'rows':{}}
  for idx,loc in DIGITS.items():
   row=[z for z in L if z.startswith('<'+loc+',')]
   assert len(row)==1,(loc,row)
   data[e]['rows'][idx]=row[0]
 return data
def raw(x):
 f=D.parent/'round3-apparatus'/'plates.json'
 if x in [125,126]:
  name,h,label,old={125:('1006199','709419c3c6861c216b1746261884e08a38f1b5a2b052ad129e78cdd73697b5e9','69v and 70r',Path('/tmp/vm-units/raw/f69v+f70r.jpg')),
    126:('1006200','062ff6a9f14d0c16eb12dc8f6dc480771b7c19746ebdb20302b998e66181ccea','70v (part)',D.parent.parent/'voy_marginal'/'1006200.jpg')}[x]
  url='https://collections.library.yale.edu/iiif/2/'+name+'/full/full/0/default.jpg'
 else:
  row=next(r for r in json.loads(f.read_text())if r['file']=='V%d.jpg'%x)
  h,url,label=row['sha256'],row['url'],row['label'];old=Path('/tmp/voy_apparatus')/row['file']
 p=old if old.exists()else C/('tuck-v'+str(x)+'.jpg')
 if not p.exists() and '--fetch'in sys.argv:
  assert url.startswith('https://collections.library.yale.edu/iiif/2/')
  b=subprocess.check_output(['curl','-fSsL','--max-time','150','--max-filesize','80000000','--retry','1',url])
  assert hashlib.sha256(b).hexdigest()==h
  with p.open('xb')as z:z.write(b)
 assert sha(p)==h,(x,p)
 with Image.open(p)as im:
  sizes=list(im.size)
  for n,(v,*box)in BOX.items():
   if v==x:
    assert box[2]<=im.width and box[3]<=im.height
    if '--preview'in sys.argv:im.crop(box).save(C/('tuck-'+n+'-seal.png'))
 m=json.loads((D.parent/'calendar'/'yale-manifest.json').read_text())['items'][x]
 assert m['label']['none']==[label]
 assert m['items'][0]['items'][0]['body']['id'].split('/full/')[0]==url.split('/full/')[0]
 return dict(url=url,sha256=h,label=label,wh=sizes,canvas=m['id'])
def build():
 fixed.checkplan();v=vectors()
 print('Max path offset (pt):',v['largest_discrepancy_pt'],'End y:',v['final_y_8vs4'])
 assert v['largest_discrepancy_pt']<.005
 return dict(pdf_url=URL,pdf_sha256=sha(obtain()),loci=DIGITS,vector_art=v,editions=readings(),pixel_xyxy0=BOX,
             scans={str(x):raw(x)for x in [125,126,160,174,176,179,180]})
if __name__=='__main__':fixed.write(build(),'evidence.json')
