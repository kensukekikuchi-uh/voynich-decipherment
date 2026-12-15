from external import *
import itertools
def segments(x):
 d=0;parts=[[]];op=cl=0;locations=[]
 for m in re.finditer(r'[()]|[א-ת]+',x):
  item=m[0]
  if item in ('(',')'):
   if item=='(':d+=1
   elif d:d-=1
   else:cl+=1
   if parts[-1]:parts.append([])
  else:
   locations.append((item,d,m.start(),m.end()))
   if not d:parts[-1].append(item)
 return [tuple(p)for p in parts if p],locations,d,cl
def hist():
 rec,spec=corpus();out={};loc={};ops=[]
 for b in books:
  p=med/('han-'+b+'.json')
  if not p.is_file()and b=='Exodus':p=med/'hsearch5.json'
  t=json.loads(p.read_text())['versions'][0]['text']
  for c,chapter in enumerate(t,1):
   for v,verse in enumerate(chapter,1):
    for a,s in enumerate(verse,1):
     if not words(s):continue
     key='%s.%d.%d.%d'%(b,c,v,a)
     x=markup.unescape(re.sub('<[^>]*>','',s));x=''.join(z for z in unicodedata.normalize('NFC',x)if not unicodedata.category(z).startswith('M')).translate(fold)
     spans,idx,op,cl=segments(x);assert rec[key]==tuple(w[0]for w in idx)
     if op+cl:ops.append([key,op,cl])
     for j,z in enumerate(spans):out[key+':'+str(j+1)]=z
     loc[key]=(x,idx)
 return rec,out,loc,ops
def shortpos(d,keys):
 out={}
 for k,n in keys:
  x,idx=d[k]
  for j,w in enumerate(segments(x[:idx[n-1][3]])[0]):out[k+':'+str(j+1)]=w
 return out
def main():
 J=json.loads(Path('historic.json').read_text())
 raw,clean,loc,op=hist()
 ref={k:v for k,v in clean.items()if not k.startswith('Deut')};test={k:v for k,v in clean.items()if k.startswith('Deut')}
 Q={qid(f,v,d):source(f,v,d)for f,v,d in itertools.product('rv',V,('raw','rev'))}
 G={abid(f,v,d,e):absent(f,v,d,e)for f,v,d,e in itertools.product('rv',V,('raw','rev'),editions)}
 bypair=defaultdict(list)
 for n,D in (Q|G).items():
  for r,i,w in windows(D,2):bypair[w].append([n,r,i+1])
 matches=defaultdict(list)
 for k,j,w in windows({k:v for k,v in raw.items()if not k.startswith('Deut')},2):
  if w not in bypair:continue
  text,items=loc[k];p,q=items[j:j+2]
  matches[w].append([k,j+1,p[1],q[1],bool(p[1] and q[1] and not re.search(r'[()]',text[p[3]:q[2]]))])
 r=[]
 for w,v in matches.items():
  m=sum(x[-1]for x in v)
  print(w,len(v),m)
  r.append({'form':w,'printed':any(not n.endswith('-gap')for n,k,i in bypair[w]),'query':bypair[w],'positions':v,'inside':m})
 old=Counter(n for w in matches for n,row,idx in bypair[w]);assert all(old[n]==J['exact'][n]['observed']['2'][0]for n in Q|G)
 it=iter(test.items())
 for f in 'rv':
  samples={};seq=[len(a)for a in Q[qid(f,'R49','raw')].values()]
  Q['same_positive_'+f]=shortpos(loc,list(zip(J['matched_rows'][f],seq)))
  for lens in seq:
   while True:
    key,row=next(it)
    if len(row)>=lens:samples[key]=row[:lens];break
  Q['new_positive_'+f]=samples
 Q['Deuteronomy']=test
 hits=counts(Q|G,ref,False)
 print('positive',[z['observed']['2']for n,z in hits.items()if 'positive'in n], 'unbalanced',len(op))
 save('parentheses.json',{'all_pairs':r,'no_parens':hits,'ref_words':sum(map(len,ref.values())),'ref_units':len(ref),'unbalanced':op,'new_samples':{f:list(Q['new_positive_'+f])for f in 'rv'}})
if __name__=='__main__':main()
