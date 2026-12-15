from cat import *
from PIL import Image
import re
SELECTION={513:'5r 5v 6r 6v 7r 7v 8r 8v 9r 40v',707:'7v 8r 8v',708:'5r 5v 6r'}
def one(t):
 f,base,reference,label,desired=t
 q=fetch(f,base+'/full/'+desired+'/0/default.jpg')
 if q is None:return
 im=Image.open(C/f);im.verify()
 q.update(ref=reference,label=label,dimensions=im.size);print(f,im.size,flush=True)
 return q
def candidates():
 rows=[]
 for key,labels in SELECTION.items():
  docs=json.loads((C/f'MS{key}_iiif.json').read_text())['sequences'][0]['canvases']
  selected=[d for d in docs if d['label'] in labels.split()]
  assert len(selected)==len(labels.split())
  for d in selected:
   n=d['label'];base=d['images'][0]['resource']['service']['@id']
   rows.append((f'M{key}_{n}.jpg',base,d['@id'],n,'1200,'))
 v=json.loads((C/'Yale408.json').read_text())
 for i,d in enumerate(v['items']):
  n=list(d['label'].values())[0][0]
  if not re.search(r'\b(?:88|89|99|100|101|102)[rv]',n):continue
  base=d['items'][0]['items'][0]['body']['service'][0]['@id']
  rows.append((f'V{i:03d}.jpg',base,d['id'],n,'!2400,1500'))
 assert len(rows)==28
 return rows
if __name__=='__main__':
 rows=candidates()
 with ThreadPoolExecutor(3) as p:q=[v for v in p.map(one,rows) if v]
 Path('plates.json').write_text(json.dumps(q,indent=2)+'\n')
 print('scans retrieved',len(q),'of',len(rows))
