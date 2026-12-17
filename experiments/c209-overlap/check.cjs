'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const core=(hash=>{
'use strict'
const ok=b=>{if(!b)throw Error('C209 check failed')},seq=n=>Array.from({length:n},(_,i)=>i)
const sum=a=>a.reduce((x,y)=>x+y,0),add=a=>a.reduce((x,y)=>x+y,0n)
const ser=x=>JSON.stringify(x)+'\n',eq=(x,y)=>ser(x)===ser(y)
const order=(a,b)=>{for(let j=0;j<Math.min(a.length,b.length);j++)if(a[j]!==b[j])return a[j]-b[j];return a.length-b.length}
const B=[]
function bin(n){
 if(!B[n]){
  let v=[1n]
  for(let j=1;j<=n;j++)v.push(v[j-1]*BigInt(n-j+1)/BigInt(j))
  B[n]=v
 }
 return B[n]
}
function advance(F,m,t){
 let nr=F[0].length,k=bin(m),H=seq(Math.min(t+1,F.length+1)).map(()=>Array(nr+m).fill(0n))
 for(let y=0;y<F.length;y++){
  let z=H[y],next=H[y+1]
  for(let i=0;i<nr;i++){
   let v=F[y][i];if(!v)continue
   z[i]+=v;z[i+m]+=v
   if(next)for(let j=1;j<m;j++)next[i+j]+=v*k[j]
  }
 }
 return H
}
function weight(F,h,b,t){
 let v=0n,l=bin(h)
 for(let i=0;i<F[0].length;i++){
  if(b-i<0||b-i>h)continue
  let w=0n
  for(let j=0;j<F.length&&j<=t;j++)w+=F[j][i]
  v+=l[b-i]*w
 }
 return v
}
// Enumerate all nondecreasing multiplicity vectors with entries >=2,
// reusing prefix products. Positive exponents above t never contribute.
function walk(m,e,t,fn){
 const path=[]
 function visit(n,remaining,min,F){
  if(n===0){if(remaining===0)fn(path,F);return}
  let start=n===1?remaining:min
  for(let x=start;x*n<=remaining;x++){
   ok(x>=min)
   path.push(x+2)
   visit(n-1,remaining-x,x,advance(F,x+2,t))
   path.pop()
  }
 }
 if(m===0){ok(e===0);fn([],[[1n]])}else visit(m,e,0,[[1n]])
}
function partitions(m,e){
 let a=Array(e+1).fill(0);a[0]=1
 for(let j=1;j<=m;j++)for(let i=j;i<=e;i++)a[i]+=a[i-j]
 return a[e]
}
// Bit b stands for b occurrences belonging to types repeated in B.
// q double singleton shares are fixed first. The identities of the
// m=2 types chosen for those shares do not affect feasibility.
function hitbits(v,q,r,s){
 if(q>v.length||q&&v[q-1]!==2)return 0n
 let h=s+1,n=(r+1)*h,F=Array(n).fill(0n);F[0]=1n
 for(let m of v.slice(q)){
  const G=Array(n).fill(0n)
  for(let u=0;u<n;u++){
   let bits=F[u];if(!bits)continue
   G[u]|=bits|(bits<<BigInt(m))
   if(m>=3&&u+h<n)G[u+h]|=bits|(bits<<BigInt(m-1))
   if(m>=4&&u%h<s)for(let j=2;j<=m-2;j++)G[u+1]|=bits<<BigInt(j)
  }
  F=G
 }
 return F[n-1]
}
function eligible(v,A,B,sa,sb,q,r,s,H){
 ok(H===sa+sb-2*q-r&&sa>=q+r&&sb>=q+r)
 ok(A+B===sum(v)+H)
 ok(A-sa+B-sb===sum(v)-2*q-r)
 return (hitbits(v,q,r,s)&(1n<<BigInt(B-sb)))!==0n
}
function tests(){
 let mc=0,sub=0,coeff=0,hbits=0,branches=0
 for(let n=1;n<=10;n++)for(let j=0;j<=n;j++){
  let M=n-j
  for(let r=0;r<=Math.floor(M/2);r++){
   if(!r&&M)continue
   let e=M-2*r,ct=0,previous=null
   walk(r,e,r,(v,F)=>{
    if(previous)ok(order(previous,v)<0);previous=v.slice();ct++;mc++
    let C=seq(n+1).map(()=>seq(r+1).map(()=>0n))
    let D=new Map()
    for(let mask=0;mask<2**n;mask++){
     let pos=0,q=0,r1=0,s=0,sb=0,b=0
     for(let m of v.concat(Array(j).fill(1))){
      let k=0;for(let i=0;i<m;i++)k+=mask>>pos++&1
      b+=k;if(k===1)sb++
      if(k&&k!==m){
       if(m===2)q++
       else if(k===1||m-k===1)r1++
       else s++
      }
     }
     C[b][q+r1+s]++;sub++
     let a=[q,r1,s].join(',')
     D.set(a,(D.get(a)||0n)|(1n<<BigInt(b-sb)))
    }
    for(let b=0;b<=n;b++){
     ok(add(C[b])===bin(n)[b])
     for(let t=0;t<=r;t++){
      ok(weight(F,j,b,t)===add(C[b].slice(0,t+1)));coeff++
     }
    }
    for(let q=0;q<=r;q++)for(let p=0;p+q<=r;p++)for(let s=0;s+p+q<=r;s++){
     ok((D.get([q,p,s].join(','))||0n)===hitbits(v,q,p,s));hbits++
    }
   })
   ok(ct===partitions(r,e))
  }
 }
 // Check append features from every abstract binary assignment on
 // two labels, plus one unseen type as a possible appended B token.
 for(let a of [0,1,2])for(let b of [0,1,2]){
  function old(x,y){return [Number(x+y>0),Number(x+y===1),Number(x>0&&y>0)]}
  let diff=old(a,b+1).map((v,i)=>v-old(a,b)[i])
  let expect=!a&&!b?[1,1,0]:b?(a+b===1?[0,-1,0]:[0,0,0]):[0,-Number(a===1),1]
  ok(eq(diff,expect));branches++
 }
 return [mc,sub,coeff,hbits,branches]
}
function run(raw){
 ok(hash(raw)==='88978dbf11584c6971ca18176a1c787d0172d348758a0e6d5d81403de3681f9d')
 let [A,newB,B,N,U,t,sa,sb,q,r,H]=JSON.parse(raw.trim().split('\n')[2])
 ok(A+B===N&&newB===B+1&&sa+sb-2*q-r===H)
 let scenarios=[[N,U,H,t],[N+1,U+1,H+1,t],[N+1,U,H,t],[N+1,U,H-1,t],[N+1,U,H-1,t+1],[N+1,U,H,t+1],[N,U,H,t]]
 let work=new Map()
 const buf=scenarios.map(([n,u,h,k],i)=>{
  let m=u-h,e=n-h-2*m,den=bin(n)[n-A],ct=0
  let low=den+1n,high=-1n,lo=[],hi=[]
  function accept(v,F){
   if(i===6&&!eligible(v,A,B,sa,sb,q,r,t-q-r,H))return
   let w=weight(F,h,n-A,k)
   ok(w>=0n&&w<=den&&v.length===m&&sum(v)+h===n);ct++
   if(w<low){low=w;lo=[]}
   if(w===low)lo.push(v.slice())
   if(w>high){high=w;hi=[]}
   if(w===high)hi.push(v.slice())
  }
  let key=m+','+e
  if(!work.has(key))work.set(key,{m,e,lim:k,jobs:[]})
  let g=work.get(key);g.jobs.push(accept);g.lim=Math.max(g.lim,k)
  return ()=>{
   ok(ct>0&&(i===6||ct===partitions(m,e)))
   function extreme(n,arr){return [String(n),Number(n*1000000000000n/den),arr.length,hash(ser(arr.sort(order)))]}
   return [n,u,h,k,Number(i===6),ct,String(den),extreme(low,lo),extreme(high,hi)]
  }
 })
 for(let g of work.values()){
  let ct=0
  walk(g.m,g.e,g.lim,(v,F)=>{
   for(let fn of g.jobs)fn(v,F)
   ct++
  })
  ok(ct===partitions(g.m,g.e))
 }
 let z=buf.map(f=>f())
 ok(z[6][5]<=z[0][5])
 ok(BigInt(z[6][7][0])>=BigInt(z[0][7][0])&&BigInt(z[6][8][0])<=BigInt(z[0][8][0]))
 return ser(z)
}

// C211 distinguished B addition. Reduce to the C209 feasibility engine
// after removing the whole type to which the occurrence is appended.
const deltaB=[1,0,-1,-1,1,1]
function shared(a,b){
 if(!a||!b)return [0,0,0]
 if(a===1&&b===1)return [1,0,0]
 return a===1||b===1?[0,1,0]:[0,0,1]
}
function cat(a,b){return b>=2?1:b===1?a?2:3:a>=2?5:a===1?4:0}
function owner(v,i,q,r,s){
 let m=v[i],rem=v.slice();rem.splice(i,1)
 let answer=[0n,0n,0n,0n,0n,0n],cache=new Map()
 for(let b=0;b<=m;b++){
  let a=m-b,c=cat(a,b),[x,y,z]=shared(a,b)
  if(x>q||y>r||z>s)continue
  let key=x+2*y+4*z
  if(!cache.has(key))cache.set(key,hitbits(rem,q-x,r-y,s-z))
  answer[c]|=cache.get(key)<<BigInt(b>=2?b:0)
 }
 return answer
}
function newtoys(){
 let spectra=0,assign=0,owners=0,accepted=0,empty=0,delta=0
 for(let a=0;a<=5;a++)for(let b=0;b<=5;b++){
  let s=Number(b+1===1)-Number(b===1)
  ok(s===deltaB[cat(a,b)]);delta++
 }
 for(let n=2;n<=10;n++)for(let m=1;2*m<=n;m++)walk(m,n-2*m,0,v=>{
  spectra++
  let T=new Map()
  for(let mask=0;mask<2**n;mask++){
   let p=0,u=[0,0,0],bs=0,C=[]
   for(let d of v){
    let b=0;for(let j=0;j<d;j++)b+=mask>>p++&1
    let a=d-b
    if(b>1)bs+=b
    if(b&&a)u[(a===1&&b===1)?0:Math.min(a,b)===1?1:2]++
    C.push(b===0?5:b===1?2:1)
   }
   for(let i=0;i<v.length;i++){
    let k=String(u.concat(i,C[i]))
    T.set(k,(T.get(k)||0n)|(1n<<BigInt(bs)))
   }
   assign++
  }
  for(let q=0;q<=m;q++)for(let r=0;r+q<=m;r++)for(let s=0;s+r+q<=m;s++){
   for(let i=0;i<v.length;i++){
    let ans=owner(v,i,q,r,s)
    for(let c of [1,2,5]){
     let o=T.get(String([q,r,s,i,c]))||0n
     ok(ans[c]===o);owners++
     if(o)accepted++;else empty++
    }
   }
  }
 })
 ok(accepted>0&&empty>0)
 return [spectra,assign,owners,accepted,empty,delta]
}
function measure(raw,old){
 ok(hash(raw)==='88978dbf11584c6971ca18176a1c787d0172d348758a0e6d5d81403de3681f9d')
 ok(hash(old)==='aa7414cf3a6608f5427b71aeb06eea895b4f196db80635d4fa73a1b5fdc387ba')
 const rows=JSON.parse(old),[A,Y,B,N,U,t,sa,sb,q,r,H]=JSON.parse(raw.trim().split('\n')[2])
 const m=U-H,e=N-H-2*m,s=t-q-r,bit=1n<<BigInt(B-sb)
 ok(sa>q+r&&sb>q+r&&N===A+B&&Y===B+1)
 const ids=[1,2,2,3,4,5],den=bin(A+Y)[Y]
 const R=ids.map((i,c)=>{
  let [n,u,h,k]=rows[i]
  ok(n===A+Y)
  return {i,c,n,u,h,k,old:0,pairs:0,spectra:new Set(),hits:0,min:den+1n,max:-1n,lo:[],hi:[]}
 })
 let oldct=0
 walk(m,e,0,v=>{
  if(!eligible(v,A,B,sa,sb,q,r,s,H))return
  oldct++
  let found=new Set(),pairs=new Set()
  function push(c,w){
   w.sort((a,b)=>a-b)
   let p=R[c],k=ser(w)
   ok(w.length===p.u-p.h&&sum(w)===p.n-p.h)
   ok(!pairs.has(c+k));pairs.add(c+k)
   p.spectra.add(k);p.pairs++;found.add(c)
  }
  push(0,v.slice());push(3,v.concat(2));push(4,v.concat(2))
  for(let j=0;j<m;j++){
   if(j&&v[j]===v[j-1])continue
   let z=owner(v,j,q,r,s)
   for(let c of [1,2,5])if(z[c]&bit){
    let w=v.slice();w[j]++;push(c,w)
   }
  }
  for(let c of found)R[c].old++
 })
 ok(oldct===rows[6][5])
 let job=new Map()
 for(let p of R){
  let m=p.u-p.h,e=p.n-p.h-2*m,key=m+','+e
  if(!job.has(key))job.set(key,{m,e,t:p.k,states:[]})
  let g=job.get(key);g.t=Math.max(g.t,p.k);g.states.push(p)
 }
 for(let {m,e,t,states} of job.values())walk(m,e,t,(v,F)=>{
  let key=ser(v)
  for(let p of states){
   if(!p.spectra.has(key))continue
   let w=weight(F,p.h,Y,p.k)
   p.hits++
   if(w<p.min){p.min=w;p.lo=[]}
   if(w===p.min)p.lo.push(v.slice())
   if(w>p.max){p.max=w;p.hi=[]}
   if(w===p.max)p.hi.push(v.slice())
  }
 })
 function extreme(n,arr){return [String(n),Number(n*1000000000000n/den),arr.length,hash(ser(arr.sort(order)))]}
 return ser(R.map(p=>{
  let w=rows[p.i]
  ok(p.hits===p.spectra.size&&p.hits>0&&p.hits<=w[5]&&p.pairs>=p.hits)
  ok(BigInt(w[6])===den&&p.min>=BigInt(w[7][0])&&p.max<=BigInt(w[8][0]))
  let spectra=Array.from(p.spectra,x=>JSON.parse(x)).sort(order)
  return [p.c,p.u,p.h,p.k,sb+deltaB[p.c],p.old,p.pairs,p.hits,hash(ser(spectra)),String(den),extreme(p.min,p.lo),extreme(p.max,p.hi)]
 }))
}
return {replay:run,oldtests:tests,run:measure,tests:newtoys}

})(hash)
const check=x=>{if(!x)throw Error('C209/211 mismatch')}
const mode=process.argv[2]
check(['--toys','--full'].includes(mode))
check(JSON.stringify([core.oldtests(),core.tests()])==='[[138,66962,3656,1491,9],[41,19052,5568,1231,4337,36]]')
if(mode==='--full'){
 const source=raw(['..','c202-labels','expected.jsonl'])
 const older=core.replay(source)
 const out=older+core.run(source,older)
 check(hash(out)==='5397c24c42ae8c7a4e0de68cef88ce7dc95ff9e8bcea9cb625b26f6f54101c6c'&&raw(['expected.jsonl'])===out)
}
console.log('C209/211: checks passed',mode)
