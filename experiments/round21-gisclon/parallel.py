"""Printed lexical order control only; these books are not asserted textual sources."""
from alphabet import *
from position import events,P
import latin,zipfile
class Pair(latin.Latin):
 def __init__(self,reading):
  super().__init__(reading)
  self.addr=defaultdict(list);self.prev=None;self.tokens=Counter();self.encoded=Counter();self.big=0
 def walk(self,e):
  bound=e.tag.rsplit('}',1)[-1] in ('p','head')
  if bound:self.end();self.prev=None
  super().walk(e)
  if bound:self.prev=None
 def end(self):
  if not self.buf:return
  now=''.join(self.buf).lower()
  if now in ('cum','semine'):self.tokens[now]+=1
  if self.prev:
   w,where=self.prev
   self.big+=1
   if w in ('cum','semine') and now in ('cum','semine'):
    self.addr[w+' '+now].append([where,self.start])
   # Always encode a real adjacent pair independently of our native tests.
   if w=='cum' or now=='semine':
    e=['chan' if t=='cum' else 'saiin' if t=='semine' else 'x' for t in (w,now)]
    self.encoded.update(events(e,P))
  self.prev=now,self.start
  super().end()
 def report(self):
  pos=len(self.addr['cum semine']);rev=len(self.addr['semine cum'])
  assert self.encoded['adjacent']==pos
  same=sum((a[0],a[1])==(b[0],b[1]) for a,b in self.addr['cum semine'])
  return {'tokens':self.all,'pair_slots':self.big,'words':self.tokens,'ordered_adjacent':pos,'opposite_adjacent':rev,'same_pb_lb':same,'planted_recovered':self.encoded['adjacent'],'addresses_pb_lb_block':dict(self.addr)}
def run(text,e='print',h=False):
 a=Pair(e)
 a.process(latin.normalize(text,h))
 return a.report()
def test():
 latin.control()
 a=run('<TEI><text><body><head>cum</head><p>semine cum</p><p>semine. <hi>C</hi>um <lb n="34"/>se<lb n="35" break="no"/>mine <note>cum semine</note></p></body></text></TEI>')
 assert a['ordered_adjacent']==a['planted_recovered']==1 and a['opposite_adjacent']==2
 assert a['words']==dict(cum=3,semine=3)
if __name__=='__main__':
 test()
 Z=Path(os.environ.get('VM_ALC',R.parent/'voy_marginal'/'m26alc.zip'))
 assert sha(Z.read_bytes())=='6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1'
 out={}
 with zipfile.ZipFile(Z)as z:
  for t,h in latin.books.items():
   f='alcorpus_0.4.0/'+t+'_la.xml'
   raw=z.read(f);assert sha(raw)==h
   s=raw.decode('utf8');d=out[t]=dict(file=f,sha256=h)
   for ed in ('print',):
    for hyp in (False,True):
     d[ed+('_dehyphen' if hyp else '')]=run(s,ed,hyp)
 print(json.dumps(out,ensure_ascii=False,indent=1))
