"""Count frozen Latin surface sequences. TEI: paragraphs only, no headings or chapter crossings."""
import collections as C, xml.etree.ElementTree as ET, unicodedata as U
from beam import *
def events(e):
 if e.tag in ('head','note','corr'):return
 if e.tag in ('p','lb','pb'):yield e.tag,e.attrib
 if e.text:yield 't',e.text
 for x in e:
  yield from events(x)
  if x.tail:yield 't',x.tail
 if e.tag=='p':yield 'stop',None
def paragraphs(src):
 body=ET.fromstring(src).find('.//{*}body')
 for x in body.iter():x.tag=x.tag.split('}')[-1]
 pg=ln='';on=False
 for k,v in events(body):
  if k=='p':
   assert not on
   on=True;blocks=[]
  elif k=='pb':pg=v['n']
  elif k=='lb':
   ln=v['n']
   if on:blocks.append(([pg,ln],v.get('break')=='no',[]))
  elif k=='t' and on:
   if not blocks:blocks=[([pg,ln],False,[])]
   blocks[-1][2].append(v)
  elif k=='stop':
   on=False
   ws=[];pos=[];carry=False
   for addr,join,seq in blocks:
    txt=''.join(seq).strip()
    if not txt:continue
    arr=re.findall(r'[^\W\d_]+|[0-9]+',txt.lower())
    if (join or carry) and ws and arr:ws[-1]+=arr.pop(0)
    ws.extend(arr);pos.extend([addr]*len(arr));carry=txt.endswith('-')
   if ws:yield ws,pos
def norm(t):
 t=U.normalize('NFKD',t).replace('æ','ae').replace('œ','oe')
 t=''.join(c for c in t if not U.combining(c)).replace('v','u').replace('j','i')
 return 'h'+t if t.startswith('umid') else t
pair='est frigida et humida in primo gradu'.split()
a=re.compile('(calid|frigid)(ae|a|us|um|i)$').fullmatch
b=re.compile('(humid|sicc)(ae|a|us|um|i)$').fullmatch
def scan(chunks,variants=False):
 n=g=0;cnt=C.Counter();first={};end=C.Counter()
 for ws,pos in chunks:
  n+=len(ws);g+=1
  for i,t in enumerate(ws):
   if not (t.startswith(('calid','frigid')) or variants and t[:1] in ('c','f')):continue
   if variants:t=norm(t)
   u=a(t)
   if not u or i+2>=len(ws):continue
   start=max(0,i-1)
   p=([''] if not i else [])+ws[start:i+6]
   if variants:p=list(map(norm,p))
   v=b(p[3])
   if not v or p[2]!='et':continue
   def log(note,seven=False):
    cnt[note]+=1
    if note not in first:first[note]=[pos[i-int(seven)],pos[i+(2 if note=='short' else 5)]]
   log('short')
   if len(p)<7 or p[4]!='in' or p[5] not in ('primo','secundo','tertio','quarto') or p[6]!='gradu':continue
   log('six')
   if p[1:]==pair[1:]:log('fixedsix')
   if p[0] not in ('est','sunt'):continue
   log('seven',True)
   end[(p[0],u[2],v[2])]+=1
   if p==pair:log('fixedseven',True)
 return dict(tokens=n,chunks=g,counts={k:cnt[k] for k in ('short','six','seven','fixedsix','fixedseven')},first=first,agreements={' '.join(k):n for k,n in sorted(end.items())})
if __name__=='__main__':
 assert os.environ.get('PYTHONHASHSEED')=='0'
 out={}
 zi=zipfile.ZipFile(root/'m26alc.zip')
 for nm in ('Abeng_SimplMed','Avic_Canon'):
  by=zi.read('alcorpus_0.4.0/'+nm+'_la.xml')
  out[nm]=dict(hash=hashlib.sha256(by).hexdigest(),literal=scan(paragraphs(by)),variant=scan(paragraphs(by),True))
 pages,whole,*_=ivtff()
 pref,suf,*_=valid(whole)
 for flag in (True,False):
  train,cuts=corpus(flag,flag);model=Beam(train)
  res=[]
  for f,words in list(pages.items())[:10]:
   lat=model.decode([parts(w,pref,suf) for w in words])
   res.append((lat,[[f,i+1] for i in range(len(lat))]))
  out['full' if flag else 'reduced']=dict(train_no_hard_breaks=scan([(train,list(range(1,len(train)+1)))]),f1r=scan(res[:1]),ten=scan(res))
 print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))
