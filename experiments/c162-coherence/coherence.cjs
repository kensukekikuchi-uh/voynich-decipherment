'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const dep=join(__dirname,'../c151-marginals/marginals.cjs')
if(hash(read(dep,'utf8'))!=='cff3f0ac974c695cdb9a9414de3fe3be6c440aba8add6e1cc54826d10bc2ee3c')throw Error('prior code digest')
const base=require(dep)
const engine=(hash=>{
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
 function meta(A){
  let c=frequency(A).filter(Boolean),r=range(Math.max(0,...c)).map(i=>[i+1,c.filter(k=>k===i+1).length]).filter(p=>p[1])
  return [A.flat().length,c.length,c.filter(i=>i>1).length,A.flat().length-c.length,r]
 }
 function prepare(raw,old){
  let d=new Map(),I=raw.h.split('主').concat(raw.H.split(/[主令气]/)).map(s=>[...s].map(x=>{
   if(!d.has(x))d.set(x,d.size)
   return d.get(x)
  }))
  let v=old.v
  let a=I.slice(0,9),b=I.slice(9)
  let pre=[fp(old.pre),fp(I),I.map(x=>x.length),v.map(x=>x.length),[meta(a),meta(b),meta(I)]]
  must(I.length===15&&v.length===15&&I.flat().length===103&&I.every((x,g)=>x.length<=v[g].length&&v[g].length<=12*x.length))
  return {I,v,pre}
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
 function answer(vals,n,solo,counts){
  let r=vals.map(s=>range(n).filter(i=>has(s,i)))
  let freq=r.map(x=>x.map(i=>counts[i]-1).reduce(plus,0))
  must(r.length&&r.every(u=>u.length===r[0].length))
  return [n,solo,r[0].length,vals.length,fp(vals.slice().sort(asc)),new Set(r.flat()).size,r[0].filter(i=>r.every(v=>v.includes(i))).length,Math.min(...freq),Math.max(...freq)]
 }
 function exact(I,v,W,t,only=null){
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
  const solo=all.filter(a=>allowed([a]))
  let best=-1,out=[],seen=new Set()
  // Search downward from all individually possible types.
  // Any infeasible subset F forces a deletion in F; shrinking F is only an efficiency aid.
  function descend(S){
   if(S.length<best||seen.has(mask(S)))return
   seen.add(mask(S))
   if(allowed(S)){
    if(best<S.length){best=S.length;out=[]}
    out.push(mask(S));return
   }
   if(S.length<=best)return
   let core=S.slice()
   for(let i of S){
    let less=core.filter(j=>j!==i)
    if(!allowed(less))core=less
   }
   for(let i of core)descend(S.filter(x=>x!==i))
  }
  descend(solo)
  return answer(out,ids.length,solo.length,ids.map(i=>cnt[i]))
 }
 function solve(u){
  const I=u.I,v=u.v,A=I.slice(0,9),B=I.slice(9),a=frequency(A),b=frequency(B)
  let cross=range(a.length).filter(i=>a[i]===1&&b[i]===1)
  must(cross.length===8)
  return [1,3].map(t=>[exact(A,v.slice(0,9),12,t),exact(B,v.slice(9),12,t),exact(I,v,12,t),exact(I,v,12,t,cross)])
 }
 function toys(){
  let cases=0,partitions=0,windows=0
  function check(I,v,W,t,only=null){
   const cnt=frequency(I)
   let labels=range(cnt.length).filter(i=>cnt[i]>=2&&(!only||only.includes(i)))
   let best=-1,found=new Set(),any=new Set(),cuts=[]
   function brute(g,p,k){
    if(g===I.length){
     partitions++
     let S=[]
     for(let [a,x]of labels.entries()){
      let values=cuts.filter(([j])=>j===x).map(v=>v[1])
      if(values[0].length>=t&&values.every(w=>w===values[0])){S.push(a);any.add(a)}
     }
     if(S.length>best){best=S.length;found.clear()}
     if(S.length===best)found.add(mask(S))
     return
    }
    if(p===I[g].length){if(k===v[g].length)brute(g+1,0,0);return}
    for(let n=1;n<=W&&n+k<=v[g].length;n++){
      cuts.push([I[g][p],v[g].slice(k,k+n)])
      brute(g,p+1,k+n);cuts.pop()
    }
   }
   brute(0,0,0)
   let actual=exact(I,v,W,t,only)
   must(eq(actual,answer([...found],labels.length,any.size,labels.map(i=>cnt[i]))),'full enumeration')
   cases++
  }
  for(let t of [1,2,3]){
    check([[1,1,1]],['aaa'],3,t)
    check([[0,1,1,0]],['abaab'],2,t)
    check([[0,1,0,1]],['aaaa'],4,t)
    check([[0],[1],[2]],['x','z','y'],1,t)
    check([[0,1],[1,0],[0,1]],['abc','abc','abc'],2,t)
    check([[0,1],[1,0],[0,1]],['abc','abc','abc'],2,t,[0])
    check([[0,0,0,1,1],[0,1,0]],['abaaababa','ababa'],3,t)
    check([[0,0],[0],[0]],['abcabc','abc','abc'],3,t)
  }
  must(eq(exact([[0,1],[1,0]],['aba','aba'],2,1).slice(0,4),[2,2,1,2]))
  for(let seed=0;seed<400;seed++){
   let z=seed+19,rand=n=>{z=(Math.imul(z,1664525)+1013904223)>>>0;return (z>>>8)%n}
   let W=2+rand(2),t=1+rand(3)
   let I=range(1+rand(3)).map(()=>range(1+rand(4)).map(()=>rand(6)))
   let v=I.map(g=>range(g.length+rand((W-1)*g.length+1)).map(()=>'ab'[rand(2)]).join(''))
   check(I,v,W,t)
  }
  for(let W=1;W<=13;W++)for(let c=0;c<=12;c++)for(let b of [false,true]){
    let target=0n
    for(let x of [1,6,58,73])for(let k=c;k<=c*W;k++){
      let j=b?x-k:x+k;if(j>=0&&j<80)target|=bit(j)
    }
    must(target===free(bit(1)|bit(6)|bit(58)|bit(73),c,W,79,b));windows++
  }
  return [cases,partitions,windows]
 }
 return {prepare,solve,toys,ser,eq,fp,exact}
})(hash)
const {assert,equal,fp,ser}=base.core
function pinned(){
 const [p]=base.pinned()
 const s=read(join(__dirname,'expected.jsonl'),'utf8')
 assert(hash(s)==='b77adcf7202a3a9677fcdd25325e665634608da17e57a4989374a801247b1d4b')
 let [pre,score]=s.trimEnd().split('\n').map(l=>JSON.parse(l))
 assert(s===ser(pre)+ser(score))
 let [k,h,a,b,sets]=pre
 assert(k===fp(p)&&/^[a-f0-9]{64}$/.test(h))
 assert(a.length===15&&b.length===15&&a.every((n,j)=>n<=b[j]&&b[j]<=12*n))
 let sum=u=>u.reduce((x,y)=>x+y,0)
 assert(sum(a)===103&&sum(a.slice(0,9))===64&&sum(a.slice(9))===39)
 for(let [j,[n,d,r,x,H]]of sets.entries()){
  assert(n===[64,39,103][j]&&d+x===n)
  assert(n===sum(H.map(([x,y])=>x*y))&&d===sum(H.map(v=>v[1])))
  assert(r===sum(H.filter(v=>v[0]>1).map(v=>v[1])))
 }
 assert(score.length===2)
 for(let [t,S]of score.entries()){
  assert(S.length===4)
  for(let [i,[n,u,m,z,sha,w,c,lo,hi]]of S.entries()){
   assert(n===(i===3?8:sets[i][2])&&m<=u&&u<=n&&z>0)
   assert(c<=m&&m<=w&&w<=u&&lo>=m&&lo<=hi)
   assert(hi<=(i===3?8:sets[i][3]))
   assert(m<=score[0][i][2]&&u<=score[0][i][1])
   assert(/^[a-f0-9]{64}$/.test(sha))
   if(i===3)assert(m===[7,5][t]&&z===2)
  }
 }
 return [pre,score]
}
module.exports={engine,pinned}
if(require.main===module){
 const [x,y]=process.argv.slice(2)
 if(x==='--toys'){
  assert(equal(engine.toys(),[424,10368,338]))
  console.log('PASS: 424 small cases, 10368 partitions, 338 interval checks.')
 }else{
  let [pre,score]=pinned()
  if(x!=='--aggregates'){
   assert(x&&y,'supply two authorized display files')
   const a=read(x,'utf8'),b=read(y,'utf8')
   function data(){
    let raw=base.core.parse(a,b)
    return engine.prepare(raw,base.core.setup(raw))
   }
   let u=data()
   assert(equal(pre,u.pre)&&equal(u,data()))
   assert(equal(engine.solve(u),score))
  }
  console.log('Maximum type counts by minimum chosen length:',score.map(v=>v.map(r=>r[2])))
 }
}
