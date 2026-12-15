"""Reduce manually obtained §4 Web text to a short target-only concordance. No external network.
usage: python author.py /path/input.json > witness.json ; see README for the exact input schema."""
import hashlib,json,sys,unicodedata
from collections import Counter
def nfc(s):return unicodedata.normalize("NFC",s)
def n(s):return ''.join(x for x in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(x))
def digest(tokens):return hashlib.sha256(" ".join(tokens).encode()).hexdigest()
data=json.load(open(sys.argv[1]))
out={}
for fol in ('f36r','f37r','f42r','f83r','f84r','f115r'):
 d=data[fol]
 a,b=map(lambda k:[nfc(s) for s in d[k]],'xy')
 assert len(a)==len(b)
 assert all(not any(x.isspace() for x in s) for s in a+b)
 rows=[]
 for j,(g,l) in enumerate(zip(a,b),1):
  if g not in ('daiin','dain'):continue
  assert all(c.isalpha() for c in l)
  rows.append([j,{'daiin':'A','dain':'B'}[g],{'aliī':'I','hālī':'H','aliō':'O','hālō':'V'}.get(l.lower(),'?'+l),l[0].isupper()])
 out[fol]=dict(n=len(a),xSHA=digest(a),ySHA=digest(b),rows=rows)
print(json.dumps(out,ensure_ascii=False,indent=1))
