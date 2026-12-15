"""Input checks, canonicalization and parsers. No source text replicated in this bundle."""
import collections,hashlib,io,itertools,json,os,re,unicodedata,zipfile
from pathlib import Path
from functools import lru_cache
from collections import Counter,defaultdict
D=Path(os.environ.get('IVA_INPUT','/tmp/vm-units/iva'))
RAW=Path(os.environ.get('IVA_RAW','/tmp/vm-units/raw'))
ZL=Path(os.environ.get('ZL','../ZL3b-n.txt'))
IT=Path(os.environ.get('IT','../structure/IT2a-n.txt'))
UD=('ITTB','LLCT','UDante','PROIEL','Perseus')
RANGES={'Q20':(103,116),'Q13':(75,84)}
def ud(n,s):
 return 'la_'+n.lower()+'-ud-'+s+'.conllu'
def sha(f):
 return hashlib.sha256(f.read_bytes()).hexdigest()
def out(name,data):
 s=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True,allow_nan=False)+'\n'
 if not Path(name).exists():Path(name).write_text(s)
 elif Path(name).read_text()!=s:raise AssertionError('different '+name)
def sources():
 inp={ZL:'https://www.voynich.nu/data/ZL3b-n.txt',IT:'https://www.voynich.nu/data/IT2a-n.txt',
 D/'key.pdf':'https://www.voynichcode.org/wp-content/uploads/2024/08/Voynich_codebreaking_tutorial.pdf',
 D/'trans.pdf':'https://www.voynichcode.org/wp-content/uploads/2025/12/Voynich_Transctipt_Altrideicktus_25-1.pdf',
 D/'deal.pdf':'https://www.voynichcode.org/wp-content/uploads/2025/12/Voynich_Dialects_Altrideicktus_25.pdf'}
 for n in UD:
  for sp in ('train','test'):
   p=ud(n,sp);inp[D/p]='https://raw.githubusercontent.com/UniversalDependencies/UD_Latin-'+n+'/master/'+p
 for n,oid in [('65v',1006191),('66r',1006192),('68r',1006196)]:
  inp[RAW/('f'+n+'.jpg')]='https://collections.library.yale.edu/iiif/2/'+str(oid)+'/full/full/0/default.jpg'
 out('sources.json',{p.name:{'url':v,'sha256':sha(p)}for p,v in inp.items()})
@lru_cache(maxsize=240000)
def canon(x):
 x=''.join(c for c in unicodedata.normalize('NFD',x.lower()) if not unicodedata.combining(c)).replace('j','i').replace('v','u')
 return x if re.fullmatch('[a-z]+',x) else None
def udrows(n,split):
 row=[]
 for line in (D/ud(n,split)).open(encoding='utf8'):
  if not line.strip():
   if row:yield row
   row=[]
  elif not line.startswith('#'):
   fields=line.rstrip('\n').split('\t')
   if fields[0].isdecimal():row.append(canon(fields[1]))
 if row:yield row
def dictionaries():
 a=Counter();b=Counter();c=Counter();meta={}
 for n in UD:
  d={}
  for split in ('train','test'):
   x=Counter(w for row in udrows(n,split) for w in row if w)
   d[split]=dict(tokens=sum(x.values()),types=len(x))
   if split=='train':
    a.update(x)
    if n in UD[:3]:b.update(x)
   else:c.update(x)
  meta[n]=d
 return a,b,c,meta
def parse(f):
 result={}
 for line in f.read_bytes().decode('latin1').splitlines():
  m=re.match(r'^<(f(\d+)[rv]\d*\.\d+),.P0>\s*(.*)$',line)
  if not m:continue
  s=m[3].split('#')[0].strip().replace('<->','.')
  s=re.sub(r'<![^>]*>|<[#$%]>','',s)
  assert m[1]not in result
  result[m[1]]=(int(m[2]),[x for x in s.split('.')if x])
 return result
def prose():
 zl,it=parse(ZL),parse(IT);allruns={}
 for k,(lo,hi)in RANGES.items():
  r={i:Counter()for i in ('slots','zl','agree')};lines=0;fol=set()
  for label,(f,row)in zl.items():
   if not lo<=f<=hi:continue
   lines+=1;fol.add(label.split('.')[0])
   r['slots'].update(row)
   clean=Counter(w for w in row if re.fullmatch('[a-z]+',w))
   r['zl'].update(clean);r['agree'].update(clean&Counter(it.get(label,(0,[]))[1]))
  allruns[k]=(r,dict(lines=lines,faces=sorted(fol)))
 return allruns
def authored():
 import fitz
 # Layout uses hard newlines inside words and records tagged P/P1/etc.
 pages=fitz.open(D/'trans.pdf')
 s='\n'.join(x.get_text()for x in pages)
 result=defaultdict(dict)
 mt=re.findall(r'<(f(\d+)[rvRV]\.P\d*\.\d+[A-Z]?;H)>([^<]*)',s)
 for tag,n,tx in mt:
  for k,(lo,hi)in RANGES.items():
   if not lo<=int(n)<=hi:continue
   assert tag not in result[k] and not re.search(r'[^a-zA-Z.*\s]',tx)
   # Remove formatting line wraps; retained literal blanks make a word invalid in strict mode.
   joined=re.sub(r'\s*\n\s*','',tx.strip())
   result[k][tag]=joined.split('.') if joined else []
 assert {k:len(v)for k,v in result.items()}=={'Q20':1060,'Q13':719}
 return result
if __name__=='__main__':sources();print({k:(t['lines'],len(t['faces']))for k,(r,t) in prose().items()})

