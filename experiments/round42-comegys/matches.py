from audit import *
def evawords(s,extra):
 if all(c in key for c in s):yield s
 elif extra and ',' in s and all(c in key or c==',' for c in s):
  xs=s.split(',')
  for i in range(len(xs)):
   for j in range(i+1,len(xs)+1):
    q=''.join(xs[i:j])
    if q:yield q
def indexes(extra):
 rows={}
 for vers in ('ZL3b-n.txt','IT2a-n.txt'):
  refs=defaultdict(set)
  for grps,f,loc,s in source(vers):
   for w in evawords(s,extra):
    for g in grps:
     refs[g].add((w,loc.rsplit('.',1)[0]))
  rows[vers]=refs
 rows['both']={g:rows['ZL3b-n.txt'][g]&rows['IT2a-n.txt'][g] for g in rows['ZL3b-n.txt']}
 return rows
def matches():
 ws=Counter();seq=defaultdict(list)
 for p in sorted(root.glob('m42get*.html')):
  s=dict(read_sheet(p))['nahuatl']
  for w in words(s,False):
   ws[w]+=1;seq[w].append(p.stem[6:])
 result={}
 for h in (False,True):
  ix=defaultdict(set)
  for w in ws:
   for e in spell(w,h):
    ix[e].add(w)
  for extra in (False,True):
   vs=indexes(extra)
   for cat,filt in [('all',lambda z:True),('3plus',lambda z:len(z)>=3),('tl',lambda z:z.endswith('tl'))]:
    pool={w for w in ws if filt(w) and spell(w,h)}
    ans={'possible_types':len(pool),'possible_tokens':sum(ws[w] for w in pool),'possible_encodings':sum(len(spell(w,h)) for w in pool)}
    for name,ref in vs.items():
     res={}
     for g in ('ALL','H.P0','P.Lf'):
      hits=sorted((w,e,loc) for e,loc in ref[g] if e in ix for w in ix[e] if w in pool)
      gg={'distinct_spellings':len({w for w,e,loc in hits}),'ms_places':len({(e,loc) for w,e,loc in hits})}
      if cat=='tl' or name=='both' and cat=='3plus':gg['first']=[(w,e,loc,seq[w][0]) for w,e,loc in hits[:4]]
      res[g]=gg
     ans[name]=res
    result[f'{cat}.h{int(h)}.comma{int(extra)}']=ans
 return result
if __name__=='__main__':print(json.dumps(matches(),sort_keys=True,ensure_ascii=False,indent=2))
