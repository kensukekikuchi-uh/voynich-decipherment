"""Predefined p.16 single-word diagnostic, lexical controls and facsimile locators."""
from native import *
from PIL import Image
from html import unescape
def recipe():
 pdf=fitz.open(obtain('m21v.pdf'))
 items=[(int(ln['bbox'][1]),t['font'],t['text']) for b in pdf[15].get_text('dict',flags=0)['blocks']for ln in b['lines'] for t in ln['spans']]
 a,=[''.join(k.split())for y,f,k in items if y==71 and 'EVA' in f];b,=[hw(k)for y,f,k in items if y==92 and hw(k)]
 assert (a,b)==('oror','הארהר')
 x=sorted(''.join(u) for u in itertools.product(*chars(a)))
 assert len(x)==4 and all('ר' not in o for o in x) and not reachable(b) and not reachable(b,True)
 return {'EVA':a,'printed':b,'choices':x,'edit':dist(a,b),'edit_without_spaces_folded':dist(a,b,True,True),'inverse_class':inv(b),'reachable':reachable(b)}
def observations(tag):
 t=dict((l,z) for l,c,z in rows(tag))
 target=[(l,z)for l,z in t.items()if l.startswith('f16r.') and 'oror' in z]
 assert len(target)==1 and target[0][0]=='f16r.10' and target[0][1].startswith('toror.')
 assert t['f16r.1'].endswith('.orom')
 a={l:'|'.join(words) for l,words in [('f16r.10',t['f16r.10'].split('.')[:1]),('f16r.1',t['f16r.1'].split('.')[-1:]),('f41r.8',t['f41r.8'].split('.')[-2:]),('f44r.7',t['f44r.7'].split('.')[1:3])]}
 out={}
 for deletions in ('','a','oa'):
  def norm(v):return joined(v).translate(str.maketrans('','',deletions))
  z=[(l,norm(ti))for l,ti in t.items()]
  # Last mode also strips all HE on emitted labels. Relaxed modes are NOT literal table readings.
  allrows=''.join(s for l,s in z)
  rec={}
  for patt in ['qd','qdrm','qdirm','qd'+norm('oram')]:
   hits=[l for l,s in z for _ in re.finditer(patt,s)]
   rec[patt]={'within_lines':len(hits),'no_line_boundaries':allrows.count(patt),'locations_if_10_or_less':hits if len(hits)<=10 else None}
  out['discard_'+(deletions or 'nothing')]=rec
 return {'evidence':a,'sensitivity':out}
def lexica():
 s=' '.join(plain(unescape(re.sub('<[^>]*>','',obtain('m21jt.html').read_text()))).split())
 assert 'המג, הימג' in s and 'only in בר' in s and 'Bar-Hemag' in s and 'hyssop' in s
 a=' '.join(prepare(obtain('m21sb.json')[4]))
 assert 'אברתה בר המג' in a and 'אברתה בר הינג' in a
 def trim(s):return s.replace('א','').replace('ע','')
 for seq in ['qdrm','qdirm','qdoram']:
  # allow final and non-final mem; preserve HE even when other matres omitted
  vals={trim(fold(''.join(letters))) for letters in itertools.product(*chars(seq))}
  assert vals=={'qdrm':{'ברהמג'},'qdirm':{'ברהימג'},'qdoram':{'ברההמג'}}[seq]
 return {'Jastrow_attested_words':True,'Shabbat_109b5_with_bar':True,'qdoram_remove_only_Alef_Ayin':'ברההמג'}
def photographs():
 plates={'16r':[(1920,414,2370,566),(331,1125,746,1263)],'41r':[(2040,2750,2430,2890)],'44r':[(330,846,842,1032)],'84v':[(1760,115,2539,434)],'68r':[(3740,390,4440,650)],'88r':[(493,1138,1290,1580)]}
 out={}
 for f,crops in plates.items():
  p=obtain('m21_'+f+'.jpg')
  with Image.open(p) as im:
   for a,b,c,d in crops:
    assert 0<=a<c<=im.width and 0<=b<d<=im.height
    if '--view-crops' in sys.argv:
     D.mkdir(parents=True,exist_ok=True)
     im.crop((a,b,c,d)).save(D/f'view-{f}-{a}-{b}.png')
   out[f]={'px':im.size,'xyxy':crops}
 return out
if __name__=='__main__':
 r={'p16':recipe(),'references':lexica(),'editions':{tag:observations(tag) for tag in ['ZL','IT','VT','RF']},'image_locations':photographs()}
 save('medicinal.json',r);print(r['p16'])
 for k,v in r['editions'].items():print(k,v['evidence'],v['sensitivity']['discard_a'])
