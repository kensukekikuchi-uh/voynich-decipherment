"""Immutable source identification, conservative surface runs, held-out historical and native position sets."""
import os,re,json,html,hashlib,sys,subprocess,unicodedata
from collections import Counter,defaultdict
from pathlib import Path
from typing import NamedTuple
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'round18-chornyi-transfer'))
import keys as k
c=k.c
ROOT=Path(os.environ.get('RUTHENIAN_CACHE',str(c.C/'uk20')))
FILES=json.loads((D/'sources.json').read_text())
def lock(name):
 for row in (D/name).read_text().splitlines():
  h,n=row.split('  ',1)
  assert c.sha((D/n).read_bytes())==h,n
def fetch(n):
 p=ROOT/n;data=FILES[n]
 if not p.exists() and '--fetch'in sys.argv:
  b=subprocess.check_output(['curl','-fsSL','--max-time','150','--retry','2',data['url']])
  assert c.sha(b)==data['sha256'],n;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b)
 b=p.read_bytes();assert c.sha(b)==data['sha256'],n
 return b.decode('cp1251' if n.endswith('.htm')else'utf8')
# Keep й as one explicit consonant, do not expand or substitute other letters.
ALLOWED=c.alphabet|set('ыэъѥѣѧѫѡѻѹүӕꙋω')
DIACRITICS=dict.fromkeys(map(ord,'\u0308\u0307\u030f\u0300\u030b\u0301\u0311\u0313\u0304'))
class Word(NamedTuple):
 val:str
 doc:str
 place:str
 ix:int
 pos:str
 head:int
 rel:str
def lex(s):
 t=s.lower().translate(DIACRITICS)
 if not t or not set(t)<=ALLOWED or not c.cons(t):return ''
 return t
def segments(rows):
 bag=[]
 for row in rows:
  if row is None or not row.val:
   if bag:yield tuple(bag)
   bag=[]
  else:bag.append(row)
 if bag:yield tuple(bag)
def charter(page,doc,para):
 # Reject lexical abbreviations, alternative readings, lacunae and contractions.
 para=re.sub(r'<(sup|strong)\b.*?</\1>','',para,flags=re.S)
 para=html.unescape(re.sub('<[^>]*>','',para)).replace('\xa0',' ')
 for j,t in enumerate(re.findall(r'[^\s.,:;!?|—«»]+|[.,:;!?|—«»]',para),1):
  form=lex(t)
  yield Word(form,'P'+str(doc),f'P{doc}.{page}',j,'',-1,'')if form else None
def pesh():
 sets={'train':[],'eval':[]};which={}
 for i in (3,4,5):
  t=fetch('grb0%d.htm'%i)
  for n,a in re.findall(r'id="gr(\d+)"(.*?)(?=id="gr\d+"|\Z)',t,re.S):
   n=int(n);part='eval'if n>60 else'train'
   assert n not in which and 21<=n<=85;which[n]=part
   paras=re.findall(r'<p class=KT>(.*?)</p>',a,re.S)
   assert paras,(n,i)
   for j,para in enumerate(paras,1):sets[part].extend(segments(charter(j,n,para)))
 assert sorted(which)==list(range(21,86))
 return sets
def ud_words(d,block):
 loc=re.search(r'^# sent_id = ([^\n]+)',block,re.M)
 for text in block.splitlines():
  if text.startswith('#')or not text.strip():continue
  cols=text.split('\t')
  if not cols[0].isdecimal()or len(cols)!=10 or not loc:yield None;continue
  ix,s,lemma,up,_,_,head,rel,_,_=cols
  if up in ('PUNCT','X','SYM')or not head.isdecimal():yield None;continue
  yield Word(lex(s),d,loc[1],int(ix),up,int(head),rel.split(':')[0])
def ud(key):
 q={'train':[],'eval':[]};names=set()
 for src in ('train','dev','test'):
  part='train'if src=='train'else'eval'
  t=fetch(f'orv_{key}-ud-{src}.conllu')
  for section in re.split(r'^# newdoc(?: id|_id)? = ',t,flags=re.M)[1:]:
   d,body=section.split('\n',1);d=d.strip().replace('/','__')
   if not d.startswith('polotsk__'if key=='ruthenian'else'gvnp__'):continue
   assert d not in names,d;names.add(d)
   for block in re.split(r'\n\s*\n',body):
    q[part].extend(segments(ud_words(d,block)))
 return q
def corpus():
 lock('START')
 x={'P':pesh(),'U':ud('ruthenian'),'N':ud('rnc')}
 for src,expect in zip(('P','U','N'),((40,25),(262,69),(8,7))):
  a,b=[{seq[0].doc for seq in x[src][p]}for p in ('train','eval')]
  assert not a&b
  assert (len(a),len(b))==expect,(src,len(a),len(b))
 return x
def windows(values):
 for run in values:
  for j in range(len(run)-2):
   yield run[j:j+3],run[j+3]if j+3<len(run)else None
def grammar(w):
 ids=[x.ix for x in w]
 if len(ids)!=3 or not all(n==i+ids[0]for i,n in enumerate(ids)):return False
 for v in w:
  if v.pos!='VERB':continue
  children=[x for x in w if x.head==v.ix]
  if len(children)==2 and any(x.rel in ('nsubj','obj','iobj')for x in children):return True
 return False
def native():
 key=json.loads((k.D/'keys.json').read_text())['keys'];assert len(key)==21
 src=[c.study.read(ed,split)[1]for ed in ('ZL','IT')for split in (False,True)]
 skip=set();skip3=set()
 for item in src:
  for row in item.values():
   if not re.fullmatch(r'f(?:[1-9]|1[0-6]|77)[rv]',row['page']):continue
   for span in c.words(row):
    skip.update(span);skip3.update(zip(span,span[1:],span[2:]))
 n=Counter();tests=[];found=set()
 for loc,row in src[0].items():
  if not re.fullmatch('f(?:1[7-9]|2[0-4])[rv]',row['page'])or row['kind']!='P0'or row['hand']!='1':continue
  n['ZL_lines']+=1;found.add(row['page']);n['ZL_windows']+=max(0,len(row['w'])-2)
  if not all(loc in v and v[loc]['kind']=='P0' and v[loc]['page']==row['page']for v in src):continue
  n['shared_lines']+=1
  def acceptable(j,m):
   w=row['w'][j:j+m]
   return len(w)==m and all(c.valid(y)for y in w)and all(v[loc]['w'][j:j+m]==w and v[loc]['b'][j:j+m-1]==['.']*(m-1)for v in src)
  for j in range(len(row['w'])-2):
   if not acceptable(j,3):continue
   n['same_position']+=1
   w=tuple(row['w'][j:j+3])
   if w in skip3:continue
   n['new_triple']+=1
   prediction=tuple(k.apply(t,key)for t in w)
   if not all(prediction):continue
   n['mapped']+=1
   novel=sum(t not in skip for t in w)
   if novel>=2:n['new_two']+=1
   nxt=k.apply(row['w'][j+3],key)if acceptable(j,4)else None
   if nxt:n['with_following']+=1
   tests.append(dict(loc=loc,j=j+1,words=w,prediction=prediction,n_new=novel,following=nxt))
 return dict(counts=dict(n),faces=sorted(found),prediction_hash=c.digest(tests)),tests
if __name__=='__main__':
 x=corpus()
 for name,v in x.items():
  for part,runs in v.items():print(name,part,len({r[0].doc for r in runs}),sum(map(len,runs)),len(runs))
