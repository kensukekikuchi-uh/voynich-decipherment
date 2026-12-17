from collections import Counter
import hashlib,re,unicodedata,json
TSHA='1e954a17b157e83f04ea21353ba877f70084b828b812fab3944347ac2888dc11'

def _digest147(s):return hashlib.sha256(s).hexdigest()
def _fp147(x):return _digest147((json.dumps(x,separators=(',',':'),sort_keys=True,ensure_ascii=True)+'\n').encode('ascii'))
def parse147(x):
 assert _digest147(x)==TSHA
 s=x.decode('utf8'); lines=s.splitlines()
 old=[];R=[];sizes=[];tmp=0;tags=[];methods=Counter()
 for line in lines:
  q=''.join(u for u in unicodedata.normalize("NFKD",line)if not unicodedata.combining(u)).lower()
  if line.lstrip().startswith('#'):typ='comment'
  elif not line.strip():typ='empty'
  else:
   words=re.findall('[a-z]+',q);old.extend(words)
   typ='words' if words else 'other'
   if words:
    if re.search(r'[^a-z\s]',q):methods['nonspace']+=1
    if re.search('[0-9]',q):methods['digit']+=1
    if q!=line:methods['normalization']+=1
    R.append(words);tmp+=1
  if typ!='words':
   if tmp:sizes.append(tmp)
   tmp=0
  tags.append(typ)
 if tmp:sizes.append(tmp)
 assert len(old)==10832
 dat=[len(x),_digest147(b'blob '+str(len(x)).encode()+b'\0'+x),hashlib.sha1(b'blob '+str(len(x)).encode()+b'\0'+x).hexdigest(),len(lines),dict(Counter(tags)),dict(Counter(sizes)),dict(Counter(map(len,R))),dict(methods),len(old),len(set(old)),_fp147(old),_fp147(R),_fp147(tags)]
 return dat,R

def tpre147(x):
 r,w=parse147(x)
 a=[y for z in w for y in z]
 return [len(x),_digest147(x),len(a),len(set(a)),_fp147(a),_fp147(w)],r

from pathlib import Path
import sys
assert __debug__
def check147(ref):
 a,b=ref.splitlines(keepends=True)
 assert _digest147(a)=='c848c8eb5e086602be12fb277b56aa09299c03491e47a3b768c2587ae6c24de2'
 assert _digest147(b)=='5cdcbc6752a04d2d6e1bf8976a244003ea29dc16750386de904286cc2c926368'
 p,q=json.loads(b)
 assert p==json.loads(a) and p[1]==TSHA and p==[q[0],TSHA,*q[8:12]]
 assert sum(q[4].values())==q[3] and q[4]['words']==sum(q[6].values())
 assert sum(int(k)*v for k,v in q[5].items())==q[4]['words']
 assert sum(int(k)*v for k,v in q[6].items())==p[2]
 assert 0<p[3]<=p[2] and not q[7]
def main():
 b=Path(__file__).with_name('expected.jsonl').read_bytes()
 check147(b)
 assert len(sys.argv) in (1,2)
 if len(sys.argv)==2:
  p,q=tpre147(Path(sys.argv[1]).read_bytes())
  assert _fp147([p,q])=='5cdcbc6752a04d2d6e1bf8976a244003ea29dc16750386de904286cc2c926368'
  print('TXT extraction verified')
 else:print('Aggregate checks only: passed')
if __name__=='__main__':main()
