"""Check answer page line counts from physical scans only; before hold-out unblinding: 3r, 3v."""
from witness import *
def pages2(split):
 key,url,h=M['F219'];C.mkdir(parents=True,exist_ok=True)
 cols=json.loads(get(C/(key+'.json'),url,h).read_text())['sequences'][0]['canvases']
 for t in (('3r','3v')if split=='dev'else('10r','12r','16v')):
  s=next(r for r in cols if r['label'].split()[0]==t)
  u=s['images'][0]['resource']['service']['@id']+'/full/full/0/default.jpg'
  path=get(C/('moon-'+t+'.jpg'),u)
  with Image.open(path)as p:
   assert p.size==(s['width'],s['height'])
   if '--view'in sys.argv:
    p.thumbnail((920,1450));p.save(C/('moon-'+t+'-sm.jpg'),quality=93)
  yield t,dict(url=u,canvas=s['@id'],sha256=sha(path),w=s['width'],h=s['height'])
if __name__=='__main__':
 split='trial'if '--test'in sys.argv else 'dev'
 p=DIR/('photo-'+split+'.json');s=json.dumps(dict(pages2(split)),ensure_ascii=False,sort_keys=True,indent=1)+'\n'
 if '--make'in sys.argv:
  with p.open('x')as f:f.write(s)
 else:assert p.read_text()==s
 print(s)
