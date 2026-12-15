"""Recover printed Latin from Omont (1897) pages 254-255 via Persée OCR and explicit optical repairs.
Not a diplomatic transcription of medieval glyphs: italic interpolations expanded by Omont.
"""
from pathlib import Path
import os,html,re,json,urllib.request,unicodedata as u,hashlib
D=Path(os.environ.get('VOY_MARG_DATA','cache'));D.mkdir(exist_ok=True,parents=True)
def text(i):
 f=D/f'fo{i}.html'
 if not f.exists():
  url='https://www.persee.fr/doc/bec_0373-6237_1897_num_58_1_447898?pageId=T1_'+str(i)
  f.write_bytes(urllib.request.urlopen(url,timeout=90).read())
 h=re.sub(r'<(script|style).*?</\1>',' ',f.read_text(),flags=re.S)
 s=' '.join(html.unescape(re.sub('<[^>]*>',' ',h)).split())
 return s.split('Endnote, …)')[-1].split('Informations')[0]
def words(s):
 return re.findall('[A-Za-z]+',u.normalize('NFKD',s).encode('ascii','ignore').decode().replace('par- vitatem','parvitatem'))
def pages():
 a=words(text(254).split('I. (Fol. 59 v°.) ')[1].split(' i. Un ')[0])
 w=words(text(255).split('DU XVe SIÈCLE. 255 ')[1])
 assert len(a)==16 and len(w)==200
 assert all(w[k-1].lower() in {'ii','il','f','if','it'} for k in [4,20,62,72,75,101,106,111,116,121,126,131,136,146,159,169,172,176,181,184,188,191,194,197])
 for j,rep in {7:'quantitas',10:'distinte',40:'male',47:'sequerentur',64:'naturaliter',94:'sanctis',126:'Habens',131:'Habens',136:'Habens',181:'Compasus'}.items():w[j]=rep
 for j in (88,139):w[j]+=w[j+1]
 drop={0,3,19,34,35,61,70,71,74,85,86,87,89,100,105,110,115,120,125,130,135,140,143,144,145,158,168,171,175,180,183,187,190,193,196}
 pg={'59v':a[:4]+a[5:]}
 for key,b,e in [('59v',0,34),('60r',36,85),('86v',88,143),('87r',146,200)]:
  pg.setdefault(key,[]).extend(w[j] for j in range(b,e) if j not in drop)
 return {k:[x.lower().replace('v','u').replace('j','i')for x in g]for k,g in pg.items()}
if __name__=='__main__':
 pg=pages()
 (D/'font-printed.json').write_text(json.dumps(pg,indent=2)+'\n')
 print({k:len(v) for k,v in pg.items()},hashlib.sha256((D/'font-printed.json').read_bytes()).hexdigest())
