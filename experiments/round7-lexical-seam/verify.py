"""Independent partition/count checks on the published predictions and score table."""
from score import *
import statistics
def lines(test):
 pred=read(('ref' if test else 'vo')+'-prediction');sites=list(sites_ger()if test else sites_vms())
 stats=json.loads((BASE/('ref'if test else 'vo')).with_suffix('.json').read_text())
 observed=set();seen=set();expect=[];summ=Counter();full=Counter()
 for grp,loc,b,w,t,a,d,h in sites:
  if not h:
   observed.add(w)
   if a==1:full[0,w[:4]]+=1
   if d==1:full[1,w[4:]]+=1
   if not test:assert grp!='T'
   else:assert grp!='F001'
  else:
   if not test:assert t==a==d==-1
   if w in observed:summ['seen_sequence']+=1;continue
   if w in seen:summ['within_repeated']+=1;continue
   seen.add(w);expect.append((loc,w,b,t))
 assert dict(summ)=={k:stats['counts'][k]for k in summ}
 assert len(pred)==stats['counts']['eligible']==len(expect)
 for x,(loc,w,b,t)in zip(pred,expect,strict=True):
  assert (x['loc'],x['block'])==(loc,b)and x['seen']==[full[0,w[:4]],full[1,w[4:]]]
  if test:assert x['answer']==t
  else:assert ''.join(w)==x['word']and w not in observed and ''.join(w[2:6])==x['cx']
 print('Full prediction ledger:',len(pred),'site types, no training overlap; exposed',summ)
 return pred
def compare(pred,gold):
 groups=defaultdict(lambda:defaultdict(lambda:[[],[]]))
 for z in pred:groups[z['block']][z['cx']][z['answer']].append(z['score'])
 pairs=0;blocks=0;contexts=set();counts=0
 for k,rows in groups.items():
  per=[]
  for c,(a,b)in rows.items():
   if not (a and b):continue
   contexts.add(c);counts+=len(a)+len(b)
   scores=list(itertools.product(a,b));pairs+=len(scores)
   loss=[statistics.mean(math.log2(1+math.exp(lo[i]-hi[i]))for lo,hi in scores)for i in range(3)]
   per.append(loss)
  if per:
   blocks+=1;assert np.allclose(np.mean(per,axis=0),gold['blocks'][k]['loss'],rtol=0,atol=1e-10)
 assert blocks==len(gold['blocks'])and counts==gold['nsites_matched']and pairs==gold['n_pairs']and len(contexts)==gold['n_contexts']
 print('Manual pooled loss checks:',blocks,counts,pairs,len(contexts))
def main():
 compare(lines(True),benchmark)
 scores=json.loads((BASE/'scores.json').read_text());assert adjusted(scores['all'])==scores['confirmatory']
 data=[]
 for z,b in zip(lines(False),read('outcomes'),strict=True):
  assert z['loc']==b['loc']
  if b['status'] in ('no_lane','unreliable_centers'):continue
  if b['dice']<.70:assert b['status']=='low_dice';continue
  if min(b['blank'])>=.75*b['h'] and max(b['bridge'])==0:t='wide'
  elif max(b['blank'])<.525*b['h']:t='narrow'
  else:t='indeterminate'
  assert t==b['status']
  if t in ('wide','narrow'):data.append(dict(z,answer=int(t=='wide'),it=b['it']))
 compare(data,scores['all']);compare([v for v in data if v['it']],scores['IT_letters_only'])
if __name__=='__main__':main()
