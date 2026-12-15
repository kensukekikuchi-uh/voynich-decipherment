"""Check primary inputs and preceding physical annotations. API metadata can change; hashes refer to snapshot."""
from bridge import *
from zipfile import ZipFile
import csv,sys
commit='dedc874c266a8c46f647b560f29ef1595c53f876'
items={
 'C:46tracer.html':'https://tracer90.github.io/iac-research/voynich/voynich_final.html',
 'C:46pinned.html':'https://raw.githubusercontent.com/Tracer90/iac-research/'+commit+'/voynich/voynich_final.html',
 'C:46commit.json':'https://api.github.com/repos/Tracer90/iac-research/commits?path=voynich%2Fvoynich_final.html&per_page=1',
 'C:46rec.json':'https://api.github.com/repos/Tracer90/iac-research/git/trees/main?recursive=1',
 'C:46tree.json':'https://api.github.com/repos/tracer90/iac-research/contents/voynich',
 'C:46datacite.json':'https://api.datacite.org/dois/10.5281/zenodo.21334854',
 'C:46ascii.gif':'https://www.voynich.nu/img/extra/eva01x_RZ.gif',
 'C:46taka.html':'https://www.voynich.nu/transcr.html',
 'C:45ivt.pdf':'https://www.voynich.nu/software/ivtt/IVTFF_format.pdf',
 'A:glyph.zip':'https://ryanallen.com/voynich/glyph-map/glyph-map.zip'}
for p in files.values():items['R:'+str(p.relative_to(R))]='https://www.voynich.nu/data/'+p.name
for p in ['lines.json','margins.json','results.json','score.py','README.md','SHA256SUMS']:items['R:round3-star-geometry/'+p]='existing physical-study packet'
def path(k):return {'A':A,'C':C,'R':R}[k[0]]/k[2:]
with ZipFile(A/'glyph.zip')as z:
 for r in csv.DictReader((x.decode()for x in z.open('glyph-map/pages.tsv')),delimiter='\t'):
  if r['image']in ('f13r','f26r','f100r','f107r'):
   k=('C:46'if r['image']=='f100r'else 'A:raw/')+r['image']+'.jpg'
   items[k]=r['iiif_image']
   assert r['sha256']==sha(path(k).read_bytes())
def verify():
 assert demo.read_bytes()==(C/'46pinned.html').read_bytes()
 assert json.load(open(C/'46commit.json'))[0]['sha']==commit
 listing=json.load(open(C/'46rec.json'))
 assert listing['truncated']==False
 articles=[r for r in listing['tree']if r['path'].startswith('voynich/')]
 assert len(articles)==1 and articles[0]['sha']=='f1dfb3754ce6b6d54da67b0661ed9f12f8698229'
 s={k:dict(url=u,bytes=path(k).stat().st_size,sha256=sha(path(k).read_bytes()))for k,u in items.items()}
 if sys.argv[1:]==['--record']:
  assert not Path('SOURCES.json').exists();dump('SOURCES.json',s)
 else:
  expected=json.load(open('SOURCES.json'))
  assert s==expected,sorted(k for k in set(s)|set(expected)if s.get(k)!=expected.get(k))
  print(len(s),'primary, metadata, mapping, image and dependency files verified.')
if __name__=='__main__':verify()

