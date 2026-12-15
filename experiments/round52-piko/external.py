from common import *
import html as markup
import sys
books=['Genesis','Exodus','Leviticus','Numbers','Deuteronomy']
short=dict.fromkeys('ךםןףץ')
fold=str.maketrans('ךםןףץ','כמנפצ')
def words(v):
 s=markup.unescape(re.sub('<[^>]*>','',v));s=''.join(c for c in unicodedata.normalize('NFC',s) if not unicodedata.category(c).startswith('M'))
 return tuple(he(s.translate(fold)))
def corpus():
 spec=json.loads((R/'round12-hannig-terms'/'historic.json').read_text())['anchors']
 series={}
 for b in books:
  p=med/('han-'+b+'.json')
  if not p.is_file()and b=='Exodus':p=med/'hsearch5.json'
  s=json.loads(p.read_text());v=s['versions'][0]
  assert s['ref']=='Ramban on '+b and v['language']=='he'
  assert v['versionTitle']==spec[b]['edition'] and v['license']==spec[b]['license']=='CC0'
  t=v['text'];assert sha(json.dumps(t,ensure_ascii=False,separators=(',',':')).encode())==spec[b]['hash_hebrew_json']
  assert len(t)==spec[b]['chapters']
  for c,chap in enumerate(t,1):
   for v,verse in enumerate(chap,1):
    for j,stripped in enumerate(verse,1):
     a=words(stripped)
     if a:series['%s.%d.%d.%d'%(b,c,v,j)]=a
 return series,spec
def sig(a):
 k={};z=bytearray()
 for w in a:
  for c in w:z.append(k.setdefault(c,len(k)+1))
  z.append(0)
 return bytes(z)
def windows(d,lenw):
 for r,row in d.items():
  for i in range(len(row)+1-lenw):
   yield r,i,row[i:i+lenw]
def counts(queries,ref,pattern=False):
 # Preserve location and exact multiplicity per query; store only one location per result.
 # Construct reference dictionary only for keys still present in at least one query.
 out={n:{'units':len(s),'words':sum(map(len,s.values())),'max_run':0,'observed':{},'first':{}}for n,s in queries.items()}
 cur={n:{(l,i) for l,i,_ in windows(t,1)}for n,t in queries.items()}
 k=1
 while any(cur.values()) or k<=3:
  work=defaultdict(list)
  for n,t in queries.items():
   if not cur[n]:continue
   for r,i in sorted(cur[n]):
    if len(t[r])<i+k:continue
    chunk=t[r][i:i+k]
    work[sig(chunk)if pattern else chunk].append((n,r,i))
  good={n:set()for n in queries};fst={};den={}
  if work:
   for r,i,w in windows(ref,k):
    code=sig(w)if pattern else w
    locations=work.pop(code,())
    for n,row,idx in locations:
     good[n].add((row,idx))
     fst.setdefault(n,[row,idx+1,r,i+1])
    if not work:break
  for n,locs in good.items():
   z=out[n]
   if locs:
    z['max_run']=k
    if k<=3:z['first'][str(k)]=fst[n]
    z['longest_loc']=fst[n]
   if k<=3 or locs:z['observed'][str(k)]=[len(locs),sum(max(0,len(t)+1-k)for t in queries[n].values())]
  cur=good;k+=1
 return out
def source(f,v,d,j=0):
 n=side[f][V.index(v)]
 return {'%d.%02d'%(n,h):words(x[::-1] if d=='rev'else x)for h,x in enumerate(shift(field(n),j,v),1)}
def absent(f,v,d,ed):
 from alignment_input import native_groups
 a={}
 z=json.loads(Path('locations.json').read_text())[f][ed+'split']['reverse']['ranked'][0]
 for i,k,s in page('f58'+f,ed):
  if i not in z['exemplar_omitted']:continue
  runs=[[]]
  for w in native_groups(s):
   q=scan(w,K['EVA'])
   if not q:
    if runs[-1]:runs.append([])
   else:runs[-1].append(render(q,v))
  for j,run in enumerate(runs):
   if run:a['f58%s.%02d.%d'%(f,i,j+1)]=tuple(run)if d=='rev'else tuple(w[::-1]for w in run[::-1])
 return a
def qid(f,v,d):return f+'-'+v+'-'+d
def abid(f,v,d,ed):return f+'-'+v+'-'+d+'-'+ed+'-gap'
def main():
 import itertools
 records,spec=corpus();ref={r:a for r,a in records.items()if not r.startswith('Deut')}; pos={r:a for r,a in records.items()if r.startswith('Deut')}
 assert sum(map(len,records.values()))==374612
 cases=list(itertools.product('rv',V,('raw','rev')))
 Q={qid(f,v,d):source(f,v,d)for f,v,d in cases}
 alt={qid(f,v,d)+'.%02d'%k:source(f,v,d,k)for f,v,d in cases for k in range(1,22)}
 G={abid(f,v,d,ed):absent(f,v,d,ed)for f,v,d in cases for ed in editions}
 q=iter(pos.items())
 for f in 'rv':
  sample={}
  for a in Q[qid(f,'R49','raw')].values():
   while True:
    rr,t=next(q)
    if len(t)>=len(a):sample[rr]=t[:len(a)];break
  Q['positive-'+f]=sample
 assert all(len(set(''.join(a)))<=22 for a in records.values())
 for s in list(Q.values())+list(G.values()):
  assert all(''not in a for a in s.values())
 p=counts(Q|alt|G|{'Deuteronomy':pos},ref,False)
 bnd=counts(Q|{abid(f,'R49',d,e):G[abid(f,'R49',d,e)] for f,d,e in itertools.product('rv',('raw','rev'),editions)},ref,True)
 assert all(bnd[qid(f,'R49',d)]['observed']==bnd[qid(f,'R50',d)]['observed'] for f,d in itertools.product('rv',('raw','rev')))
 for n in list(Q)+['Deuteronomy']:
  print(n,list(p[n]['observed'].values())[:3],p[n]['max_run'],bnd[n]['max_run'] if n in bnd else 'na',flush=True)
 controls={}
 for n in Q:
  if n.startswith('positive-'):continue
  controls[n]={}
  for key in ['1','2','3']:
   fields=[p[n+'.%02d'%k]['observed'][key][0]for k in range(1,22)]
   controls[n][key]=[p[n]['observed'][key][0],sum(k>=p[n]['observed'][key][0] for k in fields),min(fields),max(fields)]
   assert max(fields+[p[n]['observed'][key][0]])<=bnd[n]['observed'][key][0]
 save('historic.json',{'sources':spec,'training_words':sum(map(len,ref.values())),'training_units':len(ref),'matched_rows':{f:list(Q['positive-'+f])for f in 'rv'},'exact':p,'arbitrary_local_bijection':bnd,'main_controls':controls})
if __name__=='__main__':main()
