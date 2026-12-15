"""Build position and initial-symbol records. No text of recipes or full catalogue phrases stored."""
from pathlib import Path
from hashlib import sha256
import json,os,re
from scan import source,B,C
P15='f88r f88v f89r1 f89r2 f89v2 f89v1'.split()
P19='f99r f99v f100r f100v f101r f101v f102r1 f102r2 f102v2 f102v1'.split()
P20=['f'+str(i)+s for i in [*range(103,109),*range(111,117)]for s in 'rv' if i!=116 or s=='r']
def read(n):return json.loads((B/n).read_text())
def eq(p,h):assert sha256(p.read_bytes()).hexdigest()==h,p
def textref(name,env):
 info=read('texts.json')[name]
 root=Path(os.environ.get(env,'/tmp/voy_ing' if name=='glasgow' else str(C)))
 eq(root/(name+'.pdf'),info['file_sha256'])
 t=root/(name+'.txt');eq(t,info['text_sha256'])
 return t.read_text().split('\n')
def external():
 lines=textref('glasgow','GLASGOW_CACHE')
 g=[]
 for t in range(1397,4687):
  s=lines[t-1].strip()
  if not (not lines[t-2].strip() or re.match('^[A-Z]{2}',s) or lines[t-1].startswith('\f')):continue
  w=re.match('^[A-Z][a-zA-Zþʒ]{2,}',s)
  if not w or w.group()in ('Take','Olibanum','Iois','Fol','Elefanciosis'):continue
  g.append([t,w[0][0].lower(),w[0][1].lower()])
 p={k:[[y,z,b]for y,z,b in v]for k,v in source().items()}
 h=textref('hexham','ORDER_CACHE')
 st=' '.join(' '.join(h[168:194]).split()).split('In primis ')[1].replace('d. Summa 48 s. 7 d. Item ','d.; Item ')
 inventory=[]
 for i,x in enumerate(st.split(';')[:79],1):
  ws=x.replace('/',' ').split()
  if ws[0]=='Item':ws=ws[1:]
  if ws[0].isdigit()or ws[0]=='I':ws=ws[1:]
  assert ws and re.match('[A-Za-z]',ws[0])
  inventory.append([i,ws[0][0].lower()])
 assert inventory[61]==[62,'o']and inventory[78]==[79,'s']
 windows={str(i+1)+'-'+str(j):inventory[i:j]for i,j in zip([0,10,20,30,40,50,61,71],[10,20,30,40,50,61,71,79])}
 return dict(glasgow=g,pepys=p,hexham=windows)
def rawfile(v):
 info=read('texts.json')['ivtff'][v];f=info['source']
 for root in [Path(os.environ.get('IVTFF_DIR',str(B))),B.parent,B.parent/'structure']:
  p=root/f
  if p.exists():eq(p,info['sha256']);return p.read_text(encoding='latin1').splitlines()
 raise FileNotFoundError(f)
def raw(v):
 idx={};cont=set();last=None
 for line in rawfile(v):
  m=re.fullmatch(r'<(f[^.>]+)\.(\d+),(.)(Lc|Lf|P0)>\s*(.*)',line)
  if not m:continue
  k,n,sep,t,u=m.groups();n=int(n)
  if t=='P0' and k not in P20 or t!='P0'and k not in P15+P19:continue
  if t!='P0' and sep=='+':
   assert last[0]==k and last[2]==t
   cont.add(last);continue
  last=(k,n,t)
  assert last not in idx
  idx[last]=u.strip()
 return {j:(''if j in cont else s)for j,s in idx.items()}
def unit(s):
 chars=re.findall('c[ktpf]h|ch|sh|[a-z]',s)if re.fullmatch('[a-z]+',s)else []
 return (chars+[None,None])[:2]
def simplify(x):
 return re.sub(r'<![0-9]+[a-z]?>','',x.strip())
def body(x):
 words=x.removeprefix('<%>').split('.')
 a,b=unit(simplify(words[0]));c=unit(simplify(words[1]))[0]if len(words)>1 else None
 return [a,b,c]
def vms():
 z=raw('ZL')
 d={}
 for v in read('texts.json')['ivtff']:
  a=raw(v);out={g:{}for g in ['lf','lc','lines']}
  for p in P15+P19:
   band=0
   for k,n,t in z:
    if k!=p:continue
    if t=='Lc':band=n
    out[t.lower()].setdefault(k,[]).append([n,band,*unit(simplify(a.get((k,n,t),'')))])
  for p in P20:
   rows=[]
   for (k,n,t),u in z.items():
    if p!=k or t!='P0' or '<%>'not in u:continue
    assert u.startswith('<%>'),(k,n)
    nxt=(k,n+1,t)
    eligible=nxt in z and '<%>'not in z[nxt]
    nx=body(a.get(nxt,''))[0]if eligible else None
    rows.append([n,n+1 if eligible else None,*body(a.get((k,n,t),'')),nx])
   assert rows
   out['lines'][p]=rows
  d[v]=out
 return d
def run():return dict(reference=external(),v=vms(),p15=P15,p19=P19,p20=P20)
if __name__=='__main__':
 obj=run();(B/'initials.json').write_text(json.dumps(obj,separators=(',',':'))+'\n')
 print('Training initials:',len(obj['reference']['glasgow']),''.join(z[1]for z in obj['reference']['glasgow']))
 for v,z in obj['v'].items():
  for a,g in z.items():
   print(v,a,sum(len(r)for r in g.values()),sum(x[2]!=None for r in g.values()for x in r))
