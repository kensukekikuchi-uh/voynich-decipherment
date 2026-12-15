"""Limited editorial Arabic comparison; no lexical syllabification or grammatical inflation."""
from packet import *
from xml.etree import ElementTree as E
from zipfile import ZipFile
from io import BytesIO
import unicodedata
word='تمت'
def tokenize(s):
 s=''.join(c for c in unicodedata.normalize('NFC',s)if c!='ـ'and not unicodedata.category(c).startswith('M'))
 return re.findall(r'[\u0621-\u063a\u0641-\u064a\u066e-\u06d3\u06fa-\u06fc]+',s)

def body(para):
 x=[para.text or '']
 for t in para:
  if t.tag not in ['note','head','lb','pb','milestone','add']:
   x.append(body(t))
  if t.tag in ['pb','lb']:x.append(' ')
  x.append(t.tail or '')
 return ''.join(x)
def review(raw):
 r=E.fromstring(raw)
 for u in r.iter():u.tag=u.tag.split('}')[-1]
 source=' '.join(''.join(r.find('.//sourceDesc').itertext()).split())
 groups=r.findall('.//body//p')
 assert not any(q.find('.//p')is not None for q in groups)
 all_hits=[];marked=[]
 for i,p in enumerate(groups,1):
  ws=tokenize(body(p))
  if not ws:continue
  hits=[j for j,x in enumerate(ws,1)if x==word]
  marked.append((i,len(ws),len(hits),int(ws[-1]==word)))
  all_hits.extend([dict(p=i,index=j,n_words=len(ws),before_last=len(ws)-j)for j in hits])
  assert tokenize(body(p)+' '+'تَمَّتْ')[-1]==word
  assert tokenize('فتمت تمتة تَمَّتْ')==['فتمت','تمتة','تمت']
 return dict(source=source,file_hash=digest(raw),n_xml_paragraphs=len(groups),n_nonempty=len(marked),n_words=sum(n for _,n,_,_ in marked),n_occurrences=len(all_hits),n_paragraphs_including=sum(h>0 for i,n,h,t in marked),n_endings=sum(t for i,n,h,t in marked),occurrences=all_hits,known_insertion_checks=len(marked))
if __name__=='__main__':
 Z=ZipFile(BytesIO(checked(A,'6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1')))
 print(json.dumps({b:review(Z.read('alcorpus_0.4.0/'+b+'_ar.xml'))for b in ('Albucasis_Chirurgia','Avic_Canon','Abeng_SimplMed')},ensure_ascii=False,indent=2))
