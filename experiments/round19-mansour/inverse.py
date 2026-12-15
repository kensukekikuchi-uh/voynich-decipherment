"""Formal inverse-support bound, constructive witnesses, manuscript activation and adjacency sensitivity."""
import string,re,collections,itertools,json
import engine as E
import attest as T
from functools import lru_cache

ZOD='aries taurus gemini cancer leo virgo libra scorpio sagittarius capricorn aquarius pisces'.split()
zrows={j:u for u in ZOD for j,(_,_,g)in E.rows.items()if u in re.findall('[a-z]+',g.split('(')[0].lower())}
assert set(zrows)==set(range(230,242))|{310}|set(range(524,536))|set(range(861,873))
stations=set(range(881,904))
allrows=set(zrows)|stations|{540}
sets={'all_sign_roots':set(zrows),'ara_sign_roots':set(range(861,873)),
      'ara_station_entries':stations, 'turkish_pleiades':{540}}
def aggregate(seen):
 return {k:len(S&set(seen))for k,S in sets.items()}|{'signs':[u for u in ZOD if any(zrows.get(j)==u for j in seen)]}

def visibility(j,mode,A):
 L,w,g=E.rows[j]
 assert E.entries[L][w]==j
 V=[k for k,v in E.normdict()[L].items()if v==j]
 out={}
 for k in V:
  bad=set(k)-set(A)-{'a','i'}
  earlier=E.firstkey(k,mode)
  out[k]=dict(unsupported=''.join(sorted(bad)),selected=earlier)
 return out
def possible(vis,j):
 return [k for k,d in vis.items()if not d['unsupported']and d['selected']==j]
@lru_cache(None)
def check_word(w,mode):
 # Actual public dialect rule; no artificially forced dialect for positive certificates.
 phrase=[w]+(['or']*4 if mode=='A'else['qo'])
 m=E.scan(phrase)
 assert m['mode']==mode and m['events'][0]['shift']==E.clean(w)[0]
 return m['events'][0]
def generate(keys,A):
 assert set('qorai')<=set(A)
 # Upper visibility is NOT sufficient. Try raw and alias, and tiny individually
 # verified preimages. Failure to find one is not itself a proof.
 for k in sorted(keys,key=lambda x:(len(x),x)):
  if set(k)<=set(A):yield k
 for k in sorted(keys,key=lambda x:(len(x),x)):
  if not set(k)<=set(A):continue
  for p in ['']+list(E.PFX):
   for s in ['','y','s','al','or','edy','aiin','air']:
    w=p+k+s
    if set(w)<=set(A):yield w
def bound(A):
 out={};found=set();possible_rows=set()
 for j in sorted(allrows):
  L,w,g=E.rows[j]
  d={'language':L,'key':w,'sign':zrows.get(j)}
  for m in 'AB':
   checks=visibility(j,m,A)
   keys=possible(checks,j)
   witness=None
   if keys:
    possible_rows.add(j)
    for t in generate(keys,A):
     e=check_word(t,m)
     if e['line']==j:
      witness=e;found.add(j);break
   d[m]={'visibility':checks,'allowed_by_upper':bool(keys),'witness':witness}
  out[j]=d
 return dict(A=A,lower=aggregate(found),upper=aggregate(possible_rows),gap=sorted(possible_rows-found),
    impossible=sorted(allrows-possible_rows),entries=out)
def zodiacface(f):
 m=re.match(r'f(\d+)',f)
 return bool(m and 67<=int(m[1])<=73)
@lru_cache(None)
def anytime(w):
 # Upper envelope over all possible neighbors on each side of a real word.
 c=E.clean(w)[0]
 P=['']
 if E.swap('ar',c):P+=list('ktpfrlh')
 N=['']
 if E.swap(c,'aaa'):N+=list('aoeyi')
 out=[]
 for m,h,v in itertools.product('AB',P,N):
  # All simple letters unchanged except first and/or last by shift.
  x=h+c[1:]if h else c
  if v:x=x[:-1]+v
  j,_,_,_=E.match(w,x,m)
  if j in allrows:out.append((j,m,h,v,x))
 return tuple(out)
def corpus(edition,join):
 pages=T.sample(edition)
 allset=set();chartset=set();allhit=collections.Counter();zodhit=collections.Counter()
 seen=collections.Counter();first={};elig={};everywhere={};opaque=0;zod_tokens=0;scanned=0
 for p,d in pages.items():
  z=zodiacface(p)
  words=T.words(d,join)
  valid=[x for x in words if T.clear(x[2])]
  allset.update(''.join(w for _,_,w in valid))
  if z:
   chartset.update(''.join(w for _,_,w in valid))
   zod_tokens+=len(valid);opaque+=len(words)-len(valid)
  if not valid:continue
  dialect=E.mode([w for _,_,w in valid])
  scanned+=len(valid)
  # Cleaning is applied to clear words only. An opaque token is a hard reset;
  # its unknown neighbors are conservatively handled by anytime().
  cleans=[E.clean(w)[0]if T.clear(w)else '' for _,_,w in words]
  processed=E.shifted(cleans)
  for x,(k,i,w)in zip(processed,words,strict=True):
   if not T.clear(w):continue
   loc=(k,i,w);choices=anytime(w)
   for j,m,h,v,xx in choices:
    everywhere.setdefault(j,loc)
    if z:elig.setdefault(j,(loc,m,h,v,xx))
   j,u,t,r=E.match(w,x,dialect)
   if j not in allrows:continue
   assert (j,dialect,x)in [(a,b,y)for a,b,c,d1,y in choices]
   allhit[j]+=1
   if not z:continue
   first.setdefault(j,loc)
   zodhit[j]+=1
 return dict(all_alphabet=''.join(sorted(allset)),chart_alphabet=''.join(sorted(chartset)),all_clear=scanned,
    n=zod_tokens,n_excluded=opaque,counts=zodhit,first=first,signs_and_mansions=aggregate(zodhit),
    chart_allow_all_neighbors=elig,chart_any=aggregate(elig),entire_allow_all_neighbors=everywhere,
    entire_any=aggregate(everywhere),all_fixed_counts=allhit)

def main():
 scans={v+'_'+mode:corpus(v,mode=='join')for v in T.files for mode in ['split','join']}
 A=scans['IT_split']['all_alphabet']
 B=''.join(sorted(set(''.join(r['all_alphabet'] for r in scans.values()))))
 C=scans['IT_split']['chart_alphabet']
 bounds={k:bound(a)for k,a in [('IT_full',A),('union_full',B),('IT_astro',C),('ascii',string.ascii_lowercase)]}
 for r in scans.values():
  assert not set(bounds['union_full']['impossible']).intersection(r['entire_allow_all_neighbors'])
 assert not set(bounds['IT_full']['impossible']).intersection(scans['IT_split']['entire_allow_all_neighbors'])
 print(json.dumps(dict(scans=scans,bounds=bounds),indent=2,sort_keys=True))
if __name__=='__main__':main()

