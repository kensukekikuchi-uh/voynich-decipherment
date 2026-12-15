#!/usr/bin/env python3
"""Check the 6 nominal anchors, boundary counts and published source alignment.
Only IVTFF files are needed by default. Optionally pass one directory of source files."""
from pathlib import Path
import sys, hashlib, json, html, re, os
vm=Path(os.environ.get("VM_ROOT",Path(__file__).resolve().parent.parent))
counter={}
paths={
'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
'IT':('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
'RF':('structure/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'),
}
sigs=[("shol","cphoy"),("chor","kos"),("shos","cfhol")]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for source,(name,hash0) in paths.items():
 p=vm/name
 assert sha(p)==hash0
 rows=[]
 for i,anchor in zip((7,8,9),sigs):
  line=next(s.split(None,1)[1]for s in p.read_bytes().decode("latin1").splitlines()if s.startswith("<f1r."+str(i)+","))
  row=re.sub(r"<[^>]+>","",line)
  sites=[]
  for sep in ("[.]","[.,]"):
   terms=re.split(sep,row)
   off=terms.index(anchor[0]);assert terms[off+1]==anchor[1]
   sites.append(dict(count=len(terms),start=off+1))
   if i==7:assert "odar" in terms
  rows.append(dict(locus=i,anchors=anchor,punctuation_only_first=line.split('.')[0]if i==7 else None,
                   dots=sites[0],dots_commas=sites[1]))
 counter[source]=rows
if len(sys.argv)>1:
 sd=Path(sys.argv[1])
 def checked(name):
  p=sd/name
  if p.exists():
   assert sha(p)==src[name]["sha256"],(name,sha(p))
   return p
 src=json.loads(Path("sources.json").read_text())
 for name in src:
  if name not in ("pr.html","veter.html","voyager.html"):
   checked(name)
 if (sd/"h1r.htm").exists():
  s=(sd/"h1r.htm").read_bytes().decode("latin1")
  a=[html.unescape(r).split() for r in re.findall(r'<font face="EVA Hand 1">(.*?)</font>',s,re.S)][5:8]
  assert [len(row)for row in a]==[10,9,7]
  assert a[0][:3]==['ü','odar','O"y'] and a[-1][-3:]==['dain','os','teody']
  assert [tuple(row[x:x+2])for row,x in zip(a,(3,7,1))]==[("Shol","cPhoy"),("chor","kos"),("Shos","cFhol")]
  assert sum(map(len,a))-3==23
 if (sd/"pr.html").exists():
  raw=(sd/'pr.html').read_text().split('\f')
  def page(k):return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]*>',' ',raw[k-1])))
  for k,fields in [(7,['Shol (→ *kailom)','chor (→ *h₁er-)','Shos (→ *kailom']),
                   (9,['Vodar O"','cPhoy and cFhol = Heaven','Kos = earth','dain chor kos','daiin Shos cFhol Shody']),
                   (11,['EVA-letter “o” is transformed to','/a/'])]:
   for t in fields:assert t in page(k),(k,t)
 if (sd/'veter.html').exists():
  text=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]*>',' ',(sd/'veter.html').read_text())))
  assert [re.findall(r'\b(?:hemelẽ|erdẽ|hemel|hemelen|hemell|erden)\b',text[m.start():m.start()+165])[:3]for m in re.finditer(r'\bVader\b',text)]==[['hemelẽ','erdẽ','hemel'],['hemelen','hemell','erden']]
print(json.dumps(counter,indent=2))
