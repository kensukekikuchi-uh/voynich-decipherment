from bound import *
from pathlib import Path
chosen=(13,1,2,15)
key={x:i+1 for i,x in enumerate(K['R49'])};target={c:i+1 for i,c in enumerate(alphabet)}
def build():
 raw,clean,_,_=hist();allsets={};metadata={};main=[]
 for mode,recs in [('all',raw),('clean',clean)]:
  rr={k:a for k,a in recs.items()if not k.startswith('Deut')};pos={k:a for k,a in recs.items()if k.startswith('Deut')};uniq,idx=paircodes(rr)
  for d in ('raw','rev'):
   tag=mode+d;sets=[];txt=[];pr=[];kount=Counter(tuple(map(len,p))for _,_,p in windows(pos,2))
   nw=0
   for f in 'rv':
    for row,st,p in windows(source(f,'R49',d),2):
     l=tuple(map(len,p));use=int(kount[l]>0);kount[l]-=use
     pkey=[key[x] for x in ''.join(p)]
     q=sorted(set(pkey));hits=sorted(idx.get(sig(p),[]))
     codes=sorted({tuple(target[w[pkey.index(x)]] for x in q)for w in hits})
     assert len(hits)==len(codes)
     i=len(sets);nw+=len(codes)
     maps=[dict(zip(q,cl))for cl in codes]
     core=sorted({tuple(m.get(c,0)for c in chosen)for m in maps})
     assert len({tuple(x>0 for x in m)for m in core})<=1
     pr.append([list(x)for x in core])
     sets.append({'face':f,'pos':(row,st+1),'len':l,'selected':use,'source':q,'candidates':codes})
     txt.append(' '.join(map(str,[i,use,len(q),len(codes)]+q)))
     txt.extend(' '.join(map(str,c))for c in codes)
   assert len(sets)==566
   counts=Counter(x for z in sets if z['candidates']for x in z['source'])
   assert tuple(x for x,n in counts.most_common(4))==chosen
   b=('566 22\n'+'\n'.join(txt)+'\n').encode();(C/f'52w{tag}.txt').write_bytes(b)
   metadata[tag]={'sha256':sha(b),'trials':len(sets),'witnesses':nw,'selected':sum(t['selected']for t in sets),'potential':sum(bool(t['candidates'])for t in sets),'letter_hits':counts}
   allsets[tag]=sets
   main.append(pr)
 save('witnesses.json',metadata)
 q=C/'52private.json';q.write_text(json.dumps(main,separators=(',',':'))+'\n')
 print(q,sha(q.read_bytes()),q.stat().st_size)
 return allsets
if __name__=='__main__':build()
