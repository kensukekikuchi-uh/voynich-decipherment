"""University Libr. Valencia, BH Ms 838. Corresponding Latin epigrams (versos)."""
from fetch import *
def one(i):
 k='Poem%02d.jpg'%i
 page=6+2*i
 url='https://weblioteca.uv.es/cgi-bin/iipsrv.fcgi?FIF=/bdigital/europeana/servicio/ms/0838/uv_ms_0838_%04d_f%dv.jp2&WID=800&CVT=jpeg'%(page,i+1)
 ref='https://weblioteca.uv.es/cgi/view.pl?source=uv_ms_0838&div='+str(page)
 return get((k,url,ref))
with ThreadPoolExecutor(2) as p: rows=[r for r in p.map(one,range(1,36)) if r is not None]
Path('sources_poems.json').write_text(json.dumps(rows,indent=2)+'\n')
print('Original epigram facsimiles',len(rows))
