"""Shared locked sources, parse only ordinary prose lines. No inferred completion of damaged forms."""
import collections,csv,io,hashlib,itertools,json,os,re,unicodedata,zipfile
from pathlib import Path
from packet import RAW,D,sha
ZL=Path(os.environ.get('ZL','../ZL3b-n.txt'))
IT=Path(os.environ.get('IT','../structure/IT2a-n.txt'))
GZ=RAW.parent/'glyph.zip'
papers=Path(os.environ.get('TRPAPERS','../../voy_marginal'))
def writeobj(p,x):
 b=json.dumps(x,sort_keys=True,ensure_ascii=False,indent=1)+'\n'
 f=Path(p)
 if not f.exists():f.write_text(b)
 elif f.read_text()!=b:raise ValueError('Regeneration differs: '+p)
def table(name):
 with zipfile.ZipFile(GZ) as z, z.open('glyph-map/'+name+'.tsv') as f:
  yield from csv.DictReader(io.TextIOWrapper(f,encoding='utf8'),delimiter='\t')
def datafile(n):
 p=RAW/(n+'.jpg')
 return p if p.is_file() else D/(n+'.jpg')
def sources():
 d={'ZL':(ZL,'https://www.voynich.nu/data/ZL3b-n.txt'),'IT':(IT,'https://www.voynich.nu/data/IT2a-n.txt'),'Allen':(GZ,'https://ryanallen.com/voynich/glyph-map/glyph-map.zip'),
 'ATA-MBA':(D/'asgarov.pdf','https://dergipark.anas.az/index.php/turkology/article/download/1625/1573/1788'),
 'Ardic78v':(papers/'m13ata3.pdf','https://turkicresearch.com/files/articles/123e8b31-772a-40b6-af1e-5f50f534e914.pdf')}
 for sp in ('train','test'):
  n='ota_dudu-ud-'+sp+'.conllu';d[sp]=(D/n,'https://raw.githubusercontent.com/UniversalDependencies/UD_Ottoman_Turkish-DUDU/master/'+n)
 check=json.loads(Path('packet.json').read_text())['photos']
 for r in table('pages'):
  n=r['image']
  if n in {'f33v',*check}:
   path=datafile(n);d[n]=(path,r['iiif_image'])
   assert sha(path)==r['sha256']==check.get(n,r['sha256'])
 return {k:dict(local_default=str(p),url=u,sha256=sha(p))for k,(p,u) in d.items()}
def parse(f):
 lines={};pages={}
 for l in f.read_bytes().decode('latin1').splitlines():
  h=re.match(r'^<(f\d+[rv]\d*)>\s*(.*)',l)
  if h:pages[h[1]]=h[2];continue
  m=re.match(r'^<(f\d+[rv]\d*\.\d+),.P0>\s*(.*)$',l)
  if not m:continue
  a=m[2].split('#')[0].strip().replace('<->','.')
  a=re.sub(r'<![^>]*>|<[#$%]>','',a)
  assert m[1] not in lines
  lines[m[1]]=[x for x in a.split('.') if x]
 return pages,lines
pages,zl=parse(ZL);_,it=parse(IT)
def agree(k,src=zl,cmp=it):
 # A count is usable at most once; retain the first occurrence in tie cases, not a choice on fit.
 b=collections.Counter(cmp.get(k,[]));out=[]
 for w in src[k]:
  if b[w]:b[w]-=1;out.append(w)
 return out
if __name__=='__main__':
 writeobj('sources.json',sources());print(len(zl),len(it))
