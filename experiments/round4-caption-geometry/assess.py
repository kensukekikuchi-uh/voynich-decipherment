"""Compare an independently catalogued title's location to three geometry-only assignments."""
from acquire import cache,plates,roman
import pathlib,json,math,statistics,re,html,hashlib
from collections import Counter
root=pathlib.Path('.')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def shape(s):
 # Consistent transcription changes only; never restore a missing word.
 s=re.sub('[^a-z]','',html.unescape(s.lower()))
 return s.replace('ph','f').replace('y','u').replace('c','k').lstrip('h')
def key(read,entries,normalize=False):
 if '.' in read or '?' in read:return None
 if normalize:
  # Optional gloss variants explicitly recorded in the official index.
  candidates=[]
  for p,quoted in entries:
   norm=shape(re.sub(r'\([^)]*\)','',quoted))
   if norm==shape(read) or shape(read) in [shape(s) for s in re.findall(r'\(([^)]*)\)',quoted)]:candidates.append(p)
 else:
  candidates=[p for p,quoted in entries if read==quoted]
 if len(set(candidates))==1:return candidates[0]
 return None
def rank(p,marks,nms):
 d,i=sorted((math.dist(p,v),nm) for v,nm in zip(marks,nms))[0]
 s=sorted(math.dist(p,v) for v in marks)
 return i,round(s[1]-s[0],2)
def geometry(table,index,offset=0):
 nms='LR' if len(table)==2 else 'LCR'
 height=statistics.median(bb[3]-bb[1] for bb in table)
 a,b,c,d,*_=table[index]
 x,y=(a+c)/2+offset*height,(b+d)/2
 g1=rank([x],[[(col[4]+col[5])/2] for col in table],nms)
 g2=rank([x,y],[(col[6],col[7]) for col in table],nms)
 return dict(ordinal=nms[index],x=g1[0],join=g2[0],x_margin=g1[1],join_margin=g2[1],height=height,ambiguous=min(g1[1],g2[1])<height,agree=nms[index]==g1[0]==g2[0])
def sanity():
 # Two known marker locations, same physical order but *reversed* verbal referents.
 a=[[80,150,120,170,1,200,100,100],[280,150,320,170,200,400,300,100]]
 b=[('R','alpha'),('L','beta')]
 assert key('alpha',b)=='R'!=geometry(a,0)['ordinal'] and key('beta',b)=='L'!=geometry(a,1)['x']
 # Reassign junction location in geometry: catches a discrepancy between proximity and x order.
 a[0][-2]=270;a[1][-2]=125
 assert geometry(a,0)['join']=='R' and geometry(a,0)['x']=='L' and not geometry(a,0)['agree']
 a[0][0:3:2]=[180,220]
 assert geometry(a,0)['ambiguous']
def main():
 sanity()
 for name,secret in [('PLAN.md','6159c50ce811c2eeb68d8bd611f05486d622f0535edc5486e342ec4d48451a75'),('map.json','e8b26e3c82d4290e29dbc025335a349d27db3b8ab581ad22cd19dd0681712dbb'),('readings.json','7f1b1243f9834b8f4a02714b0d71f17f07553214dca17a19bc355b06d46e3005')]: assert sha(root/name)==secret
 q=json.loads((root/'map.json').read_text())
 reads=json.loads((root/'readings.json').read_text())
 assert set(map(int,q))==set(plates)-{25,26}
 ref=json.loads((root/'sources.json').read_text())
 for k,it in ref.items():
  assert sha(cache/k)==it['sha256']
 s=(cache/'napdb.html').read_text()
 raw=[re.findall('<dd class="col-7">(.*?)</dd>',r) for r in s.split('</article>') if re.search('data/images/',r)]
 results=[]
 excluded={}
 for plate,table in q.items():
  if not isinstance(table,list):
   excluded[plate]=table;continue
  seq=[(row[6],row[4]) for row in raw if row[5]==plate]
  assert len(reads[plate])==len(table)==len(seq)
  assert sorted(k for k,r in seq)==sorted('LR' if len(table)==2 else 'LCR')
  assert all(a[0]+a[2]<b[0]+b[2] and a[4]+a[5]<b[4]+b[5] for a,b in zip(table,table[1:]))
  for i,reading in enumerate(reads[plate]):
   results.append(dict(plate=plate,title_pos=i+1,key_exact=key(reading,seq),key_normalized=key(reading,seq,True),**geometry(table,i),minus=geometry(table,i,-1),plus=geometry(table,i,1)))
 def count(kind=None,shift=None):
  v=[r for r in results if not kind or r[kind]]
  figures=[r if shift is None else r[shift] for r in v]
  out=dict(row_count=len({r['plate'] for r in v}),title_count=len(v),all_three_agree=sum(r['agree'] for r in figures),geometric_tie_or_small_gap=sum(r['ambiguous'] for r in figures),discriminating_count=sum((not r['agree']) and (not r['ambiguous']) for r in figures))
  if kind:
   for feat in ('ordinal','x','join'):out[feat+'_index_agreement']=sum(r[feat]==t[kind] for r,t in zip(figures,v))
  return out
 obj=dict(mask_only=count(),strict=count('key_exact'),normalized=count('key_normalized'),moved_left=count('key_normalized','minus'),moved_right=count('key_normalized','plus'),excluded=excluded,records=results)
 print({k:v for k,v in obj.items() if k!='records'})
 for r in results:
  if not r['agree'] or r['ambiguous'] or r['key_normalized'] not in [None,r['ordinal']]:print(r)
 p=root/'scores.json'
 text=json.dumps(obj,ensure_ascii=False,indent=1)+'\n'
 if p.exists():assert text==p.read_text()
 else:p.write_text(text)
if __name__=='__main__':main()
