"""Locked source side for neutral rolling window comparison. No untrusted code or sequence accessed."""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import sys,json,os,re
D=Path(__file__).resolve().parent;R=Path(os.environ['VM_ROOT'])
files={'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
       'IT':('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')}
def serial(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode()+b'\n'
def hashx(x):return sha256(x).hexdigest()
def main():
 pairs=[];loci=[];counts={};examples={};tot=0
 for tag,(p,chk)in files.items():
  inp=(R/p).read_bytes();assert hashx(inp)==chk
  for n,s in enumerate(inp.decode('latin1').splitlines(),1):
   if not re.match(r'<f(?:7v|68r|102r)\d*\.',s):continue
   m=re.fullmatch(r'<(f(?:7v|68r|102r)\d*)\.(\d+),([^>]+)>\s*(.*)',s);assert m,s
   page,line,typ,raw=m.groups()
   txt=re.sub(r'<![^>]*>|<%>|<\$>','',raw)
   # Preserve both neighbours of a comma/figure as one failed/coarse dot-field.
   fields=txt.split('.');hard=[bool(re.fullmatch('[a-z]+',tok))for tok in fields]
   ident=tag+':'+page+'.'+line
   rec=dict(tag=tag,page=page,no=int(line),index1=n,typ=typ,raw=s,clean=txt,fields=fields,hard=hard)
   loci.append(rec)
   rec2=counts.setdefault(tag+':'+page,dict(loci=0,hard=0,lengths=Counter()))
   rec2['loci']+=1;rec2['hard']+=sum(hard)
   for i in range(len(fields)):
    if not hard[i]:continue
    for j in range(i+1,len(fields)+1):
     if not hard[j-1]:break
     if j-i<3:continue
     row=dict(locus=ident,t=typ,startDotField1=i+1,lastDotField1=j,words=fields[i:j])
     pairs.append(row);rec2['lengths'][j-i]+=1;tot+=1
     if j-i in (4,6):
      ex=examples.setdefault(tag+':'+str(j-i),[])
      if len(ex)<2:ex.append(row)
  print(tag,sum(k['loci']for a,k in counts.items()if a.startswith(tag+':')))
 print([(k,u['loci'],u['hard'],sum(u['lengths'].values()),[u['lengths'][i]for i in range(3,10)],max(u['lengths'],default=0))for k,u in counts.items()])
 for name,cont in (('loci',loci),('windows',pairs),('counts',counts),('examples',examples)):
  b=serial(cont);p=D/(name+'.json')
  if '--check'in sys.argv:assert p.read_bytes()==b
  else:p.write_bytes(b)
  print(name,hashx(b))
 print('total',tot)
if __name__=='__main__':main()
