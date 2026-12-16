"""Pin paper source blobs, supplementary reading data, Yale images and rendering."""
from common import *
from PIL import Image
PHOTO=Path(os.environ['VM_PHOTO'])
repo='https://github.com/d2kx/voynich-research/'
gh='https://raw.githubusercontent.com/d2kx/voynich-research/'+commit+'/'
paths=dict(C=C,R=R,D=D,P=PHOTO)
def read(key):
 p,leaf=key.split(':',1)
 return paths[p]/leaf
def main():
 sources={}
 def record(k,path,**kw):
  sources[k]=dict(url=path,sha256=sha(read(k).read_bytes()),**kw)
 labels=json.loads((D/'m47head.json').read_bytes())
 tree=json.loads((D/'m47tree.json').read_bytes())
 assert labels['sha']==tree['sha']==commit
 assert labels['commit']['author']['date']=='2026-10-14T02:17:42Z'
 assert labels['commit']['author']['name']=='d2kx'
 record('D:m47head.json',labels['url'],required='sha and commit.author.name/date metadata')
 record('D:m47tree.json',tree['url']+'?recursive=1',required='published git tree blob paths and SHA1s below')
 for k,detail in dict(urls,**{'D:m47eng.md':dict(path='notes/PLAIN_ENGLISH_VISUAL_READERS_GUIDE.md',sha256='38b19a188bc4d1a78eebdb39d248ead65835f4279c42b3e7906668c66c1851e4')}).items():
  body=read(k).read_bytes();fn=detail['path']
  blob=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
  assert sha(body)==detail['sha256']
  assert any(entry['path']==fn and entry['sha']==blob for entry in tree['tree'])
  record(k,gh+fn,source=repo+'blob/'+commit+'/'+fn,git_blob=blob)
 assert 'chckhy'in read('D:m47eng.md').read_text().splitlines()[403]
 for name in ['IT2a-n.txt','RF1b-er.txt']:record('R:calendar/'+name,'https://www.voynich.nu/data/'+name)
 record('C:54stolfi.html','https://www.ic.unicamp.br/~stolfi/voynich/Notes/091/report/report_091.html')
 k='R:calendar/yale-manifest.json';raw=json.loads(read(k).read_bytes());record(k,raw['id'])
 canvases={x['id'].split('/')[-1]:x for x in raw['items']}
 oids=[('D:m16img/f3v.jpg',1006081),('D:m19imgs/f32v.jpg',1006137),('C:541006237.jpg',1006237),('D:1006241.jpg',1006241),('D:m19imgs/f96v.jpg',1006245),('P:f99r.jpg',1006246),('D:1006248.jpg',1006248),('D:1006249.jpg',1006249),('D:1006251.jpg',1006251)]
 for path,oid in oids:
  c=canvases[str(oid)]
  url=c['items'][0]['items'][0]['body']['id']
  size=Image.open(read(path)).size
  if oid==1006245:
   assert size==(555,718);url=url.replace('/full/full/','/full/555,/')
  else:assert size==(c['width'],c['height'])
  record(path,url,pixels=size,label=c['label']['none'],object_viewer=f'https://collections.library.yale.edu/catalog/2002046?child_oid={oid}')
 save("SOURCES.json",sources)
 print('source pins',len(sources))
if __name__=='__main__':main()
