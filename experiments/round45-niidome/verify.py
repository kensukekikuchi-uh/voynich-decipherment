"""Input inventory. Set VM_ROOT, VM_ASC, VOY_MARG_DATA, VM_INK and VM_OLD as needed."""
from patterns import *
import csv
A=Path(os.environ.get('VM_INK','/tmp/vm-units'))
O=Path(os.environ.get('VM_OLD',R.parent/'voy-cipher-facs'))
gr='https://raw.githubusercontent.com/OpenGreekAndLatin/First1KGreek/master/data/tlg0656/tlg001/'
items={
  'D:m19Nii.zip':'https://codeload.github.com/Workwrite-Niidome/voynich-manuscript-analysis/zip/'+commit,
  'C:45ivt.pdf':'https://www.voynich.nu/software/ivtt/IVTFF_format.pdf',
  'C:45Dio.xml':gr+'tlg0656.tlg001.1st1K-grc1.xml',
  'C:45DioCTS.xml':gr+'__cts__.xml',
  'C:45Wellmann.pdf':'https://archive.org/download/BIUSante_65865x02/BIUSante_65865x02.pdf',
  'C:45English.pdf':'https://web.english.upenn.edu/~cavitch/pdf-library/Dioscorides_De_materia_medica.pdf',
  'O:Laguna1555.pdf':'https://tile.loc.gov/storage-services/service/gdc/gdcwdl/wd/l_/10/63/2/wdl_10632/wdl_10632.pdf',
  'A:glyph.zip':'https://ryanallen.com/voynich/glyph-map/glyph-map.zip',
  'C:45f3r.jpg':'https://collections.library.yale.edu/iiif/2/1006080/full/full/0/default.jpg',
  'C:45f90sum.jpg':'https://collections.library.yale.edu/iiif/2/1006235/full/full/0/default.jpg',
}
for f in files.values():items['R:'+str(f.relative_to(R))]='https://www.voynich.nu/data/'+f.name
with ZipFile(A/'glyph.zip')as z:
 for r in csv.DictReader((x.decode()for x in z.open('glyph-map/pages.tsv')),delimiter='\t'):
  if r['image'] in ['f68r','f103r','f75r','f105r','f108v','f111r']:
   items['A:raw/'+r['image']+'.jpg']=r['iiif_image']
   assert r['sha256']==sha((A/'raw'/(r['image']+'.jpg')).read_bytes())
def path(k):return dict(A=A,O=O,R=R,C=C,D=D)[k[0]]/k[2:]
s={k:{'url':u,'sha256':sha(path(k).read_bytes()),'bytes':path(k).stat().st_size}for k,u in items.items()}
if __name__=='__main__':
 import sys
 if sys.argv[1:]==['--record']:
  assert not Path('SOURCES.json').exists();dump('SOURCES.json',s)
 else:
  expected=json.loads(Path('SOURCES.json').read_text())
  assert s==expected,sorted(k for k in set(s)|set(expected)if s.get(k)!=expected.get(k))
  print(len(s),'source files verified.')

