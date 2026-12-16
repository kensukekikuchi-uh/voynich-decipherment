"""Tighten only the union gaps. Expose solved leaf *position sets* without changing DFS."""
from intervals import *
MARK='equal_best[left]++;return;'
OUTPUT='''cerr<<left;
   int assigned[23]{};
   for(int id:a)for(int i=1;i<=M;++i)if(raw[id].map[i]){
    assert(!assigned[i]||assigned[i]==raw[id].map[i]);assigned[i]=raw[id].map[i];
   }
   for(int i=1;i<=M;i++)cerr<<" "<<assigned[i];
   int last=-1;
   for(int id:a)if(raw[id].row!=last){last=raw[id].row;cerr<<" "<<last;}
   cerr<<"\\n";
   equal_best[left]++;return;'''
def check(id,d,idx,proof,loc):
 ed,convention,rev=id.split('-');aa=AA[d['alphabet_index']]
 assert aa[7]+aa[16]==convention
 src=inputs(ed,aa,rev=='R')
 q,pars=distinct(src);txt,_,_=make(q,idx)
 z=d['opt_over_union'];upper=z['best'];lower=d['realized']
 assert sha(txt)==z['input_SHA256']and upper-lower==1
 f=subprocess.run([str(proof),str(upper)],input=txt,capture_output=True,check=True)
 table=[list(map(int,x.split()))for x in f.stdout.decode().splitlines()]
 assert table==z['proof_partitions']
 counts=Counter();record=[];nm=0;winners=0
 for row in f.stderr.decode().splitlines():
  m,*u=map(int,row.split());w=u[22:];u=u[:22]
  rest=iter(sorted(set(range(1,23))-set(u)));mapped=[a or next(rest) for a in u]
  assert sorted(mapped)==list(range(1,23))and [i-1 for i,*_ in observe(q,mapped,loc)]==w
  assert len(w)==len(set(w))==upper and w==sorted(w)
  cnt,choices=score(pars,set(w));assert cnt<=upper
  n=math.factorial(m)
  cells=[]
  for cases in pars:
   u=set().union(*cases)&set(w)
   if not u:continue
   best=max(len(u&set(case))for case in cases)
   if best==len(u):continue
   used=sorted(u)
   cells.append({'row':q[used[0]][0],'position_indices_zero_based':used,'spans':[q[i][1]for i in used],'most_on_one_parse':best})
  assert upper-cnt==sum(len(a['spans'])-a['most_on_one_parse']for a in cells)
  record.append({'witness':mapped,'witness_parses':choices,'free':m,'union_hits':w,'on_legal_parses':cnt,'conflicts':cells})
  nm+=n;counts[m]+=1;winners+=n*(cnt==upper)
 assert nm==z['n_optimal']and all(counts[m]==c for m,_,__,c in table)
 assert lower in [r['on_legal_parses']for r in record]and max(r['on_legal_parses']for r in record)==(upper if winners else lower)
 return {'lower':lower,'union_max':upper,'achieve_union':winners,'true_max':upper if winners else lower,'terminals':record}
def main():
 d=json.loads(Path('intervals.json').read_text())['analysis']
 ref,loc=getref();idx=groupidx(loc)
 code=(p52/'proof.cpp').read_text();assert code.count(MARK)==1
 out={}
 with tempfile.TemporaryDirectory() as tmp:
  cpp=Path(tmp)/'list.cpp';binary=Path(tmp)/'list'
  cpp.write_text(code.replace(MARK,OUTPUT))
  subprocess.run(['g++','-std=c++17','-O3',str(cpp),'-o',str(binary)],check=True)
  for k,v in d.items():
   if v['realized']==v['opt_over_union']['best']:continue
   z=check(k,v,idx,binary,loc);out[k]=z
   print(k,z['union_max'],z['true_max'],z['achieve_union'],len(z['terminals']),Counter(p['row']for t in z['terminals']for p in t['conflicts']),flush=True)
 save('conflicts.json',out)
if __name__=='__main__':main()
