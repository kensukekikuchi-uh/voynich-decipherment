"""Audit exact words only in printed Latin, never modern metadata or full-string stems."""
from xml.etree import ElementTree as ET
import io,sys,os,zipfile,hashlib,json,re
from collections import defaultdict,Counter
from pathlib import Path
import table as B
books={'Avic_Canon':'162ec25767e6dd211aaaf644cc2a46bfbd807f1482b8ae74a74704b2f8a602b6',
       'Avic_VirCord':'5dabd93a77448b6c064fc4bd4dea850ae9098e8176316af7bf88023c0c8d1cf4',
       'Abeng_SimplMed':'a367ffdfd1e23eb182fdaffc962de90ea7649bd29d74167ae48fd4e9dd365eeb'}
names={u for v in B.targets.values()for u in v}
class Latin:
 def __init__(self,reading):
  self.avoid={'note','add','corr' if reading=='print' else 'sic'}
  self.page=self.line=self.block=None;self.buf=[]
  self.found=defaultdict(list);self.all=0;self.cnt=Counter()
 def text(self,s):
  if not s or not self.block:return
  for val in re.findall(r'[^\W\d_]+|[\W\d_]+',s):
   if val[0].isalpha():
    if not self.buf:self.start=(self.page,self.line,self.block)
    self.buf.append(val)
   else:self.end()
 def end(self):
  if not self.buf:return
  term=''.join(self.buf);self.buf=[];key=term.lower();self.all+=1
  if key in names:
   self.found[key].append(dict(pb=self.start[0],lb=self.start[1],block=self.start[2],form=term))
   self.cnt[key]+=1
 def walk(self,e):
  k=e.tag.rsplit('}',1)[-1]
  if k in self.avoid or (k=='div' and e.get('type')=='vita'):return
  prev=self.block
  if k in ['head','p']:self.end();self.block=k
  if k=='pb':self.page=e.get('n');self.line=None
  if k=='lb':
   self.line=e.get('n')
   if e.get('break')!='no':self.end()
  self.text(e.text)
  for child in e:self.walk(child);self.text(child.tail)
  if k in ['head','p']:self.end();self.block=prev
 def process(self,raw):
  root=ET.fromstring(raw).find('.//{*}text/{*}body')
  self.walk(root);self.end()
  return {'tokens':self.all,'counts':{w:self.cnt[w]for w in sorted(names)},'attestations':self.found}
def normalize(s,hyphen):
 s=re.sub(r'\s*(?=<lb\b[^>]*\bbreak="no")','',s)
 if hyphen:
  s=re.sub(r'(?<=\w)[-¬]\s*<lb\b(?![^>]*\bbreak=)',r'<lb break="no"',s)
  s=re.sub(r'(?<=\w)[-¬](?=<lb\b[^>]*\bbreak="no")','',s)
 return s
def read(s,edition,hyphen):
 return Latin(edition).process(normalize(s,hyphen))
def control():
 s='<TEI><header>secacul</header><text><body><pb n="89ra"/><lb n="37"/><head>¶ <hi>A</hi>co\n<lb n="38" break="no"/>rus.</head><p>Se-\n<lb n="39"/>cacul. <choice><sic>nenufar</sic><corr>nenuphar</corr></choice><note>acorus</note><add>acorus</add> acorusx</p></body></text></TEI>'
 for edition in ('print','corrected'):
  for hyphen in (True,False):
   z=read(s,edition,hyphen)
   assert z['counts']['acorus']==1 and z['counts']['secacul']==int(hyphen)
   assert z['counts']['nenuphar']==int(edition=='corrected')
   assert z['counts']['nenufar']==int(edition=='print')
   assert z['attestations']['acorus'][0]['lb']=='37'
def main():
 control()
 root=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
 Z=Path(os.environ.get('VM_ALC',root.parent/'voy_marginal'/'m26alc.zip'))
 assert hashlib.sha256(Z.read_bytes()).hexdigest()=='6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1'
 out={}
 with zipfile.ZipFile(Z)as z:
  for t,h in books.items():
   f='alcorpus_0.4.0/'+t+'_la.xml'
   raw=z.read(f);assert hashlib.sha256(raw).hexdigest()==h
   s=raw.decode('utf8');d=out[t]=dict(file=f,sha256=h)
   for ed in ('print','corrected'):
    for hyp in (False,True):
     r=read(s,ed,hyp);d[ed+('_dehyphen' if hyp else '')]=r
 print(json.dumps(out,indent=1,ensure_ascii=False))
if __name__=='__main__':main()
