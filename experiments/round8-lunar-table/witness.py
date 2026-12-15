"""Pin the manuscript tables, their attribution and the ReF answer grid."""
from pathlib import Path
import sys
DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(DIR.parent/'round6-adjacent-ink'))
from fetch import *
def pages():
 key,url,h=M['F219'];C.mkdir(parents=True,exist_ok=True)
 m=json.loads(get(C/(key+'.json'),url,h).read_text())
 cols=m['sequences'][0]['canvases']
 for t in ('1r','1v','2r','2v'):
  s=next(r for r in cols if r['label'].split()[0]==t)
  u=s['images'][0]['resource']['service']['@id']+'/full/full/0/default.jpg'
  path=get(C/('moon-'+t+'.jpg'),u)
  with Image.open(path)as p:
   assert p.size==(s['width'],s['height'])
   if '--view'in sys.argv:
    p.thumbnail((920,1450))
    p.save(C/('moon-'+t+'-sm.jpg'),quality=93)
  yield t,dict(url=u,canvas=s['@id'],sha256=sha(path),w=s['width'],h=s['height'])
if __name__=='__main__':
 p=DIR/'witness.json';s=json.dumps(dict(pages()),ensure_ascii=False,sort_keys=True,indent=1)+'\n'
 if '--make'in sys.argv:
  with p.open('x')as f:f.write(s)
 else:assert p.read_text()==s
 print(s)
