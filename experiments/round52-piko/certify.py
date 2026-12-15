"""Check witnesses from actual strings, compare exhaustive tiny cases, verify branch accounting."""
import tempfile, math, random, subprocess
from witnesses import *
def run(binary,data,flags=[]):
 return [list(map(int,row.split()))for row in subprocess.run([str(binary),*map(str,flags)],input=data,stdout=subprocess.PIPE,check=True).stdout.decode().splitlines()]
def calculate(txt,sv,pf,n):
 a=run(sv,txt)
 score,visited,steps=a[0];mapping=a[1]
 assert sorted(mapping)==list(range(1,n+1))
 proof=run(pf,txt,[score])
 assert len(proof)==n+1 and proof[n][1]==1
 for j,(depth,nodes,below,hit) in enumerate(proof):
  assert j==depth and nodes>=below+hit>=0 and min(below,hit)>=0
  if j:assert (nodes-below-hit)*j==proof[j-1][1]
  else:assert nodes==below+hit
 sums=[sum(t[i]*math.factorial(t[0])for t in proof)for i in (2,3)]
 assert sum(sums)==math.factorial(n)and sums[1]>0
 return {'best':score,'witness':mapping,'solver_nodes':visited,'solver_candidates_visited':steps,'proof_partitions':proof,'n_below':sums[0],'n_optimal':sums[1],'sum':sum(sums)}
def checktoy(sv,pf):
 rng=random.Random(20261215)
 for n in range(2,8):
  for j in range(7):
   m=8+j;preds=[];ss=['%d %d'%(m,n)]
   for i in range(m):
    k=rng.randrange(1,n+1);domain=tuple(sorted(rng.sample(range(n),k)))
    choices=sorted(set(tuple(rng.sample(range(1,n+1),k))for _ in range(rng.randrange(6))))
    preds.append((domain,set(choices)));ss.append(' '.join(map(str,[i,1,k,len(choices)]+[x+1 for x in domain])))
    ss.extend(' '.join(map(str,z))for z in choices)
   calc=calculate(('\n'.join(ss)+'\n').encode(),sv,pf,n)
   def evalscore(x):
    return sum(tuple(x[j]for j in u)in v for u,v in preds)
   trials=Counter(evalscore(k)for k in itertools.permutations(range(1,n+1)))
   assert max(trials)==calc['best']==evalscore(calc['witness'])and trials[calc['best']]==calc['n_optimal']
def pattern(t):
 z=t[0]+' '+t[1]
 return (len(t[0]),tuple(z.index(c) for c in z))
def confirm(tag,seq,ref,B,keymap,selected_info,idx):
 # Separate Unicode recoding of candidate set; retain header and each candidate mask.
 lines=iter(B.decode().splitlines()); assert next(lines)=='566 22' and len(seq)==566
 match=[];lost=[]
 for j,(query,loc)in enumerate(seq):
  line=next(lines);h,sel,nu,nn,*u=map(int,line.split())
  assert h==j and sel==selected_info[j] and nu==len(u)
  num=[K['R49'].index(k)+1 for k in ''.join(query)]
  assert sorted(set(num))==u
  trials=[tuple(map(int,next(lines).split()))for _ in range(nn)]
  choices=[]
  for k in idx.get(pattern(query),()):
   z=''.join(k);mp={};im={}
   for c,y in zip(num,z):
    assert mp.setdefault(c,y)==y and im.setdefault(y,c)==c
   choices.append(tuple(1+alphabet.index(mp[c])for c in u))
  assert sorted(choices)==trials
  translated=tuple(''.join(alphabet[keymap[K['R49'].index(c)]-1]for c in w)for w in query)
  if translated in ref:match.append((j+1,loc))
  if not sel:
   assert not trials;lost.append(j+1)
 assert next(lines,None)is None
 return match,lost
def main():
 with tempfile.TemporaryDirectory()as tmp:
  sv,pf=Path(tmp)/'sv',Path(tmp)/'pf'
  for src,out in [('solve.cpp',sv),('proof.cpp',pf)]:subprocess.run(['g++','-std=c++17','-O3',src,'-o',str(out)],check=True)
  checktoy(sv,pf)
  raw,clean,_,_=hist();meta=json.loads(Path('witnesses.json').read_text());scores={}
  for mode,data in [('all',raw),('clean',clean)]:
   pool={k:v for k,v in data.items()if not k.startswith('Deut')};test={k:v for k,v in data.items()if k.startswith('Deut')}
   ref=set();idx=defaultdict(set)
   for value in pool.values():ref.update(zip(value,value[1:]))
   for pair in ref:idx[pattern(pair)].add(pair)
   for d in ('raw','rev'):
    tag=mode+d;B=(C/f'52w{tag}.txt').read_bytes();assert sha(B)==meta[tag]['sha256']
    calc=calculate(B,sv,pf,22)
    seq=[];eligible=Counter(tuple(map(len,p)) for a in test.values()for p in zip(a,a[1:]))
    selected=[]
    for n in [25,26]:
     for row,t in enumerate(field(n),1):
      w=(t if d=='raw'else t[::-1]).split()
      assert all(set(item)<=set(alphabet) for item in w)
      for i,p in enumerate(zip(w,w[1:]),1):
       seq.append((p,[n,row,i]))
       lk=tuple(map(len,p));selected.append(int(eligible[lk]>0));eligible[lk]-=selected[-1]
    checks,lost=confirm(tag,seq,ref,B,calc['witness'],selected,idx)
    assert len(checks)==calc['best']
    calc['dropped_1based_empty_rows']=lost;calc['witness_matches']=checks
    scores[tag]=calc
    print(tag,calc['best'],calc['n_optimal'],calc['sum'],len(lost),flush=True)
  save('optima.json',{'cases':scores,'n_toy':42,'alphabet':alphabet,'target_alphabet_by_id':K['R49']})
if __name__=='__main__':main()
