"""Check the physical locus, not the identification, of each development string."""
from exact import *
from PIL import Image
ZL=Path(os.environ.get('ZL','../ZL3b-n.txt'))
CAL=Path(os.environ.get('NEREUS_TRANS','../calendar'))
Yale=Path(os.environ.get('F68R','/tmp/vm-units/raw/f68r.jpg'))
URL='https://collections.library.yale.edu/iiif/2/1006196/'
def sha(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def verify():
 # Coordinates in the original Yale image, [x, y, width, height]. Native glyph
 # identity and semantics NOT inferred from container count or geometric proximity.
 assert sha(Yale)=='4b0f31d1e08b8f026886aa599232b7dfcd33417b1eef43a44e619c3ebd21faa5'
 records=[(11,'@Ls',[5375,1345,130,103],'right of cluster'),(10,'@Ls',[4960,1335,230,125],'below star left of cluster'),(12,'@La',[5355,1507,185,78],'below linking arc'),(22,'@Cc',[5670,1770,70,110],'last of ten ring words, near 9 o’clock')]
 fig={}
 with Image.open(Yale)as im:
  for (i,tag,region,role),(w,k)in zip(records,SLOTS):
   x,y,a,b=region
   assert x>=0 and y>=0 and x+a<=im.width and y+b<=im.height
   assert im.crop((x,y,x+a,y+b)).size==(a,b)
   fig[w]=dict(locus='f68r3.'+str(i),type=tag,box=region,observed=role,url=URL+','.join(map(str,region))+'/full/0/default.jpg')
  frame=dict(url=URL+'full/full/0/default.jpg',size=im.size,sha256=sha(Yale))
 names=[ZL]+[CAL/(n+'.txt')for n in ['IT2a-n','RF1b-e','RF1b-er','GC2a-n']]
 records_by_source={}
 def convert(w):
  if not re.fullmatch('[a-z]+',w):return None
  u=split(w);return val(u,can)if all(i in can for i in u)else None
 for f in names:
  d={};text=f.read_bytes().decode('latin1');gc=f.name=='GC2a-n.txt'
  for (i,tag,region,role),(w,k)in zip(records,SLOTS):
   pairs=re.findall(r'^<f68r3\.'+str(i)+r',([^\s>]+)>[ \t]*(.+)$',text,flags=re.M)
   assert len(pairs)==1 and pairs[0][0]==tag
   body=re.sub(r'<![^>]*>','',pairs[0][1]).strip()
   field=body.split('.')[-1]if tag=='@Cc'else body
   if tag=='@Cc':assert len(body.split('.'))==10
   unit='other_alphabet'if gc else 'extended'if'@'in field else 'uncertain_gap'if','in field else 'exact'if field==w else 'variant'
   item=dict(transcription=field,locus_dot_parts=len(body.split('.')),status=unit)
   if unit in ('exact','variant','uncertain_gap'):
    item['astronomy_table_per_part']=[convert(s)for s in re.split(r'[.,]',field)]
    if unit=='uncertain_gap':
     assert f==ZL and i==10 and field.replace(',','')==w
     item['if_joined']=convert(field.replace(',',''))
   d[w]=item
  records_by_source[f.name]=dict(sha256=sha(f),url='https://www.voynich.nu/data/'+f.name,locations=d,exact_word_inputs=sum(v['status']=='exact'for v in d.values())if not gc else None)
 assert [d['exact_word_inputs']for d in records_by_source.values()]==[2,2,3,4,None]
 return dict(yale=frame,visible_roles=fig,external=records_by_source)
if __name__=='__main__':
 result=verify();out('positions.json',result)
 print(result['yale'])
 for x,y in result['external'].items():print(x,y['exact_word_inputs'],[(s,t['transcription'],t.get('astronomy_table_per_part'))for s,t in y['locations'].items()])
