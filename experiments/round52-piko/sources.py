from common import *
from external import corpus,books
import sys
def item(p,url):
 data=p.read_bytes()
 return {'url':url,'bytes':len(data),'sha256':sha(data)}
def main():
 files={};obs={}
 for i in [19,20,22,25,26,27,28,30]:
  name='52piko%d.htm'%i
  p=C/name;raw=p.read_text()
  root=html.fromstring(raw);q=post(i)
  url='https://nirunghuton.fc2.net/blog-entry-%d.html'%i
  assert root.xpath('//meta[@property="og:url"]/@content')==[url]
  author=root.xpath('//meta[@name="author"]/@content');assert author==['Piko']
  date=''.join(root.xpath("//article[@class='permanent_entry']//*[@class='entry_date']")[0].itertext()).strip()
  f=item(p,url);obs['C:'+name]=f
  charts=[sha(base64.b64decode(x.split(',')[-1])) for x in q.xpath('.//img/@src')if x.startswith('data:image')]
  a={'url':url,'author':author[0],'date':date,'title':root.findtext('.//title'),'textContentNodes':sha(dump(list(q.itertext())).encode()),'embedded_images_SHA256':charts}
  if i in [25,26,27,28]:
   a['hebrew_digest_lf']=digest(field(i))
  files['C:'+name]=a
 for ed,k in editions.items():files['R:'+k]=item(R/k,'https://www.voynich.nu/data/'+k.split('/')[-1])
 for fol,oid in [('f56v',1006185),('f58r',1006188),('f58v',1006189)]:
  n=fol+'.jpg';files['Y:'+n]=item(AY/n,'https://collections.library.yale.edu/iiif/2/%d/full/full/0/default.jpg'%oid)
 # Historical content hashes have precedence over metadata hashes.
 _,historical=corpus()
 for b in books:
  p=med/('han-'+b+'.json')
  if not p.exists()and b=='Exodus':p=med/'hsearch5.json'
  fn='M:'+('hsearch5.json'if b=='Exodus' else 'han-'+b+'.json')
  files[fn]=historical[b];obs[fn]=item(p,historical[b]['url'])
 save('SOURCES.json',files)
 if '--pin' in sys.argv:save('RETRIEVED.json',obs)
 elif Path('RETRIEVED.json').is_file():
  old=json.loads(Path('RETRIEVED.json').read_text());print('metadata/boilerplate drift',[key for key,f in obs.items()if f!=old.get(key)])
 print('articles, witnesses, photos, control source files',len(files))
if __name__=='__main__':main()
