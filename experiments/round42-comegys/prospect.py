from audit import *
def heldout(path):
 raw=path.read_text()
 row=json.loads(re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>',raw).group(1))['props']['pageProps']['data']
 assert str(row['book_number'])=='11' and 'm42x'+row['folio']==path.stem
 tx=[t for t in row['texts'].get('nahuatl_col',[]) if t['type']=='transcription']
 return tx[0]['markdown'] if len(tx)==1 else None
def tokenize(tx):
 txt=unicodedata.normalize('NFC',tx.lower())
 plain=''.join(c if (unicodedata.category(c).startswith('M') or 'LATIN' in unicodedata.name(c,'') and c.isalpha()) else ' ' for c in txt)
 return txt,list(re.finditer(r'\S+',plain))
def lookup(target):
 res=defaultdict(set)
 for v in ('ZL3b-n.txt','IT2a-n.txt'):
  for ln in (root/v).read_text('latin1').splitlines():
   m=re.match(r'<(f[^.>]+\.\d+),.(\w\w)>\s*(.*)',ln)
   if not m or m[1]=='f89v2.26':continue
   s=re.sub('<![^>]*>','',m[3]).replace('<%>','').replace('<$>','')
   for fragment in s.split('<->'):
    t=fragment.split('.')
    for a,b in zip(t,t[1:]):
     if (a,b) in target:res[v].add((m[1],a,b))
 both=res['ZL3b-n.txt']&res['IT2a-n.txt']
 return dict(counts={n:len(r) for n,r in res.items()},both=len(both),first=sorted(both)[:3])
def test():
 tables={}
 for start in (127,206):
  names=[str(n)+s for n in range(start,start+10) for s in 'rv']
  c=Counter();seen=[];neighbors=set();found=[];dg={};missing=[]
  for n in names:
   f=root/f'm42x{n}.html'
   if not f.exists():missing.append(n);continue
   tx=heldout(f)
   if not tx:missing.append(n);continue
   dg[n]=hashlib.sha256(tx.encode()).hexdigest()
   txt,rr=tokenize(tx)
   c['words']+=len(rr)
   for j,m in enumerate(rr):
    if m[0]!='aio':continue
    c['aio']+=1;seen.append((n,j+1))
    for near in [j-1,j+1]:
     if not (0<=near<len(rr)):continue
     adjacent=rr[near][0]
     l,r=(rr[i] for i in sorted((j,near)))
     c['wide']+=1;c['wide_covered']+=bool(spell(adjacent))
     if len(adjacent)<3 or adjacent=='aio':continue
     if not re.fullmatch(r'[ \t,]+',txt[l.end():r.start()]):continue
     if l.start() and txt[l.start()-1]=='[' or txt[r.end():r.end()+1]==']':continue
     c['main']+=1
     if spell(adjacent):
      c['covered']+=1
      found.append((n,j+1,l[0],r[0]))
      neighbors.update(product(spell(l[0]),spell(r[0])))
  assert missing==(['134r'] if start==127 else []),missing
  tables[start]=dict(sheet_digests=dg,missing=missing,totals=c,aio_at=seen,covered_pairs=found[:5],pair_options=len(neighbors),transfer=lookup(neighbors) if neighbors else 'NO ENTRY')
 return tables
if __name__=='__main__':print(json.dumps(test(),indent=2,sort_keys=True))
