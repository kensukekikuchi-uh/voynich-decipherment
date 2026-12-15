"""Ruthenian positive controls and a single precommitted independent image test."""
from pathlib import Path
import sys,re,json,html,hashlib,random,subprocess
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'round18-chornyi-transfer'))
import keys as k
c=k.c
ARCHIVE={
 'ukr-izhttp.htm':('http://izbornyk.org.ua/gramxiv/grb02.htm','07c4fe5b838739949f3c3f8d5f7e26447dbbd4299221ad4a10a641eeb6e887b9'),
 'ukr-lithttp.htm':('http://litopys.org.ua/gramxiv/grb02.htm','ea41f9b9ee9d612452905fd13a797f8aa7b37d992ca4bdbce0ccc736c5d642e1')}
CHOICE={12:['далъ ѥсмь','слузѣ своѥму','иванови'],20:['коупилъ','панъ','петръ']}
def lock(n):
 for row in (D/n).read_text().splitlines():
  h,f=row.split('  ',1)
  assert c.sha((D/f).read_bytes())==h
def authentic():
 check={}
 for fn,(url,h)in ARCHIVE.items():
  p=c.C/fn
  if not p.exists()and '--fetch'in sys.argv:
   raw=subprocess.check_output(['curl','-fsSL','--max-time','90',url]);assert c.sha(raw)==h
   p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb')as f:f.write(raw)
  raw=p.read_bytes();assert c.sha(raw)==h
  src=raw.decode('cp1251')
  for doc,groups in CHOICE.items():
   u=src.split(f'id="gr{doc}"')[1].split(f'id="gr{doc+1}"')[0]
   marked=re.findall(r'<p class=KT>.*?</p>',u,re.S)
   line=html.unescape(re.sub('<[^>]*>','',re.sub(r'<(sup|strong).*?</\1>','',' '.join(marked),flags=re.S)))
   line=re.sub('[^а-яґіїєѣѥ]+',' ',line.lower()).strip()
   assert line.count(' '.join(groups))==1
   assert set(' '.join(groups))<=c.alphabet | set('ѥѣъ ')
   slot=line[:line.index(' '.join(groups))].split()
   witness=dict(word=1+len(slot),sha256=c.sha(line.encode()),consonants=[c.cons(v)for v in groups])
   assert check.setdefault(doc,witness)==witness
 assert check[12]['consonants']==['ДЛСМ','СЛЗСВМ','ВНВ']
 assert check[20]['consonants']==['КПЛ','ПН','ПТР']
 return check
def choose():
 key=json.loads((k.D/'keys.json').read_text())['keys']
 assert len(key)==21
 src=[c.study.read(ed,split)[1]for ed in ('ZL','IT')for split in (False,True)]
 skip=set();skip3=set()
 for v in src:
  for row in v.values():
   if not re.fullmatch(r'f(?:[1-9]|10|77)[rv]',row['page']):continue
   for span in c.words(row):
    skip.update(span)
    skip3.update(zip(span,span[1:],span[2:]))
 trials=[];inspected=0
 for loc,row in src[0].items():
  if not re.fullmatch('f1[1-5][rv]',row['page'])or row['kind']!='P0'or row['hand']!='1':continue
  if not all(loc in v and v[loc]['kind']=='P0' and v[loc]['page']==row['page'] for v in src):continue
  for j in range(len(row['w'])-2):
   inspected+=1
   words=tuple(row['w'][j:j+3])
   if not all(c.valid(w)for w in words)or words in skip3 or sum(w not in skip for w in words)<2:continue
   if not all(v[loc]['w'][j:j+3]==list(words)and v[loc]['b'][j:j+2]==['.','.']for v in src):continue
   pred=[k.apply(w,key)for w in words]
   if any(not s or len(s)<2 for s in pred):continue
   l=list(map(len,pred));d=sum(abs(a-b)for a,b in zip(l,(4,6,3)))
   if not 11<=sum(l)<=15 or d>4:continue
   t=(d,int(row['page'][1:-1]),row['page'][-1],int(loc.split('.')[1]),j)
   trials.append((t,dict(loc=loc,start=j+1,w=list(words),fresh=[w not in skip for w in words],prediction=pred,d=d)))
 if not trials:return None
 chosen=min(trials,key=lambda z:z[0])[1]
 return dict(inspected=inspected,eligible=len(trials),chosen=chosen)
def scramble(s,rng):
 ns=list(map(len,s));chars=list(''.join(s));rng.shuffle(chars);i=0;out=[]
 for n in ns:out.append(''.join(chars[i:i+n]));i+=n
 return out
def generate():
 lock('START')
 w=authentic();v=choose()
 if not v:return dict(control=w,target=None)
 x=w[12]['consonants'];z=w[20]['consonants'];y=v['chosen']['prediction']
 rng=random.Random(12152026031149)
 tests=[('long',x),('short',z),('native',y),('shuffled_long',scramble(x,rng)),('shuffled_native',scramble(y,rng))]
 rng.shuffle(tests)
 return dict(control=w,target=v,masks={a:dict(group=n,shown=t)for a,(n,t) in zip('ABCDE',tests)})
if __name__=='__main__':
 out=generate()
 b=json.dumps(out,indent=1,ensure_ascii=False)+'\n'
 f=D/'masked.json'
 if '--record'in sys.argv:
  with f.open('x')as g:g.write(b)
 else:assert f.read_text()==b
 print(c.sha(b.encode()))
 print({j:' / '.join(t['shown'])for j,t in out.get('masks',{}).items()})
