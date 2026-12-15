"""Author chart → readings → closed comparison against the 1552 register. No imputation."""
from fetch import *
import random,itertools,csv,collections,functools
def clean(s):
 s=re.sub(r' v\d+$','',s.lower().strip()).replace('ā','a').replace('â','a').replace(' ','').replace('-','')
 assert re.fullmatch(r'[a-zç]+',s),s
 return s
J=json.loads((D/'chart.json').read_text())
T={k:tuple(clean(t)for t in v)for k,v in J.items()}
assert len(T)==19
unit=re.compile('ckh|cph|cfh|cth|iin|in|ch|sh|.')
def parse(s):return tuple(unit.findall(s))
def outputs(row,m=T):
 if all(k in m for k in row):return sorted({''.join(s)for s in itertools.product(*(m[x]for x in row))})
 return []
def backward(name):
 # Return one input per attainable token length; fixed outputs of the 19 signs only.
 @functools.lru_cache(None)
 def work(rem):
  if not rem:return {0:()}
  out={}
  for s,ss in T.items():
   for v in ss:
    if rem.startswith(v):
     for j,p in work(rem[len(v):]).items():
      out.setdefault(j+1,(s,)+p)
  return out
 return work(name)
def lex():
 def read(n):
  return [v for v in csv.DictReader(get('jt-'+n+'.csv').open())if v['type']=='plant']
 a=read('names');b=read('assets');c=read('verified_synonym_matches')
 A={x['ID']:clean(x['official_name'])for x in a}
 B=collections.defaultdict(set);V=collections.defaultdict(set)
 for x in b:
  assert clean(x['official_name'])==A[x['ID']]
  # Curated: this is the same as the official field, not a fresh reading of a picture.
  assert clean(x['spelling'])==A[x['ID']]
  B[x['ID']].add(int(x['page'][1:4]))
 for x in c:
  assert clean(x['official_name'])==A[x['ID']]
  V[x['ID']].add(clean(x['spelling']))
 both=set(B)&set(V)
 d={'plant_ids':len(A),'names':len(set(A.values())),'asset_records':len(b),'asset_ids':len(B),'body_records':len(c),'body_ids':len(V),
  'both_ids':len(both),'curated_body_against_official':sum(A[i]in V[i]for i in both)}
 return d,A,B,V
def compare(A,B,V):
 r=json.loads((D/'roman.json').read_text());pos=[];M=[]
 canonical=set(A.values())
 for group,j in r.items():
  mat=[];a=[]
  for name in j['names']:
   x=clean(name);ids=[i for i,s in A.items()if x==s];pp=sorted(set().union(*(B.get(i,set())for i in ids)))
   a.append({'rct':name,'same':ids,'gates_assets':pp,'region_correct':any(j['pages'][0]<=p<=j['pages'][1]for p in pp)})
  for alt in r.values():mat.append(sum(any(alt['pages'][0]<=p<=alt['pages'][1]for p in v['gates_assets'])for v in a))
  M.append(mat);pos.append({'group':group,'rows':a})
 assert len(M)==6
 def score(ix):return sum(M[k][j]for k,j in enumerate(ix))
 orig=score(list(range(6)))
 q=collections.Counter(score(p)for p in itertools.permutations(range(6)))
 rr=[z for g in pos for z in g['rows']]
 return {'rct_alignment':pos,'M':M,'n':len(rr),'lexical':sum(bool(z['same'])for z in rr),'region_aligned':orig,
         'region_reassignment':dict(sorted((str(k),v)for k,v in q.items())),'n_atleast':sum(v for k,v in q.items()if k>=orig)}
def trans(ed):
 out={}
 for r in triples.source(ed).read_text('latin1').splitlines():
  m=re.match(r'^<(?P<loc>f[^,]+),.Lf>\s*(.*)',r)
  if m:
   assert m[1]not in out
   out[m[1]]=re.sub(r'<![^>]+>','',m[2]).strip()
 return out
E={k:trans(v)for k,v in [('Z','ZL3b-n.txt'),('I','IT2a-n.txt'),('R','RF1b-e.txt')]}
def printed():
 out=[]
 for no,form,claimed,loc in json.loads((D/'published.json').read_text()):
  g=parse(form);alt=outputs(g);accent=outputs(g,J);z=clean(claimed)
  d={}
  for ed,b in E.items():
   if loc is not None:
    s=b[loc];pp=outputs(parse(s))if re.fullmatch('[a-z]+',s)else[]
    d[ed]={'word':s,'matches_shape':s==form,'matches_output':z in pp,'available':bool(pp),'options':pp}
  out.append({'published_id':no,'form':form,'target':claimed,'missing':sorted(set(g)-T.keys()),'outputs_raw':accent,
  'ok':bool(alt)and z in alt,'raw_ok':claimed in accent,'check_locus':loc,'transcriptions':d})
 return out
def labels():
 for loc,s in E['Z'].items():
  wi=E['I'].get(loc);excl=loc.startswith('f100r.')or loc in ('f88r.25','f99r.46','f102v2.6')
  reason='exposed2013' if excl else 'ambiguous_or_split' if not re.fullmatch('[a-z]+',s)else 'other_IT'if wi!=s else ''
  g=parse(s)if re.fullmatch('[a-z]+',s)else()
  yield {'locus':loc,'ZL':s,'IT':wi,'excluded':reason,'symbols':g,'missing':sorted(set(g)-T.keys()),'decodes':outputs(g)if g else []}
def coverage(A,L):
 rows={};n=collections.Counter()
 for name in sorted(set(A.values())):
  pos=backward(name)
  if not pos:continue
  for k,p in pos.items():
   assert name in outputs(p)
   assert parse(''.join(p))==p
   n[k]+=1
  rows[name]={'ids':sorted(i for i,v in A.items()if v==name),'segments':{str(k):p for k,p in pos.items()}}
 lens={len(z['symbols'])for z in L if z['decodes']}
 return {'name_count':len(rows),'length_compatible_names':sum(any(int(k)in lens for k in d['segments'])for d in rows.values()),
  'symbol_lengths':{str(k):v for k,v in sorted(n.items())},'recovered_synthetic':rows}
def audit(rows,A,B,V):
 base=set(A.values());pic={A[i]for i in B};extend=base|set().union(*V.values())
 zz=[x for x in rows if x['decodes']];cases=[]
 for z in zz:
  names=set(z['decodes'])&extend
  if names:cases.append({'loc':z['locus'],'forms':sorted(names),'unique_before_comparison':len(z['decodes'])==1})
 options={t for z in zz for t in z['decodes']}
 return {'n':len(rows),'full':len(zz),'unique_input':len({r['ZL']for r in zz}),'only_one_option':sum(len(r['decodes'])==1 for r in zz),
 'lengths':dict(sorted((str(k),v)for k,v in collections.Counter(len(z['symbols'])for z in zz).items())),
 'missing_counts':dict(sorted(collections.Counter(k for v in rows for k in v['missing']).items())),
 'option_types':len(options),'contains_official':sorted(options&base),'contains_illustrated':sorted(options&pic),
 'body_or_official':sorted(options&extend),'hits':cases}
def shuffles(rows,lex,n=9999):
 rng=random.Random(141);gg=[v['symbols']for v in rows if v['decodes']]
 bins=collections.defaultdict(list)
 for k,vals in T.items():bins[tuple(sorted(len(t)for t in vals))].append(k)
 def score(A):
  anym=set()
  for seq in gg:
   if A:
    for s in itertools.product(*(A[k]for k in seq)):
     name=''.join(s)
     if name in lex:anym.add(name)
   else:
    w=list(seq);rng.shuffle(w)
    for s in itertools.product(*(T[k]for k in w)):
     name=''.join(s)
     if name in lex:anym.add(name)
  return len(anym)
 true=score(T)
 def perm():
  g={}
  for k in bins.values():
   vals=[T[c]for c in k];rng.shuffle(vals);g.update(dict(zip(k,vals)))
  return g
 def summary(q):
  return {'hist':{str(k):v for k,v in sorted(q.items())},'atleast':sum(v for k,v in q.items()if k>=true)}
 return {'n':n,'true':true,'types':[list(x)for x in bins.values()],
         'position':summary(collections.Counter(score(None)for i in range(n))),
         'chart':summary(collections.Counter(score(perm())for i in range(n)))}
def main():
 freeze();stats,A,B,V=lex();rc=compare(A,B,V);P=printed()
 assert 'maguoey'in outputs(parse('chofary'))
 assert outputs(parse('soity'))==[]
 assert 'acatl'in outputs(parse('elt')) and 'acatl'not in outputs(parse('tle'))
 assert parse('ckhshiinchcthincph')==('ckh','sh','iin','ch','cth','in','cph')
 assert len(B)==160 and len(A)==224
 R=list(labels());L=[q for q in R if not q['excluded']]
 zl=[q for q in R if q['excluded']in ('','other_IT')]
 ap={z['check_locus']for z in P}
 cohorts={'agreed':L,'zl':zl,'f89': [q for q in L if q['locus'].startswith('f89')],
  'no_published_locations':[q for q in L if q['locus']not in ap],
  'f89_without_disclosed_figures':[q for q in L if q['locus'].startswith('f89v')]}
 obs={'exclusions':dict(collections.Counter(q['excluded']for q in R)),'cohorts':{k:audit(rows,A,B,V)for k,rows in cohorts.items()}}
 po=coverage(A,L)
 print('Data',stats,flush=True);print('Calibrator',[(k,rc[k])for k in ('n','lexical','region_aligned','n_atleast')],flush=True)
 print('Published',[(z['published_id'],z['ok'],z['raw_ok'])for z in P],flush=True)
 print('Dictionary',po['name_count'],po['length_compatible_names'],list(po['recovered_synthetic'])[:5],flush=True)
 print('Native',obs['exclusions'],obs['cohorts']['agreed'],flush=True)
 obs['controls']=shuffles(L,set(A.values()))
 assert obs['controls']['true']==len(obs['cohorts']['agreed']['contains_official'])
 print('controls',obs['controls'])
 save({'source_stats':stats,'roman':rc,'native':obs,'capacity':po},'results.json')
 save(P,'checks.json');save(R,'labels.json')
if __name__=='__main__':main()
