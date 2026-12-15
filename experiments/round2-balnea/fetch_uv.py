"""University of Valencia SOMNI, BH Ms. 838 page descriptions; preserve source, not dynamic session."""
from fetch import *
import html
root='https://weblioteca.uv.es/cgi/view.pl?source=uv_ms_0838&div='
def one(n):
 # Expected: plate I=f3r (image 9); X=f12r (image 27), verified from example. 
 i=2*n+7
 url=root+str(i)
 meta=get((f'U{i:02d}.html',url,'https://roderic.uv.es/uv_ms_0838'))
 if meta is None:return
 s=(D/meta['file']).read_text()
 mat=re.search('id="footer">([^<]*)',s)
 desc=html.unescape(mat[1].strip()) if mat else ''
 scan=re.search("var images='([^']+)'",s)
 return dict(number=n,folio=f'{n+2}r',url=url,image=scan[1].rsplit('/',1)[1] if scan else None,sha256_text=h.sha256(desc.encode()).hexdigest())
with ThreadPoolExecutor(3) as p: data=[r for r in p.map(one,range(1,36)) if r is not None]
Path('sources_UV.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
for row in data:print(row['number'],row['folio'],row['sha256_text'][:12])
