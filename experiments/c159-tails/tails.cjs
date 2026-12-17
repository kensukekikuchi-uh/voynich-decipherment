'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const dep=join(__dirname,'../c151-marginals/marginals.cjs')
if(hash(read(dep,'utf8'))!=='cff3f0ac974c695cdb9a9414de3fe3be6c440aba8add6e1cc54826d10bc2ee3c')throw Error('prior code digest')
const base=require(dep)
const second=join(__dirname,'../c157-joint/joint.cjs')
if(hash(read(second,'utf8'))!=='67a83d751c363ebaf226332cc963efac19851ca3f5af6b73575ffee7e658236f')throw Error('prior code digest')
const pair=require(second), dist=(hash=>{
 const assert=(x,m='check')=>{if(!x)throw Error(m)}
 const ser=x=>JSON.stringify(x)+'\n',fp=x=>hash(ser(x))
 const range=n=>Array.from({length:n},(_,i)=>i),z=n=>Array(n).fill(0n),sum=v=>v.reduce((a,b)=>a+b,0n)
 function bit(a,b){
   if(b===0n)return -1
   assert(a>=b&&b>0n)
   return (a/b).toString(2).length-1
 }
 function bin(n,r){
  if(n<r)return 0n
  let a=1n;for(let i=1;i<=r;i++)a=a*BigInt(n-i+1)/BigInt(i)
  return a
 }
 function summary(t,Q){
   let P=Q.slice(),s=Math.log2(P.length)
   let H=z(s+1),B=z(s+1),A=z(s+1)
   for(let i=1;i<P.length;i*=2)for(let m=0;m<P.length;m++)if(!(m&i))P[m]-=P[m|i]
   function size(m){return m?1+size(m&(m-1)):0}
   for(let [m,p]of P.entries()){
    assert(p>=0n)
    let k=size(m);H[k]+=p;B[k]+=Q[m]
   }
   for(let i=s;i>=0;i--){
    A[i]=sum(H.slice(i))
    assert(B[i]===sum(H.map((h,j)=>bin(j,i)*h)))
   }
   assert(A[0]===Q[0]&&Q[0]>0n)
   let k=H.findLastIndex(h=>h>0n),en=Q.filter((q,m)=>q>0n&&size(m)===k).length
   return [t,fp(Q.map(String)),fp(P.map(String)),Q.filter(x=>x).length,P.filter(x=>x).length,k,en,H.map(String),A.map(String),B.map(String),A.map(v=>bit(A[0],v))]
 }
 // Gaps as vertices; forced equalities are edges, including possible parallel edges.
 function masses({I,v,slots,na},W,t){
   const ids=new Map(),length=[]
   function id(s){
    if(!ids.has(s)){ids.set(s,ids.size);length.push(s.length)}
    return ids.get(s)
   }
   const iv=I.map(r=>r.map(k=>slots.indexOf(k)))
   const G=I.map((r,g)=>{
    let m=r.length,n=v[g].length
    let seg=range(n).map(i=>range(Math.min(W,n-i)).map(k=>id(v[g].slice(i,i+1+k))))
    return {m,n,seg}
   })
   let edges=slots.map((_,k)=>{
     let q=iv.flatMap((r,i)=>r.includes(k)?[i]:[])
     assert(q.length===2&&q[0]<na&&q[1]>=na)
     return q
   })
   function support(k,g){
     let i=iv[g].indexOf(k),{m,n,seg}=G[g],s=new Set()
     for(let a=i;a<n&&a<=W*i;a++)for(let j of seg[a]){
       let r=n-a-length[j]
       if(length[j]>=t&&m-1-i<=r&&r<=(m-1-i)*W)s.add(j)
     }
     return s
   }
   const dom=edges.map(([a,b],k)=>{
     let x=support(k,a),y=support(k,b)
     return [...x].filter(j=>y.has(j))
   })
   const broad=length.map(()=>1n)
   const obs=length.map(n=>BigInt(+(n>=t)))
   const pin=j=>{let a=z(length.length);a[j]=1n;return a}
   // Unconstrained words have weight 1. A contracted child sends its count for each spelling.
   function evalgap(g,want,weights){
     let {n,m,seg}=G[g],r=iv[g]
     let a=z(n+1);a[0]=1n
     function check(i){return r[i]<0?broad:weights[r[i]]||broad}
     let stop=want<0?m:r.indexOf(want)
     for(let i=0;i<stop;i++){
       let b=z(n+1),weights=check(i)
       for(let j=i;j<n;j++)if(a[j])for(let k of seg[j]){
         let c=weights[k]
         if(c)b[j+length[k]]+=c*a[j]
       }
       a=b
     }
     if(want<0)return a[n]
     let b=z(n+1);b[n]=1n
     for(let i=m-1;i>stop;i--){
       let c=z(n+1),weights=check(i)
       for(let j=i;j<n;j++)for(let k of seg[j]){
         let f=weights[k]
         if(f&&b[j+length[k]])c[j]+=f*b[j+length[k]]
       }
       b=c
     }
     let out=z(length.length)
     for(let j=stop;j<n;j++)if(a[j])for(let k of seg[j])if(obs[k]&&b[j+length[k]])out[k]+=a[j]*b[j+length[k]]
     return out
   }
   const tops=I.map((_,g)=>evalgap(g,-1,[]))
   const sub=new Map()
   function connected(mask){
    if(sub.has(mask))return sub.get(mask)
    let es=range(slots.length).filter(k=>mask>>k&1),live=[...new Set(es.flatMap(k=>edges[k]))]
    function count(gs,keys,weights){
     if(!keys.length){
       let prod=1n
       for(let g of gs){prod*=evalgap(g,-1,weights);if(prod===0n)break}
       return prod
     }
     for(let g of gs){
       let inc=keys.filter(k=>edges[k].includes(g))
       if(!inc.length){
         let part=evalgap(g,-1,weights)
         return part&&part*count(gs.filter(i=>g!==i),keys,weights)
       }
       if(inc.length===1){
         let k=inc[0],w=weights.slice();w[k]=evalgap(g,k,w)
         if(!dom[k].some(j=>w[k][j]))return 0n
         return count(gs.filter(i=>g!==i),keys.filter(i=>i!==k),w)
       }
     }
     // Cycles: condition on a spelling of the narrowest remaining edge; each spelling once.
     let k=keys.reduce((a,b)=>dom[a].length<=dom[b].length?a:b),left=keys.filter(i=>i!==k),r=0n
     for(let j of dom[k]){
       let w=weights.slice();w[k]=pin(j)
       r+=count(gs,left,w)
     }
     return r
    }
    let score=count(live,es,[])
    sub.set(mask,score)
    return score
   }
   function one(mask){
    let free=new Set(range(I.length)),x=1n
    while(mask&&x){
      let low=mask&-mask,comp=low,seen=new Set(edges[31-Math.clz32(low)])
      let prev
      do{
       prev=comp
       for(let k=0;k<edges.length;k++)if((mask>>k&1)&&edges[k].some(i=>seen.has(i))){
          comp|=1<<k;for(let h of edges[k])seen.add(h)
       }
      }while(prev!==comp)
      mask^=comp
      for(let i of seen)free.delete(i)
      x*=connected(comp)
    }
    for(let g of free)x*=tops[g]
    return x
   }
   return range(1<<slots.length).map(one)
 }
 function solve(u,W){
   let a=masses(u,W,1),b=masses(u,W,3)
   assert(a[0]===b[0]&&a.every((v,i)=>v>=b[i]))
   let x=summary(1,a),y=summary(3,b)
   assert(x[8].every((v,i)=>BigInt(v)>=BigInt(y[8][i])))
   return [x,y]
 }
 function toys(){
   let total=0,cases=0
   for(let W of [2,3,4])for(let f of [0,1,2,3])for(let s of ['aaaaaa','abcabc','abcaba','aabbaabb']){
     let slots=[0,1,2,3]
     let [I,v,na]=[
       [[[0,1],[2,3],[0,2],[3,1]],['aba','aaa',s.slice(0,4),'aaaa'],2],
       [[[0,1,2,3],[1,3,0,2]],[s,'aaaaba'],1],
       [[[0,1],[2,3],[1,0],[3,2]],[s.slice(0,3),'aba','baa','aaaa'],2],
       [[[0,4,1],[2],[3,5],[0],[1,2],[3]],['aaaab',s.slice(0,2),'aba','ab','aba','a'],3]
     ][f]
     let u={I,v,slots,na},chosen=[[],[]],P=[z(16),z(16)]
     function walk(g,i,a){
       if(g===I.length){
        for(let t of [1,3]){
          let mask=0
          for(let k of slots)if(chosen[0][k]===chosen[1][k]&&chosen[0][k].length>=t)mask|=1<<k
          P[t>>1][mask]++
        }
        ++total;return
       }
       if(i===I[g].length){if(a===v[g].length)walk(g+1,0,0);return}
       for(let j=a+1;j<=Math.min(v[g].length,a+W);j++){
         chosen[+(g>=na)][I[g][i]]=v[g].slice(a,j)
         walk(g,i+1,j)
       }
     }
     walk(0,0,0)
     for(let [j,t] of [1,3].entries()){
      let Q=masses(u,W,t)
      for(let m=0;m<Q.length;m++)assert(Q[m]===sum(P[j].filter((q,i)=>(i&m)===m)))
      if(Q[0])assert(fp(P[j].map(String))===summary(t,Q)[2])
     }
     cases++
   }
   assert(bit(16n,4n)===2&&bit(15n,4n)===1&&bit(1n,0n)===-1&&bit(1n<<180n,1n)===180)
   return [cases,total]
 }
 return {solve,toys}
})(hash)
const digest='43a3d710ec777b3a935425960b228591311df1eab8feb78ca14a2812c045e65f'

const {assert,equal,fp,ser}=base.core
function audit(z,s,r){
 assert(z.length===2)
 for(let [ix,[t,h,j,n,p,m,a,H,A,B,L]]of z.entries()){
   assert(t===2*ix+1&&[h,j].every(x=>/^[a-f0-9]{64}$/.test(x)))
   assert(0<p&&p<=n&&n<=256&&0<=m&&m<=8&&1<=a&&a<=p)
   assert([H,A,B,L].every(x=>x.length===9))
   assert(A[0]===s[0][2]&&B[1]===s[0][3][t-1][1]&&B[2]===r[ix][5][0])
   for(let i=0;i<=8;i++){
     const x=BigInt(A[i]),y=BigInt(B[i]),w=BigInt(A[0])
     assert(x===BigInt(H[i])+BigInt(A[i+1]||0)&&BigInt(H[i])>=0n)
     assert((x>0n)===(i<=m)&&x<=BigInt(z[0][8][i]))
     let sum=0n,c=1n
     for(let k=i;k<=8;k++){
      sum+=c*BigInt(H[k])
      c=c*BigInt(k+1)/BigInt(k+1-i)
     }
     assert(sum===y)
     if(x===0n)assert(L[i]===-1)
     else{
       let k=BigInt(L[i]);assert(k>=0n&&(x<<k)<=w&&(x<<(k+1n))>w)
     }
   }
 }
}
function pinned(){
 const [p,s]=base.pinned(),[u,r]=pair.pinned()
 let all=read(join(__dirname,'expected.jsonl'),'utf8')
 assert(hash(all)===digest)
 let [pre,z]=all.trimEnd().split('\n').map(t=>JSON.parse(t))
 assert(all===ser(pre)+ser(z)&&equal(pre,[...u,fp(r)])&&equal(u,[fp(p),fp(s[0])]))
 audit(z,s,r);return [pre,z]
}
module.exports={dist,pinned}
if(require.main===module){
 const [x,y]=process.argv.slice(2)
 if(x==='--toys'){assert(equal(dist.toys(),[48,1982]));console.log('48 test layouts and 1982 cuts passed.')}
 else{
   let [p,z]=pinned()
   if(x!=='--aggregates'){
    assert(x&&y,'supply two authorized display files')
    let setup=()=>base.core.setup(base.core.parse(read(x,'utf8'),read(y,'utf8')))
    let u=setup()
    let old=()=>[fp(u.pre),fp(base.core.score(u)[0]),fp(pair.joint.run(u))]
    assert(equal(old(),p)&&equal(u,setup())&&equal(old(),p))
    assert(equal(z,dist.solve(u,12)))
   }
   console.log('Maximal simultaneous matches by threshold:',z.map(x=>[x[0],x[5]]))
 }
}
