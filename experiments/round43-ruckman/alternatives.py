from beam import *
def trial():
 assert os.environ.get('PYTHONHASHSEED')=='0'
 ans={};data,edges=corpus()
 assert test(data,edges,True)==json.load(open('main.json'))
 for flag1,flag2 in [(True,True),(False,True),(True,False),(False,False)]:
  d,e=corpus(flag1,flag2)
  o=test(d,e,False);v=o['checks']['f1r']
  ans[f'add{int(flag1)}gap{int(flag2)}']=dict(o['train'],same=v['same'],first=v['first'],diff=v['differences'],nouns=v['noun3_18'],missing=v['candidate_absent'])
 model=Beam(data)
 pages,seq,locs,_=ivtff()
 pre,suf,*_=valid(seq)
 k=('', 'r')
 def key(pair):
  p,s=pair
  return next((key for key in ((p,s),(p,''),('',s)) if key in model.ix),None)
 calls=defaultdict(list)
 seen=Counter()
 for f,ws in list(pages.items())[:10]:
  pairs=[parts(x,pre,suf) for x in ws]
  row=model.decode(pairs)
  for num,(w,pair,out) in enumerate(zip(ws,pairs,row),1):
   pos=locs[f][num-1]
   if f=='f1r' and num in [3,18]:
    assert out=='papaver' and key(pair)==k
    continue
   if w in ('ar','cthar'):calls[w].append((pos,w,out=='papaver'))
   if key(pair)==k:calls['same_index'].append((pos,w,out=='papaver'))
   if out=='papaver':calls['other_papaver'].append((pos,w,key(pair)==k))
   if w in ('ar','cthar') or key(pair)==k:seen[out]+=1
 ans['transfer']={t:{'size':len(v),'yes':sum(r[2] for r in v),'samples':v[:4],'marked':[r for r in v if r[2]][:3]} for t,v in calls.items()}
 ans['transfer']['distinct_outcomes']=len(seen)
 ans['transfer']['empty_classes']=[k for k in ('ar','cthar','same_index','other_papaver') if k not in calls]
 ans['present_indices']={str(w):len(model.ix[key(parts(w,pre,suf))]) for w in ('ar','cthar')}
 return ans
if __name__=='__main__':print(json.dumps(trial(),sort_keys=True,indent=2))
