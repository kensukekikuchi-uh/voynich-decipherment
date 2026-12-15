"""Do not infer prescriptions. Test literal marker predictions at specified physical/editorial positions."""
from packet import *
from itertools import product
from fractions import Fraction
from statistics import median
from math import comb
from functools import lru_cache
G=R/'round3-star-geometry'
marks=json.loads(checked(G/'margins.json','7f6ab29bcdd758aedaec4e45cc9e356b6e1253ae1a39decc3467662874c4f3f6'))
lines=json.loads(checked(G/'lines.json','9494babd0998c404ee29e285b2e7f9cfeb67ccec5fedf4fba5c0010f9b068c1b'))['lines']
uncertain=json.loads(checked(G/'completeness.json','f1be75eaa4a31b70e33e20726a6f4a2059733052656dd70307b2e5cf65c245fc'))['uncertain']
original=json.loads(checked(G/'star_plates.json','812cae0a790d56ef03d0575b28d6e7dd1312949222b83c6c39d34d7db27bf733'))
def assign(p):
 ys=[q[1]for q in lines[p]];scale=median(b-a for a,b in zip(ys,ys[1:])if a and b and b>a)
 winners={}
 for m,sy in enumerate(marks[p],1):
  distance,j=min((abs(y-sy),j)for j,y in enumerate(ys)if y)
  n=lines[p][j][0]
  if distance<=.60*scale:winners[n]=min(winners.get(n,(1e8,m)),(distance,m))
 return {k:dict(star=i,distance=round(x,3),pitch=round(scale,3)) for k,(x,i)in winners.items()}
def read(e):
 rel,h=iv.files[e];v=defaultdict(dict)
 for s in checked(R/rel,h).decode('latin1').splitlines():
  m=re.fullmatch(r'<(f[^.>]+)\.(\d+),.P0>\s*(.*)',s)
  if not m or m[1]not in lines:continue
  p,n,body=m.groups();v[p][int(n)]=(('<%>' in body),('<$>' in body),re.sub('<[^>]*>','',body.lower().replace('<->','.').replace('<~>','.')))
 return v

def clean(s):return s.replace('.','').replace(',','')
def suffix(s):
 if len(s)<len(tag):return False
 return all(x==y or x=='?'for x,y in zip(s[-len(tag):],tag))
def end_soft(v):return any(suffix(clean(r))for r in iv.variants(v))

def capacity(seq):
 # KMP specialized to target daiin. d is present only as initial, and no proper border.
 # Keep max number of completed nonoverlapping markers per matched-prefix size.
 live={0:0}
 for raw in seq:
  joined={}
  for s in iv.variants(raw):
   current=live
   for c in clean(s):
    dest={}
    for n,m in current.items():
     for g in ('dainx'if c=='?'else c):
      l=(n+1 if g==tag[n]else int(g=='d'))
      t=m+int(l==len(tag));l=l%len(tag)
      dest[l]=max(t,dest.get(l,-1))
    current=dest
   for n,m in current.items():joined[n]=max(m,joined.get(n,-1))
  live=joined
 return max(live.values())
def toy():
 total=0
 for a,b in product(['','da','?[a:x]i','daiin?','da?i[n:d]','?','daii.n.d'],['[i:ii]n','??in','?aiin','[daiin:d]','aiin','daiin.daiin','i[i:a]n,?']):
  best=0
  for aa,bb in product(iv.variants(a),iv.variants(b)):
   s=clean(aa+bb)
   for fill in product('dainx',repeat=s.count('?')):
    z=iter(fill);x=''.join(next(z)if c=='?' else c for c in s)
    best=max(best,x.count(tag))
  assert capacity([a,b])==best;total+=1
 return total
@lru_cache(None)
def info(raw):
 words=[s for s in raw.split('.')if s];cs=iv.terms(raw,False);cj=iv.terms(raw,True)
 end=words[-1]if words else '?'
 t=0
 for x in reversed(words):
  if x==tag:t+=1
  else:break
 return dict(n_words=len(words),last=end,clear=iv.clear(end),hard_end=int(end==tag),soft_end=int(end_soft(raw)),n_hard=words.count(tag),split_end=int(bool(cs) and cs[-1]==tag),join_end=int(bool(cj)and cj[-1]==tag),n_split=cs.count(tag),n_join=cj.count(tag),anywhere=capacity([raw]),terminal_run=t)
def hyper(n,k,m):
 # n candidate positions, k marker-bearing, m independently tagged positions
 return {i:Fraction(comb(k,i)*comb(n-k,m-i),comb(n,m)) for i in range(max(0,m+k-n),min(k,m)+1)}
def pval(tabs):
 ans={0:Fraction(1)};obs=0;expected=Fraction(0)
 for yes,no,hit,off in tabs:
  if yes+no==0:continue
  b=hyper(yes+no,hit+off,yes);obs+=hit;expected+=Fraction(yes*(hit+off),yes+no)
  d=defaultdict(Fraction)
  for k,x in ans.items():
   for j,y in b.items():d[k+j]+=x*y
  ans=d
 assert sum(ans.values())==1
 return dict(expected=float(expected),observed=obs,p_upper=float(sum(y for k,y in ans.items()if k>=obs)),p_lower=float(sum(y for k,y in ans.items()if k<=obs)))

def one(p,e,raw,zl,it):
 rows=raw[p];stars=assign(p);out=[];matched=list(rows)==list(zl[p])==list(it[p])==[q[0]for q in lines[p]]
 assert e!='ZL' or [q[4]for q in lines[p]]==[int(x[0])for x in rows.values()]
 med=median(x[3]for x in lines[p]if x[3]!=None);xend={l[0]:l[3]for l in lines[p]}
 counts=Counter();rows_by_label=defaultdict(list)
 for n,(start,end,w)in rows.items():
  site=None
  if matched and n+1 in rows:
   criteria=[n+1 in stars,zl[p][n+1][0],it[p][n+1][0],zl[p][n][1],it[p][n][1]]
   if all(criteria):site='high'
   if not any(criteria):site='none'
  t=info(w)
  counts['n_lines']+=1;counts['clear_ends']+=t['clear'];counts['edited_ends']+=end
  for k in ('n_hard','n_split','n_join','split_end','join_end','hard_end','soft_end','terminal_run','anywhere'):
   counts[k]+=t[k];counts['edited_'+k]+=t[k]*end
  counts['n_interior_hard']+=t['n_hard']-t['terminal_run']
  counts['terminal_run_gt2']+=int(t['terminal_run']>2)
  if site is not None:
   rows_by_label[site].append((n,t))
   if site=='high':
    # One positive control: supply terminal tokens at actual sites; adversarial move to first.
    before=info(tag+'.'+w);after=info(w+'.'+tag);assert after['hard_end'] and after['soft_end']
    assert before['hard_end']==t['hard_end']
    sh=xend[n]is not None and n not in uncertain[p]and med-xend[n]>=100
    out.append(dict(n=n,next_star=stars[n+1]['star'],clear_short=sh,last=t['last'],soft=t['soft_end'],marker_somewhere=t['anywhere'],hard=t['hard_end']))
 def totals(site):
  a=[t for n,t in rows_by_label[site]]
  return {k:sum(t[k]for t in a)for k in ('clear','hard_end','split_end','join_end','soft_end','terminal_run','n_hard')}|dict(n=len(a),any_in_line=sum(t['anywhere']>0 for t in a))
 D=[v[2]for v in rows.values()];c=capacity(D);ns=len(marks[p])
 assert capacity([s+'.'+tag if i<ns-1 else s for i,s in enumerate(D)])>=ns-1
 # An auxiliary relaxation counts ALL loci (including marginalia) on this side, in file order.
 allc=capacity(list(complete[e][p].values()))
 return dict(p=p,aligned=matched,starts=len(stars),n_stars=ns,needed=ns-1,capacity=c,capacity_all_loci=allc,min_missing=max(0,ns-1-c),min_missing_all_loci=max(0,ns-1-allc),all_counts=dict(counts),high=totals('high'),neg=totals('none'),high_loci=out)
def total(rows,fields=None):
 if not rows:return {}
 if fields is None:fields=rows[0].keys()
 return {k:sum(v[k]for v in rows)for k in fields}
def summarize(pages):
 groups={x:total([p[x]for p in pages])for x in ['all_counts','high','neg']}
 groups.update(total(pages,['n_stars','needed','capacity','capacity_all_loci','min_missing','min_missing_all_loci','starts']))
 groups['pages']=len(pages);groups['aligned']=sum(p['aligned']for p in pages)
 groups['first_clear_short_miss']=next(([p['p'],y]for p in pages for y in p['high_loci']if y['clear_short'] and iv.clear(y['last'])and not y['soft']),None)
 groups['n_pages_with_shortfall']=sum(p['min_missing']>0 for p in pages)
 groups['line_end_p']=pval([(p['high']['clear'],p['neg']['clear'],p['high']['hard_end'],p['neg']['hard_end'])for p in pages])
 groups['insert_positive']=groups['high']['n'];groups['move_to_start_retained_hard']=groups['high']['hard_end']
 return groups
def run():
 global complete
 cases=toy();q,exclude=material();orig={e:read(e)for e in iv.files}
 complete={e:iv.sample(e)for e in iv.files}
 held=[p for p in lines if p[1:-1]not in exclude]
 assert len(held)==20
 out={}
 for e,d in orig.items():
  pages=[one(p,e,d,orig['ZL'],orig['IT'])for p in held+['f107r']]
  out[e]=dict(held=summarize(pages[:-1]),f107r=summarize(pages[-1:]),tables=pages)
 return dict(held=held,exact_toys=cases,editions=out)
if __name__=='__main__':print(json.dumps(run(),indent=2))
