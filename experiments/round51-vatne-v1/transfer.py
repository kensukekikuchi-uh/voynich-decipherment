"""Predeclared conditional p/b predictor; post-lock LL+p.23 and consonant sensitivity."""
from census import *
# p23 forms and LL sounds *may* differ. This envelope is intentionally generous.
modes['roman']={k:sorted(set(LL[k]+[K[k].lower()]))for k in K}
def paths(s,t,mode):
 table=modes[mode];tg=latin(t)if mode=='roman'else target(t,mode)
 @lru_cache(None)
 def dp(i,j):
  if i==len(s):return int(j==len(tg))
  count=0
  for k in atoms(s,i):
   for v in table[k]:
    if tg.startswith(v,j):
     r=dp(i+len(k),j+len(v))
     if r and k in {'p','cph','cth','ckh'}:alive[(i+1,k)].add(v)
     count+=r
  return count
 alive=defaultdict(set)
 count=dp(0,0)
 return {'paths':count,'values':{str(i)+'_'+k:sorted(v)for (i,k),v in sorted(alive.items())}}
def witnesses(s,t):
 predicted=out(greedy(s)); assert predicted is not None and len(predicted)==len(t)
 keys=greedy(s); diff=[]
 i=j=0
 for k in keys:
  for a in K[k]:
   if a!=t[j]:diff.append({'xi':i+1,'key':k,'yi':j+1,'pred':a,'seen':t[j]})
   j+=1
  i+=len(k)
 return diff
def compare(doc):
 pairs=source_44(doc)
 assert digest(''.join(clean(a)+'\t'+clean(b)+'\n'for a,b in pairs))=='e8f62f6359bfe671a7c40e395d609dc67bda819db45cdde8f31e26cf76ae6584'
 X=''.join(code(x)for x,y in pairs);Y=''.join(clean(y)for x,y in pairs)
 report={'eva_chars':len(X),'latin_chars':len(Y),'authorEVAsha':digest(X),'authorLatinsha':digest(Y),'blocks':{},'editions':{}}
 for i,(x,y) in enumerate(pairs):
  s,t=code(x),clean(y)
  report['blocks'][str(i+1)]={'source':len(s),'target':len(t),'mismatch':witnesses(s,t),'literal':fits(s,t),'alternatives':paths(s,t,'roman')}
 for ed in ['print',*edits]:
  if ed=='print':w=X
  else:
   f=graph()[ed][0]['9v']
   w=''.join(form(f[no]).replace('.','').replace(',','') for no in range(1,5))
  assert plain(w)and len(w)==len(X)
  report['editions'][ed]={'xi':[(j+1,c,d)for j,(c,d)in enumerate(zip(X,w))if c!=d],'publishedVsLatin':witnesses(w,Y),'p23':paths(w,Y,'literal'),'roman':paths(w,Y,'roman'),'consonants':paths(w,Y,'sk')}
 return report
def pb(s,t):
 s,t=code(s),latin(t); a=greedy(s);fail='all'
 if not a:return {'flag':'segmentation','source_p':s.count('p')}
 if 'p' not in s:return {'flag':'noP'}
 y=out(a).lower()
 if len(t)!=len(y):return {'flag':'length','source_p':s.count('p')}
 i=j=0; obs=[];m=[]
 for n,k in enumerate(a):
  for r,c in enumerate(K[k].lower()):
   if c!='p':
    if c!=t[j]:m.append((j+1,c,t[j]))
   else:
    kind='cph'if k=='cph'else ('p_ch' if a[n+1:n+2]==('ch',)else 'p_other')
    p='p' if kind=='p_other' else 'b'
    obs.append((kind,t[j],j+1,i+1,tuple(int(g==t[j])for g in ('p',p,'b','b' if p=='p' else 'p'))))
   j+=1
  i+=len(k)
 if m or any(w[1]not in ('p','b')for w in obs):return {'flag':'nonP','source_p':s.count('p'),'differences':m}
 return {'flag':None,'obs':obs}
def rows3342(doc):
 # p units regardless of Latin output. Extract y-aligned pair, excluding explanatory note on p.39.
 ans={}
 for i in range(33,43):
  s=fields(doc[i-1]); groups=sorted({(round(y),x>=390) for x,y,f,w in s if 'Voynich'in f and 'p'in w.lower()})
  for y,right in groups:
   def row(delta,end):return ' '.join(z[3]for z in sorted(s) if delta<=z[1]-y<end and (z[0]>=390)==right and (i!=39 or z[0]<460) and (delta>0 or 'Voynich'in z[2]))
   a,b=row(-1,1),row(10,17)
   if not a:continue
   # Note "p" in the p39 side explanation is not source text.
   ans[f'{i}_{y}']=(a,b)
 return ans
def trials(doc,tables):
 r=rows3342(doc);rows={k:pb(*v)for k,v in r.items()}; assert set(rows)=={'37_388','39_158','40_369','42_101','42_171'}
 # Exactly isolated p.42 cPhol + third- and fourth-row delimiter as cited: no skipping a position.
 a,b=r['42_101'];b=re.split('–',b)[1]
 ax=a.split()[2];assert code(ax)=='cphol'
 sub={'42_101b':pb(ax,b)};assert rows['42_101']['flag']
 held={p:v for p,v in tables.items()if 'folio'in v and p not in (63,65,67,73,75,77,93,95)and not accept(v)[2]}
 plant={f'tab{p}':pb(z['cipher'],z['tr'])for p,z in held.items()if 'p'in z['cipher'].lower()}
 def score(c):
  obs=[r for v in c.values()for r in v.get('obs',[])]
  return {'all_rows':len(c),'eligible_rows':sum(not v['flag']for v in c.values()),'slots':len(obs),'combination':dict(Counter(f'{r[0]}={r[1]}'for r in obs)),'correct4':list(map(sum,zip(*(r[-1] for r in obs))))}
 groups={'proseOrLabels':rows,'heldPlant':plant,'prosePlusOne':{**rows,**sub},'allPrimary':{**rows,**plant},'allSupplement':{**rows,**plant,**sub}}
 return {'rows':rows,'supplement':sub,'plant':plant,'summary':{k:score(v)for k,v in groups.items()}}
def inspect_source(doc,tables):
 book=compare(doc); scores=trials(doc,tables)
 # Combined p.44 sequences for p and cph are publicly known; no English output.
 assert set(book['editions']['RF']['roman']['values']['8_p'])=={'p'}
 save('paragraph.json',book);save('forecast.json',scores)
 print(scores['summary'])
 print([(k,[r[mode]['paths']for mode in ('p23','roman','consonants')])for k,r in book['editions'].items()])
 print('RF Roman',book['editions']['RF']['roman'])
if __name__=='__main__':
 validate();a=fitz.open(pdfpath);inspect_source(a,get_tables(a))
