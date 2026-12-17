'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const dep=join(__dirname,'../c151-marginals/marginals.cjs')
if(hash(read(dep,'utf8'))!=='cff3f0ac974c695cdb9a9414de3fe3be6c440aba8add6e1cc54826d10bc2ee3c')throw Error('prior code digest')
const base=require(dep)
const second=join(__dirname,'../c162-coherence/coherence.cjs')
if(hash(read(second,'utf8'))!=='f973c1159b815e4835e6e98ba31d6cf8c358bb4f735ea4790109a82cb52c6a9f')throw Error('C162 digest')
const prev=require(second),calc=(hash=>{
 const must=(x,t='check')=>{if(!x)throw Error(t)}
 const ser=x=>JSON.stringify(x)+'\n',fp=x=>hash(ser(x)),eq=(x,y)=>ser(x)===ser(y)
 const range=n=>Array.from({length:n},(_,j)=>j),asc=(x,y)=>x-y,plus=(x,y)=>x+y
 const mask=v=>v.reduce((a,i)=>a+2**i,0),has=(m,i)=>Math.floor(m/2**i)%2
 const bit=j=>1n<<BigInt(j)
 const frequency=A=>{
  let C=[]
  for(let i of A.flat())C[i]=(C[i]||0)+1
  return C
 }
 // Dilate by every displacement between c and c*W, in logarithmic time.
 function free(X,c,W,n,right=false){
  if(!c)return X
  let k=1,m=(W-1)*c+1
  const shift=(Y,j)=>right?Y>>BigInt(j):Y<<BigInt(j)
  while(k<m){
   let a=Math.min(k,m-k)
   X|=shift(X,a);k+=a
  }
  return shift(X,c)&((2n<<BigInt(n))-1n)
 }
 // Check a positive certificate without relying on bit sets or support propagation.
 function witness(I,v,W,t,dict){
  for(let [g,row]of I.entries()){
   const word=v[g],m=row.length,n=word.length,back=[new Map([[0,-1]])]
   for(let i=0;i<m;i++){
    const x=dict.get(row[i]),nxt=new Map()
    for(let p of back[i].keys()){
     if(x!==undefined){
      if(word.startsWith(x,p))nxt.set(p+x.length,p)
     }else for(let k=p+1;k<=Math.min(n,p+W);k++)nxt.set(k,p)
    }
    back.push(nxt)
   }
   const tiles=[]
   let p=n
   for(let i=m;i;i--){
    let q=back[i].get(p),x=word.slice(q,p)
    must(q>=0&&x.length&&x.length<=W)
    if(dict.has(row[i-1]))must(x.length>=t&&x===dict.get(row[i-1]))
    tiles.push(x);p=q
   }
   must(p===0&&tiles.reverse().join('')===word)
  }
 }
 function maxima(I,v,W,p){
  const t=1,only=null
  must(I.length===v.length&&I.every((r,g)=>r.length<=v[g].length&&v[g].length<=W*r.length))
  let cnt=frequency(I),ids=range(cnt.length).filter(i=>cnt[i]>=2&&(!only||only.includes(i)))
  must(ids.length<52)
  let all=range(ids.length),id=new Map(),lens=[],bdom=[]
  let gaps=I.map((row,g)=>{
   let word=v[g],m=row.length,n=word.length,f=[],here=[]
   for(let j=0;j<n;j++)for(let r=t;r<=W&&j+r<=n;r++){
    let u=word.slice(j,j+r)
    if(!id.has(u)){id.set(u,id.size);lens.push(BigInt(u.length))}
    let k=id.get(u)
    f[k]=(f[k]||0n)|bit(j)
   }
   for(let [p,x]of row.entries()){
    let a=ids.indexOf(x)
    if(a<0)continue
    here.push([a,p])
    let l=m-p-1,vals=bdom[a]||f.map((x,k)=>k).filter(k=>k!=null)
    bdom[a]=vals.filter(k=>{
      if(!f[k])return false
      let h=n-Number(lens[k]),lo=Math.max(p,h-W*l),hi=Math.min(p*W,h-l)
      return lo<=hi&&!!(f[k]&(bit(hi+1)-bit(lo)))
    })
   }
   return {m,n,f,here}
  })
  let known=new Map()
  // Each variable is a literal spelling. Each gap filters words by reachable starts and ends.
  function allowed(S){
   let index=mask(S)
   if(known.has(index))return known.get(index)
   let layout=gaps.map(({m,n,f,here})=>{
    let last=-1,r=here.filter(([a])=>S.includes(a)).map(([a,p])=>{
     let before=p-last-1
     last=p
     return [a,before]
    })
    return {n,f,r,tail:m-last-1}
   }).filter(g=>g.r.length)
   function visit(D){
    while(true){
     if(S.some(a=>!D[a].length))return false
     let moved=false
     for(let {n,f,r,tail}of layout){
      let L=[],X=1n
      for(let [a,before]of r){
       X=free(X,before,W,n);L.push(X)
       let Y=0n
       for(let k of D[a])Y|=(X&f[k])<<lens[k]
       if(!Y)return false
       X=Y
      }
      let Y=free(bit(n),tail,W,n,true)
      for(let i=r.length-1;i>=0;i--){
       let [a,before]=r[i],kept=[],Z=0n
       for(let k of D[a]){
        let pos=L[i]&f[k]&(Y>>lens[k])
        if(pos){kept.push(k);Z|=pos}
       }
       if(!kept.length)return false
       if(kept.length<D[a].length){D[a]=kept;moved=true}
       Y=free(Z,before,W,n,true)
      }
     }
     if(!moved)break
    }
    let left=S.filter(a=>D[a].length>1)
    if(!left.length){
     const lex=Array.from(id.keys())
     witness(I,v,W,t,new Map(S.map(a=>[ids[a],lex[D[a][0]]])))
     return true
    }
    let a=left.reduce((x,y)=>D[x].length<=D[y].length?x:y)
    for(let k of D[a]){
     let T=D.slice();T[a]=[k]
     if(visit(T))return true
    }
    return false
   }
   let ok=visit(bdom.slice())
   known.set(index,ok);return ok
  }
  const every=all.slice(p)
  must(eq(ids.slice(0,p),range(p)))
  if(!allowed(every))return [-1,[]]
  const feasible=L=>allowed(every.concat(L))
  const solo=all.slice(0,p).filter(a=>feasible([a]))
  let best=-1,out=[],seen=new Set()
  // Search downward from all individually possible types.
  // Any infeasible subset F forces a deletion in F; shrinking F is only an efficiency aid.
  function descend(S){
   if(S.length<best||seen.has(mask(S)))return
   seen.add(mask(S))
   if(feasible(S)){
    if(best<S.length){best=S.length;out=[]}
    out.push(mask(S));return
   }
   if(S.length<=best)return
   let core=S.slice()
   for(let i of S){
    let less=core.filter(j=>j!==i)
    if(!feasible(less))core=less
   }
   for(let i of core)descend(S.filter(x=>x!==i))
  }
  descend(solo)
  return [best,out.sort(asc)]
 }

 // Enumerate set partitions in restricted growth order.
 function partitions(k){
  let a=[]
  function go(x,next){
   if(x.length===k){a.push(x);return}
   for(let i=0;i<=next;i++)go(x.concat(i),Math.max(i+1,next))
  }
  go([],0)
  return a
 }
 function spec(u,cut){
  const freq=frequency(u.I),a=frequency(u.I.slice(0,cut)),p=range(freq.length).filter(i=>freq[i]===2),s=range(freq.length).filter(i=>freq[i]>2)
  let choices=[[]]
  for(let i of s){
   let v=partitions(freq[i])
   choices=choices.flatMap(z=>v.map(x=>z.concat([x])))
  }
  return {p,s,a,choices}
 }
 function metric(parts,firsts,err,pairs){
  let C=err,D=err,M=err,F=err,R=err,L=err?2:1
  for(let [i,u]of parts.entries()){
    let n=new Set(u).size,h=firsts[i]||0
    let counts=[...new Set(u)].map(x=>u.filter(k=>k===x).length)
    C+=+(n>1);D+=n-1
    M+=u.length-Math.max(...counts)
    F+=u.filter(k=>k!==u[0]).length
    R+=u.filter(k=>k!==u[h%u.length]).length
    L=Math.max(L,n)
  }
  must(D<=M&&M<=F&&M<=R&&C<=D&&err<=pairs)
  return [C,D,M,F,R,L]
 }
 function frontier(A){
  let d=new Map()
  for(let [v,n] of A){
    let k=ser(v)
    d.set(k,(d.get(k)||0)+n)
  }
  let Z=[...d.keys()].map(k=>JSON.parse(k))
  let non=Z.filter(q=>!Z.some(p=>q!==p&&p.every((x,j)=>x<=q[j])))
  let cmp=(x,y)=>{for(let i=0;i<6;i++)if(x[i]!==y[i])return x[i]-y[i];return 0}
  return non.sort(cmp).map(a=>a.concat(d.get(ser(a))))
 }
 function solve(u,W,cut){
  let {p,s,a,choices}=spec(u,cut)
  let freq=frequency(u.I),h=s.map(i=>a[i]||0),nb=p.length,Z=[],rows=[],hist=range(nb+2).map(()=>0)
  for(let pattern of choices){
    let names=new Map(),seen=[]
    let I=u.I.map(g=>g.map(x=>{
      let k=p.indexOf(x)
      if(k>=0)return k
      let j=seen[x]||0;seen[x]=j+1
      let code=x+':'+(freq[x]>2?pattern[s.indexOf(x)][j]:0)
      if(!names.has(code))names.set(code,names.size+nb)
      return names.get(code)
    }))
    let [b,opt]=maxima(I,u.v,W,nb)
    must(new Set(opt).size===opt.length)
    if(b>=0){
      must(opt.length&&opt.every(z=>range(nb).filter(i=>has(z,i)).length===b))
      let score=metric(pattern,h,nb-b,nb)
      Z.push([score,opt.length])
    }else must(!opt.length)
    rows.push([b,opt.length,fp(opt)])
    hist[b+1]++
  }
  let front=frontier(Z)
  return [choices.length,choices.length-hist[0],hist,fp(rows),front,range(6).map(i=>Math.min(...front.map(r=>r[i])))]
 }
 function toys(){
  let cases=0,runs=0,signs=0,conflict=0,zero=0
  function check(I,v,W,cut){
    let s=solve({I,v},W,cut),cnt=frequency(I),a=frequency(I.slice(0,cut)),x=[],Z=new Map()
    function emit(g,i,pos){
      if(g===I.length){
        let keys=range(cnt.length).filter(j=>cnt[j]>1)
        let part=keys.map(j=>{
          let D=new Map()
          return x.filter(y=>y[0]===j).map(([,w])=>{if(!D.has(w))D.set(w,D.size);return D.get(w)})
        })
        let score=metric(part,keys.map(j=>a[j]||0),0,0)
        for(let [j,vv]of part.entries()){
         let hh=a[keys[j]]||0
         if(vv.filter(c=>c===vv[0]).length!==vv.filter(c=>c===vv[hh%vv.length]).length)signs++
        }
        Z.set(ser(part),[score,1]);runs++;return
      }
      if(i===I[g].length){if(pos===v[g].length)emit(g+1,0,0);return}
      for(let r=1;r<=W&&pos+r<=v[g].length;r++){
       x.push([I[g][i],v[g].slice(pos,pos+r)])
       emit(g,i+1,pos+r);x.pop()
      }
    }
    emit(0,0,0)
    must(eq(frontier([...Z.values()]),s[4]),'partition check')
    if(s[2][0])conflict++
    if(s[2][1])zero++
    cases++
  }
  for(let i=0;i<160;i++){
   let w=i+317,rand=m=>{w=(Math.imul(w,1664525)+1013904223)>>>0;return (w>>>7)%m}
   let I=range(2).map(()=>range(2+rand(3)).map(()=>rand(4)))
   let v=I.map(g=>range(g.length+rand(2*g.length+1)).map(()=>'ab'[rand(2)]).join(''))
   check(I,v,3,1)
  }
  check([[0,1],[1,0]],['aba','aba'],2,1)
  check([[0,0,0],[0]],['abc','c'],1,1)
  check([[0,1,0],[1,0,1]],['aaa','aaa'],3,1)
  check([[0,1],[0,1]],['ab','ba'],1,1)
  must(signs&&conflict&&zero)
  return [cases,runs,signs,conflict,zero]
 }
 return {solve,spec,toys,fp,ser}
})(hash)
const {assert,equal,fp,ser}=base.core
function pinned(){
 let [a,b]=prev.pinned(),s=read(join(__dirname,'expected.jsonl'),'utf8')
 assert(hash(s)==='5180b54f51f6db627560c496ba182767b58ebfd1e8f16990e10a5e4ce091f337')
 let [pre,score]=s.trimEnd().split('\n').map(l=>JSON.parse(l))
 assert(s===ser(pre)+ser(score))
 const sha=t=>typeof t==='string'&&/^[a-f0-9]{64}$/.test(t)
 assert(pre[0]===fp(a)&&pre[1]===fp(b)&&sha(pre[2]))
 const [n,yes,hist,sig,front,mins]=score,sum=arr=>arr.reduce((x,y)=>x+y,0)
 assert(n===5*5*15&&n===sum(hist)&&yes===n-hist[0]&&hist.length===17&&sha(sig))
 assert(hist.every(x=>Number.isInteger(x)&&x>=0))
 assert(front.length&&mins.length===6&&mins[0]===a[4][2][2]-b[0][2][2])
 for(let i=0;i<6;i++)assert(mins[i]===Math.min(...front.map(row=>row[i])))
 for(let v of front){
  let [c,d,m,f,r,l,w]=v
  assert(c<=d&&d<=m&&m<=f&&m<=r&&l<=d+1&&l<=4&&w>0)
  assert(!front.some(q=>q!==v&&mins.every((_,i)=>q[i]<=v[i])))
 }
 return [pre,score]
}
module.exports={calc,pinned}
if(require.main===module){
 const [x,y]=process.argv.slice(2)
 if(x==='--toys'){
  assert(equal(calc.toys(),[164,3994,906,82,119]))
  console.log('PASS: 164 small cases, 3994 direct cuts.')
 }else{
  const [pre,score]=pinned()
  if(x!=='--aggregates'){
   assert(x&&y,'supply two authorized display files')
   const a=read(x,'utf8'),b=read(y,'utf8'),[p]=base.pinned()
   function prepare(){
    let raw=base.core.parse(a,b),data=base.core.setup(raw)
    assert(equal(p,data.pre))
    let u=prev.engine.prepare(raw,data)
    assert(equal(pre,[fp(u.pre),fp(prev.engine.solve(u)),fp(calc.spec(u,9).choices)]))
    return u
   }
   let u=prepare()
   assert(equal(u,prepare()))
   assert(equal(score,calc.solve(u,12,9)))
  }
  console.log('Pareto rows [C,D,M,F,R,L,patterns]:',score[4])
 }
}
