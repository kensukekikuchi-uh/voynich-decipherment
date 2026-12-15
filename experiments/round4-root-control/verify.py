import pathlib,json,hashlib
from originals import cache
q=json.load(open("checked.json"))
assert len(q)==46
for k,v in q.items():
 assert hashlib.sha256((cache/k).read_bytes()).hexdigest()==v["sha256"],k
r=json.load(open("observations.json"))["images"]
allcodes=[]
for k,codes in r.items():
 assert k in q
 for c in codes.split():
  assert len(c)==5 and all(a in b+'?' for a,b in zip(c,('BRL','SMF','UHD','YN','FCN')))
  allcodes.append(c)
assert not any(c.startswith('RS') for c in allcodes)
print(len(q),"sources verified;",len(r),"plates,",len(allcodes),"observation codes incl. priors; no RS. No independent sensitivity estimate.")

