"""Content/order and provenance checks. Does not reconstruct unpublished training, tagging or v101."""
import math,itertools
from collections import defaultdict,Counter
from data import *
from scipy.sparse import csr_matrix
from transfer import groups

def gaps():
 out={}
 for assignee,ht in [('parallel',mapped),('ivtff',sections)]:
  for mode in ['running','all']:
   c=Counter(t for r in records if ht[r[1]] in 'BS' and (mode=='all' or r[-1])for t in r[6])
   X=core-c.keys()
   visible=Counter(t for r in records if ht[r[1]] in 'HP'and r[-1]for t in r[6])
   whole=Counter(t for r in records for t in r[6])
   out[assignee+'_'+mode]=dict(types=len(X),dual_absent=len(X&dual),target_tokens=sum(visible[x] for x in X),target_types=sum(visible[x]>0 for x in X),anywhere_tokens=sum(whole[x]for x in X),min_zl=min(supports(x)[0] for x in X),max_zl=max(supports(x)[0]for x in X),tier=Counter(allkey[x]['Tier'].split('-')[2] for x in X),values={x:{'Tier':allkey[x]['Tier'],'support':supports(x),'where':[(r[0],i+1,r[5][i],r[2]) for r in records for i,v in enumerate(r[6])if v==x]} for x in sorted(X)})
 return out
def coef(rows,keys,perm=1000):
 # Independently compute same Pearson metric on the printed headers and on IVTFF panels.
 # sorted vocabulary; unlike the archived unsorted set, deterministic across hash seeds.
 labs=sorted({k for _,row in rows for k,v in row})
 idx={k:i for i,k in enumerate(labs)}
 a=[i for i,(label,row) in enumerate(rows)for k,v in row]
 b=[idx[k]for label,row in rows for k,v in row]
 C=csr_matrix((np.ones(len(a)),(a,b)),shape=(len(rows),len(labs)))
 L=np.array([len(row)for label,row in rows],dtype=float)
 def calc(v):
  y=(C@v)/L
  return float(np.corrcoef(y,L)[0,1])
 obs=calc(np.asarray([k in keys for k in labs],dtype=float))
 w=np.asarray([sum(k in keys for k,t in row)/len(row) for label,row in rows])
 assert abs(np.corrcoef(w,L)[0,1]-obs)<1e-12
 rng=np.random.default_rng(999)
 n=np.empty(perm)
 for i in range(perm):
  mask=np.zeros(len(labs));mask[rng.choice(len(labs),len(keys),replace=False)]=1
  n[i]=calc(mask)
 return dict(rho=obs,nrows=len(rows),types=len(labs),ntokens=int(C.sum()),keys_present=len(set(labs)&keys),ndraw=len(keys),mean=float(n.mean()),sd=float(n.std()),z=float((obs-n.mean())/(n.std()+1e-9)),plus_one_p=(1+int((n>=obs).sum()))/(len(n)+1))
def covers():
 z=Counter(t for r in records for t in r[6]);qq=Counter(t for r in records if r[-1] for t in r[6])
 return {'overall':cov(records),'paragraphs':cov([r for r in records if r[-1]]),'other':cov([r for r in records if not r[-1]]),'support_quadrants':Counter(str((a>=.12,b>=.12))for a,b in map(supports,core)),
 'tier_named':Counter(allkey[w]['Tier'].split('-')[2] if '-' in allkey[w]['Tier'][6:] else 'other' for w in core),
 'below':{w:{'frequency':z[w],'in_run':qq[w],'support':supports(w)}for w in sorted(core-dual)},
 'per_illustrated_panel':{f:cov([r for r in records if r[1]==f])for f in ('f84v','f81r','f10v')},
 'sections_published':Counter(mapped.values()),'sections_ivtff':Counter(sections.values()),
 'by_panel':{f:(sections[f],mapped[f],cov([r for r in records if r[1]==f and r[-1]]))for f in mapped if mapped[f]!=sections[f]},
 'HP_extra':cov([r for r in records if mapped[r[1]] in 'HP' and r[2]not in 'HP' and r[-1]]),
 'rho':{s:coef(sample('HP',m),core)for s,m in [('parallel',mapped),('ivtff',sections)]}}
def printed_check():
 # Confirm every running token has a matching normalized string in running blocks,
 # and that every label is exactly represented in the parallel work as a group.
 assert not alignment()
 assert set(sections)==set(mapped)
 labels=defaultdict(list)
 total=Counter()
 for loc,face,sec,tag,raw,ev,ws,p in records:
  if not p:labels[face].append((tag,total[face],ev))
  total[face]+=len(ev)
 assert {p:labels[p]for p in mapped}=={p:printed_text[p]['labels'] for p in mapped}
 assert all(norm(w)==v for f,row in printed_text.items()for w,v in zip(row['eva'],row['norm']))
 assert all(sum(1 for r in records if r[1]==f for w in r[6])==total[f]for f in mapped)
 f10=[r for r in records if r[1]=='f10v']
 cleanall=[r for r in f10 if all(strict(r[4])) and all(x in core for x in r[6])]
 cleanhits=hits([(k,t)for k,t in sample('H',clean=True)if k.startswith('f10v.')],CLAIMS+SPECIFIC)[0]
 assert not cleanall and not cleanhits
 line=f10[0]
 return {'no_mismatches':True,'all_panels':len(mapped),'total_printed_EVA_and_Italian_items':sum(total.values()),'running_with_explicit_normalization':sum(len(r[6])for r in records if r[-1]),'labels_reconstructed':sum(len(r[6]) for r in records if not r[-1]),'f10v_eligible_clean':0,'f10v_first_line':dict(id=line[0],raw=line[4],normalized=line[6],l1=[int(t in core)for t in line[6]],dual=[int(t in dual)for t in line[6]],repeated=[(j+1,line[5][j],gloss(t))for j,t in enumerate(line[6])if line[6].count(t)>1])}
def ndict():
 # Discovery: deterministic non-identifiability conditioned on repeated code counts,
 # the role at every slot and every directed observed role edge in our frozen controls.
 suite=groups()
 used={u for name,X in suite for edges in hits(X,CLAIMS+SPECIFIC)[0].values()for a in edges for u in a[2:4]}
 blocks=defaultdict(list)
 every=Counter(w for t in records for w in t[6])
 counts=[Counter(w for _,xs in x for w,t in xs if t!='?')for _,x in suite]
 for w in sorted(core-used):
  g,u=classify(gloss(w))
  if g=='?':continue
  blocks[g,w in dual,every[w],tuple(c[w] for c in counts)].append(w)
 movable=[v for k,v in blocks.items() if len({classify(gloss(t))[1]for t in v})>=2]
 # Before exercising exhaustive swaps verify every selected gloss is distinct inside the group.
 assert all(len(set(gloss(w) for w in v))==len(v)for v in movable)
 L=sorted(core)
 public={w:gloss(w) for w in L}
 def sig(suite):
  return [(name,sha(str(sorted(Counter(g for k,r in rows for t,g in r).items()))),sha(str([[classify(g)[0]for t,g in r]for k,r in rows])),sha(str(sorted(hits(rows,CLAIMS+SPECIFIC)[0].items()))))for name,rows in suite]
 gold=sig(suite)
 n=0
 for perm in itertools.product(*(list(itertools.permutations(v))for v in movable)):
  altered=dict(public)
  for block,order in zip(movable,perm):
   for i,j in zip(block,order):altered[i]=public[j]
  assert set(altered)==core # the verifier's entire choice criterion
  assert Counter({w:every[w]for w in L})==Counter({w:every[w] for w in altered})
  assert Counter(t for w in L for t in [public[w]]*every[w])==Counter(t for w in L for t in [altered[w]]*every[w])
  alt=[(name,[(k,[(t,altered[t] if g!='?' else g)for t,g in r])for k,r in x]) for name,x in suite]
  assert sig(alt)==gold
  n+=1
 assert n==math.prod(math.factorial(len(v))for v in movable)
 return dict(n_proved=n,buckets=[[dict(key=w,text=gloss(w),support=supports(w),count=every[w],view_counts=[c[w] for c in counts],sites=[(r[0],r[5][j])for r in records for j,t in enumerate(r[6]) if t==w])for w in block]for block in movable],ordered_signatures=gold)
if __name__=='__main__':
 out={'covers':covers(),'bootstrap_necessary':gaps(),'alignment':printed_check(),'indistinguishable':ndict()}
 with open('audit.json','w')as f:json.dump(out,f,indent=2,sort_keys=True)
 print(out['covers']['rho']);print(out['indistinguishable']['n_proved'])

