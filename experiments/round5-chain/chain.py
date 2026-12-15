"""Fixed overlap audit. No phonetic values attached to the tokens."""
from pathlib import Path
from hashlib import sha256
import sys,os,json,random,itertools,collections
from collections import Counter,defaultdict
P=Path(__file__).resolve().parent;F=P.parent/'round5-face-repeat'
def digest(p):return sha256(p.read_bytes()).hexdigest()
assert digest(P/'before.md')=='1cd2bf4d5afbde215e6ea414c5599c1b4b46e68a7df7097b1550c28da45d5dc4'
assert digest(F/'triples.py')=='b513f6b9ef4b51aefe80c39a21bdca6f37f382b3cbd4363bea831c904684dc3d'
assert digest(F/'scores.json')=='3e733b630756648813d8da4aa17be7e5fda652c066fe10ff78dd695e2d1ba683'
sys.path.insert(0,str(F))
import triples
corpus=json.loads((F/'scores.json').read_text())
ED=['ZL3b-n.txt','IT2a-n.txt','GC2a-n.txt','RF1b-e.txt']
DISC='M_B_B_2';TEST='T_S_B_3'
SELECT={k:[n for n in v if n not in (108,10)]for k,v in corpus['ZL']['groups'].items()if k in (TEST,DISC)or k[0]in 'ABCDEFG' and k[1:]=='_H_A_1'}
assert sorted(SELECT[TEST])==[103,104,105,106,107,111,112,113,114]
assert sorted(SELECT[DISC])==[75,77,78,79,80,81,82,83,84]
N=4999; SEED=81012437
def extract(lines,allowed):
 tags=[];vals=[]
 for f in sorted(allowed):
  for side in 'rv':
   for line,tokens in lines[f,side]:
    i=0
    while i<len(tokens):
     if not tokens[i]:i+=1;continue
     j=i+1
     while j<len(tokens)and tokens[j]:j+=1
     tags.append((f,side,line,i,len(tokens)))
     vals.append(tuple(tokens[i:j]));i=j
 return tags,vals
def makeindex(text):
 idx=defaultdict(list)
 for r,w in enumerate(text):
  for i in range(len(w)-2):idx[w[i:i+3]].append((r,i))
 return idx,{t for t,l in idx.items()if len(l)>=2}
def scan(tags,text,idx=None,rep=None,detail=True):
 if idx is None:idx,rep=makeindex(text)
 def loc(a):
  r,i=a;return tags[r][2]+':'+str(tags[r][3]+i+1)
 def lineend(a):
  r,i=a;return tags[r][3]+i+3==tags[r][4]
 def linestart(a):
  r,i=a;return tags[r][3]+i==0
 levels=Counter();out={};sig={}
 for t in rep:
  pair=idx[t]
  if len(pair)!=2:continue
  levels['exactly_two']+=1
  a,b=pair
  if tags[a[0]][:2]==tags[b[0]][:2]:continue
  levels['distinct_faces']+=1
  mid={tags[a[0]][0],tags[b[0]][0]}
  best=0;matches=[];contexts=[]
  for (r,i),(s,j) in ((a,b),(b,a)):
   if i<2 or j+5>len(text[s]):continue
   best=max(1,best)
   u=text[r][i-2:i+1];w=text[s][j+2:j+5]
   if t==u or t==w or u==w:continue
   best=max(2,best);contexts.append((tags[r][:2],tags[s][:2],u,w))
   U=[z for z in idx[u]if tags[z[0]][0]not in mid]
   W=[z for z in idx[w]if tags[z[0]][0]not in mid]
   if not U and not W:continue
   best=max(3,best)
   if not U or not W:continue
   best=max(4,best)
   valid=[(x,y)for x in U for y in W if tags[x[0]][0]!=tags[y[0]][0]]
   if not valid:continue
   best=max(5,best)
   edges=[(x,y)for x,y in valid if lineend(x) and linestart(y)]
   if edges:best=6
   if detail:
    for x,y in valid:
     matches.append(dict(U=' '.join(u),W=' '.join(w),four=[loc(x),loc((r,i)),loc((s,j)),loc(y)],both_edges=(x,y)in edges))
  sig[t]=(best,tuple(sorted(contexts)))
  for i,key in enumerate(['room_both','three_types','one_outside','both_outside','chain','ends'],1):
   if i<=best:levels[key]+=1
  if best>=5:
   if len(mid)==1:levels['chain_same_leaf']+=1
   if detail:out[' '.join(t)]=sorted(matches,key=lambda z:z['four'])
 return levels,out,sig
def observed(tags,text):
 idx,rep=makeindex(text);levels,out,sig=scan(tags,text,idx,rep)
 return dict(runs=len(text),words=sum(map(len,text)),triples=sum(map(len,idx.values())),repeated_types=len(rep),
   stages={k:levels[k]for k in ['exactly_two','distinct_faces','room_both','three_types','one_outside','both_outside','chain','ends','chain_same_leaf']},hits=out)
def classes(tags,text,k,within):
 groups=defaultdict(list)
 for r,w in enumerate(text):
  for d in range(1,len(w)-k+1):
   groups[d,tags[r][0] if within else 0,w[-d-k:-d]].append(r)
 return [(d,pp)for (d,leaf,ctx),pp in sorted(groups.items())if len(pp)>1]
def invariant(tags,text,k,within):
 out=Counter()
 for r,w in enumerate(text):
  f=tags[r][0]if within else 0
  for d in range(1,len(w)-k+1):
   out[f,d,w[-d-k:len(w)-d+1]]+=1
 return out
def reorder(text,groups,rng):
 new=text.copy()
 for d,rows in groups:
  tail=[new[r][-d:]for r in rows];rng.shuffle(tail)
  for r,v in zip(rows,tail):new[r]=new[r][:-d]+v
 return new
def modify(idx,reps,prev,new,changed):
 touch=set()
 for r in changed:
  for i in range(len(new[r])-2):
   a=prev[r][i:i+3];b=new[r][i:i+3]
   if a==b:continue
   idx[a].remove((r,i));idx[b].append((r,i));touch.add(a);touch.add(b)
 for t in touch:
  if len(idx[t])>=2:reps.add(t)
  else:reps.discard(t)
def compare(tags,text,k,within):
 groups=classes(tags,text,k,within);rng=random.Random(SEED)
 movable=sorted({i for _,rows in groups for i in rows})
 variable=sum(len({text[r][-d:]for r in rows})>1 for d,rows in groups)
 prop=invariant(tags,text,k,within);idx,reps=makeindex(text);orig_reps=set(reps)
 base,_,oldsig=scan(tags,text,idx,reps)
 count=Counter();same=Counter();half=Counter();changedV=set();changedLevel=set();changes=[];prev=text
 for sim in range(N):
  new=reorder(text,groups,rng)
  if sim in [0,1,2,10,100,N-1]:
   assert all(len(w)==len(v)and w[:k]==v[:k]for w,v in zip(text,new))
   assert invariant(tags,new,k,within)==prop
  modify(idx,reps,prev,new,movable)
  z,_,sg=scan(tags,new,idx,reps,False)
  if sim in [0,1,2,10,100,N-1]:
   assert (z,{},sg)==scan(tags,new,detail=False)
   if k==2:assert reps==orig_reps
  for t,v in oldsig.items():
   if sg.get(t)!=v:changedV.add(t)
   if sg.get(t,(-1,()))[0]!=v[0]:changedLevel.add(t)
  changes.append(sum(sum(a!=b for a,b in zip(text[i],new[i]))for i in movable if text[i]!=new[i]))
  count[z['chain']]+=1;same[z['chain_same_leaf']]+=1;half[z['one_outside']]+=1
  prev=new
 ge=sum(n for c,n in count.items()if c>=base['chain'])
 return dict(k=k,within_leaf=within,seed=SEED,n=N,classes=len(groups),unequal_initial_suffix=variable,reachable_rows=len(movable),
  changed_word_min_mean_max=[min(changes),round(sum(changes)/N,4),max(changes)],
  observed_central_distinctfaces=len(oldsig),central_context_or_level_ever_changed=len(changedV),central_level_ever_changed=len(changedLevel),
  scores=dict(count),same_leaf=dict(same),atleast_one=dict(half),p_ge=(ge+1)/(N+1),informative=len(count)>=2)
def remap(tags,swaps):
 rev={x:y for i,j in swaps for x,y in ((i,j),(j,i))}
 return [(rev.get(f,f)if s=='v'else f,s,n,i,l)for f,s,n,i,l in tags]
def physical(tags,text,allowed):
 blocks=[(i,j)for i,j,_ in corpus['ZL']['blocks']if i in allowed and j in allowed]
 out=Counter();idx,reps=makeindex(text)
 for bits in itertools.product([0,1],repeat=len(blocks)):
  z,_,_=scan(remap(tags,[b for b,j in zip(blocks,bits)if j]),text,idx,reps)
  out[z['chain'],z['chain_same_leaf']]+=1
 checks={}
 if 80 in allowed:
  sizes={i:len(makeindex([w for w,t in zip(text,tags)if t[:2]==(i,'v')])[0])for i in allowed}
  for i in allowed:
   if i==80 or max(sizes[80],sizes[i])>2*min(sizes[80],sizes[i]):continue
   z,results,_=scan(remap(tags,[(80,i)]),text,idx,reps)
   checks[i]=dict(sizes=[sizes[80],sizes[i]],all=z['chain'],same=z['chain_same_leaf'],central=sorted(results))
 return dict(paired=blocks,all_and_sameleaf=[[*x,v]for x,v in sorted(out.items())],f80_swaps=checks)
def planted(tags,text):
 chosen=[]
 for f in sorted({t[0]for t in tags})[:8]:
  a=[i for i,w in enumerate(text)if tags[i][0]==f and len(w)>=7]
  assert len(a)>=2;chosen.append(a[:2])
 def inject(why):
  sample=text.copy();labels=[]
  for g in range(2):
   (x,_),(L,L2),(R,_),(y,_)=chosen[4*g:4*g+4]
   a,b,c,d,e,f,h,i,j=['S'+str(g)+z for z in 'abcdefhij']
   labels.append(' '.join([c,d,e]))
   def add(which,array):sample[which]=tuple(array)+sample[which][len(array):]
   add(x if why!='same_leaf'else L2,[a,b,c])
   add(L,[a,b,c,d,e])
   add(R,[c,(i if why=='center_changed'else d),e,e,f,h]if why=='right_detached'else [c,(i if why=='center_changed'else d),e,f,h])
   add(y,[e,f,h])
  assert list(map(len,sample))==list(map(len,text))
  res=observed(tags,sample)
  actual=sorted(set(labels)&set(res['hits']));assert len(actual)==(2 if why=='intact'else 0)
  return dict(hits=actual,total=res['stages']['chain'])
 return {case:inject(case)for case in ['intact','center_changed','right_detached','same_leaf']}
def test():
 tags=[(i,'r','f'+str(i)+'r.1',0,5)for i in range(4)]
 seq=[tuple(x)for x in ('zzabc','abcde','cdefg','fgxxq')]
 assert not observed(tags,seq)['hits']
 seq[3]=tuple('efgzz');assert observed(tags,seq)['stages']['ends']==1
 seq2=[tuple(x)for x in ('zzabc','zabcd','zabce','zabcf')];g=classes(tags,seq2,2,False)
 assert g and invariant(tags,seq2,2,False)==invariant(tags,reorder(seq2,g,random.Random(3)),2,False)
def main():
 test();out={}
 for ed in ED+['Ha1']:
  name=ed[:2]if ed!='Ha1'else ed;out[name]={}
  if ed=='Ha1':met,lines=triples.halle();groups=corpus['Ha1']['groups']
  else:met,lines=triples.voy(ed);groups=SELECT
  for key,allowed in sorted(groups.items()):
   tags,text=extract(lines,allowed)
   z=observed(tags,text);out[name][key]=dict(allowed=allowed,observed=z)
   if key in (TEST,DISC) or name=='Ha1':print(name,key,z,flush=True)
   if name=='ZL'and key in (TEST,DISC):
    out[name][key]['physical']=physical(tags,text,allowed)
    if key==TEST:out[name][key]['controls']=planted(tags,text)
    out[name][key]['draws']=[]
    for k,w in ((2,True),(2,False),(1,True)):
     u=compare(tags,text,k,w)
     out[name][key]['draws'].append(u);print('NULL',key,u,flush=True)
 s=json.dumps(out,sort_keys=True,indent=1,ensure_ascii=False)+'\n';p=P/'out.json'
 if '--make'in sys.argv:p.write_text(s)
 else:assert s==p.read_text()
if __name__=='__main__':main()
