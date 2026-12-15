from catalog import *
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
wanted=['1941.550','1965.553','1954.258','1953.287','1945.28']
def photo(n):
 d=json.loads((C/(n+'.json')).read_text())['data']
 assert d['accession_number']==n
 url=d['images']['web']['url']
 assert url=='https://openaccess-cdn.clevelandart.org/'+n+'/'+n+'_web.jpg'
 r=fetch(url,n+'.jpg')
 if r:Image.open(C/(n+'.jpg')).verify()
 return r
def sheet():
 out=Image.new('RGB',(len(wanted)*350,320),'white')
 for i,n in enumerate(wanted):
  f=C/(n+'.jpg')
  if not f.exists():continue
  im=Image.open(f);im.thumbnail((350,296))
  out.paste(im,(350*i+(350-im.width)//2,20))
  ImageDraw.Draw(out).text((i*350,0),n,fill='black')
 out.save(C/'cma_sheet.jpg',quality=94)
def query():
 q=fetch('https://openaccess-api.clevelandart.org/api/artworks/?q=albarello&limit=100','CMAsearch.json')
 if q:
  d=json.loads((C/q['name']).read_text())
  print(d['info'],flush=True)
  print([(r['accession_number'],r['creation_date'],r['title'][:35]) for r in d['data']],flush=True)
 return q
if __name__=='__main__':
 with ThreadPoolExecutor(2) as p:
  rs=[q for q in p.map(photo,wanted) if q]
 sheet()
 a=query()
 Path('cma_art.json').write_text(json.dumps(rs+([a]if a else []),indent=2)+'\n')
