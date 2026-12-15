from power import *
def groupid(doc,mode):
 key=doc.split('__')[-1]
 if mode and key in ('107','108'):return 'paired-letters'
 if mode and (key in ('54','55')or(mode==2 and key=='4pril')):return 'paired-treaty'
 return doc
def main():
 lock('LINK-LOCK')
 p=ud('ruthenian');m=Model(p['train']);idx=defaultdict(list);stats={}
 for w,n in windows(p['eval']):idx[forms(w)].append((w,n))
 for mode in (0,1,2):
  tally=Counter();pairs=[]
  for w,n in windows(p['eval']):
   y=forms(w);s=sounds(y)
   if s in m.signs or not supported(s):continue
   tally['eligible']+=1;pred=m.decode(s)[0]
   if not pred:continue
   tally['predicted']+=1
   refs=[(q,b)for q,b in idx.get(pred,[])if groupid(q[0].doc,mode)!=groupid(w[0].doc,mode)]
   if not refs:continue
   tally['witnesses']+=1
   if n and len(refs)==1 and refs[0][1]:
    a,b=refs[0];third=y==pred;fourth=c.cons(b.val)==c.cons(n.val)
    tally['next_possible']+=1;tally['next_matches_alone']+=int(fourth);tally['first_three']+=int(third)
    tally['first_three_and_next']+=int(third and fourth)
    pairs.append([w[0].place,w[0].ix,a[0].place,a[0].ix,third,fourth])
  print(mode,dict(tally));stats[mode]=dict(counts=tally,places=pairs)
 assert stats[0]['counts']['next_possible']==13 and stats[0]['counts']['first_three_and_next']==10
 return stats
if __name__=='__main__':
 t=main();f=D/'linked.json';s=json.dumps(t,ensure_ascii=False,indent=1)+'\n'
 if '--record'in sys.argv:
  with f.open('x')as g:g.write(s)
 else:assert f.read_text()==s
 print(c.sha(s.encode()))
