from pathlib import Path
import os, hashlib, json, re, base64, unicodedata
from lxml import html
from collections import Counter,defaultdict
C=Path(os.getenv('VM_ASC','../lstrong'));R=Path(os.getenv('VM_ROOT','..'));AY=Path(os.getenv('VM_PHOTO','/tmp/vm-units/raw'))
K=json.loads(Path('key.json').read_text());V=('R49','R50')
editions={'ZL':'ZL3b-n.txt','IT':'calendar/IT2a-n.txt','RF':'calendar/RF1b-er.txt'}
side={'r':(25,28),'v':(26,27)}
med=Path(os.getenv('LEAF_CACHE','/tmp/voy_rv'))
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(data):return json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
def save(name,data):
 p=Path(name);b=dump(data)
 if p.exists():assert p.read_text()==b,name+' changed'
 else:p.write_text(b)
def post(n):
 p=C/('52piko%d.htm'%n);root=html.fromstring(p.read_text());return root.xpath("//div[@class='permanent_entry_text']")[0]
def field(n):
 v=list(post(n).itertext());idx=v.index('Hebrew');assert v.count('Hebrew')==1
 return [p for p in v[idx+1:]if p.strip()]
def normalize(row):
 return ' '.join(unicodedata.normalize('NFC',row).split())
def he(text):
 return re.findall('[א-ת]+',text)
def ids(text,version):
 return [0 if x.isspace()else 1+K[version].index(x)if x in K[version] else -1 for x in text]
def render(seq,ver):
 return ''.join(K[ver][i-1] if 1<=i<=22 else ' ' if i==0 else '?' for i in seq)
def shift(rows,k,v='R49'):
 return [render([1+((i-1+k)%22)if i>0 else i for i in ids(t,v)],v) for t in rows]
def digest(rows):
 return sha(('\n'.join(rows)+'\n').encode())
def page(folio,ed):
 for l in (R/editions[ed]).read_text('latin1').splitlines():
  m=re.match(r'^<'+folio+r'\.(\d+),.([A-Za-z0-9]+)>\s*(.*)$',l)
  if not m:continue
  n,kind,txt=m.groups()
  if kind not in ('P0','Pc'):continue
  s=re.sub(r'<[^>]*>',lambda x:'.' if x.group()in('<->','<~>')else '',txt)
  yield int(n),kind,s
def alphabets():
 import itertools
 for g,ii,sr,last in itertools.product([False,True],repeat=4):
  a=K['EVA'][:]
  if g:a[7]='g'
  if ii:a[16]='ii'
  if sr:a[3],a[11]=a[11],a[3]
  if last:a[20],a[21]=a[21],a[20]
  yield a
def scan(w,alphabet):
 if not re.fullmatch('[a-z]+',w):return None
 j=0;d=[]
 while j<len(w):
  choices=[(len(v),i+1) for i,v in enumerate(alphabet) if w.startswith(v,j)]
  if not choices:return None
  n,i=max(choices);j+=n;d.append(i)
 return tuple(d)
if __name__=='__main__':
 assert len(set(K['sheet']))==len(set(K['R49']))==len(set(K['R50']))==22
 assert set(K['sheet'])==set(K['R49'])==set(K['R50'])
 assert len(list(alphabets()))==16
 assert scan('kchokchy',K['EVA'])==tuple(K['demo'][0][:6])
