'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const core=(hash=>{
 const check=(x,s='invalid')=>{if(!x)throw Error(s)},ser=z=>JSON.stringify(z)+'\n',eq=(a,b)=>ser(a)===ser(b),fp=a=>hash(ser(a))
 const seq=n=>Array.from({length:n},(_,i)=>i),one=n=>seq(n).map(x=>x+1),safe=x=>Number.isSafeInteger(x)&&x>=0
 const comb=(n,k)=>{let x=1;for(let j=1;j<=k;j++)x=x*(n+1-j)/j;check(safe(x));return x}
 function cuts(n,b,p){
  let out=[]
  function append(c){
   if(c.length<b){for(let t=(c.at(-1)||0)+1;t<n;t++)append(c.concat(t));return}
   let v=p,d=[]
   for(let i=1;i<=n;i++){
    d.push(v);v=c.includes(i)?1:v%p+1
   }
   if(eq(d.slice(1,p+1),one(p)))out.push([c,d])
  }
  append([]);return out
 }
 // Prefix state (last occupied line, number of unpaired symbols).
 // Values with equal endpoints but distinct previous pairings are added.
 function count(d,p,starts,m){
  const N=d.length,D=N-p+1, star=(r)=>(m>>r)&1
  const out=Array(D-1).fill(0)
  for(let z of (star(p-1)?one(p):[0])){
   let f=Array(N+1).fill(0)
   for(let s of starts)for(let r=0;r<p;r++)if(star(r)){
    let i=s+r,u=r===p-1?z:r+2
    check(i<=N&&(!f[i]||f[i]===u)&&(!(i<=p)||u===i))
    f[i]=u
   }
   let A=new Float64Array((N+1)*D)
   A[(p+1)*D]=1
   for(let j=p+1;j<=N;j++){
    let B=new Float64Array(A.length),S=Array(D).fill(0)
    for(let i=p+1;i<=N;i++){
     for(let k=0;k<j-p;k++){
      const h=i*D+k
      if(!f[j])B[h+1]+=A[h] // external symbol unpaired
      if(!f[j]||d[i-1]===f[j])B[h]+=S[k] // pair to i from any smaller endpoint
      S[k]+=A[h]
     }
    }
    A=B
   }
   for(let i=p+1;i<=N;i++)for(let k=1;k<D;k++)out[k-1]+=A[i*D+k]
  }
  check(out.every(safe));return out
 }
 function valid(d,p,starts,m,H){
   for(let r=0;r<p;r++)if((m>>r)&1){
    let w=starts.map(s=>d[H[s+r-1]-1])
    if(!w[0]||w.some(y=>y!==w[0]))return false
   }
   return true
 }
 function single(d,p,starts,m){
  let S=[]
  for(let r=p+1;r<=d.length;r++){
   const H=one(d.length).map(i=>i<r?i+1:i===r?0:i)
   if(valid(d,p,starts,m,H))S.push(r)
  }
  return S
 }
 function direct(d,p,starts,m){
  let N=d.length,D=Array(N-p).fill(0)
  const H=one(p).map(i=>i+1)
  function push(i,k){
   if(H.length===N){if(valid(d,p,starts,m,H))D[k-1]++;return}
   H.push(0);push(i,k+1);H.pop()
   for(let x=i+1;x<=N;x++){H.push(x);push(x,k);H.pop()}
  }
  push(p+1,0);return D
 }
 function toys(){
  let T=0,P=0,L=0,C=0
  for(let [n,p,starts]of [[7,1,[2,4,6]],[8,2,[2,4,7]],[10,3,[2,5,8]]]){
   for(let b=0;b<=2;b++){
    const B=cuts(n,b,p)
    check(B.length>0);C+=B.length
    for(let [,d]of B){
     for(let m=0;m<2**p;m++){
      let a=count(d,p,starts,m),b=direct(d,p,starts,m)
      check(eq(a,b)&&a[0]===single(d,p,starts,m).length)
      if(m===0)check(eq(a,one(n-p).map(k=>comb(n-p,k)*comb(n-p-1,k-1))))
      T++;P+=a.reduce((t,v)=>t+v,0);L+=a[0]
     }
    }
   }
  }
  return [C,T,P,L]
 }
 function pre(){
  const a=one(21).map(k=>comb(21,k)*comb(20,k-1)),U=a.reduce((t,v)=>t+v,0)
  check(U===comb(41,20)&&safe(300*U))
  const C=seq(3).map(i=>cuts(26,i,5))
  check(eq(C[0][0][0],[])&&eq(C.map(z=>z.length),[1,21,210]))
  for(let row of C.flat())check(eq(count(row[1],5,[2,10,17],0),a))
  return [a,C.map(x=>x.length),C.map(fp)]
 }
 function solve(p){
  check(eq(pre(),p))
  const out=[],sets=[2,10,17],prev=seq(3).map(()=>[])
  for(let m of [1,29,31])for(let b of seq(3)){
   const A=cuts(26,b,5),row=[],Z=[],C=seq(21).fill(0),D=C.slice()
   for(let [i,[c,d]] of A.entries()){
    const v=count(d,5,sets,m),S=single(d,5,sets,m)
    check(v[0]===S.length)
    if(S.length)Z.push([c,S])
    for(let h of seq(21)){
     check(v[h]<=(prev[b][i]||p[0])[h]);C[h]+=v[h];D[h]+=+(v[h]>0)
    }
    prev[b][i]=v;row.push([c,v])
   }
   const k=C.findIndex(x=>x>0)+1
   const z=k?row.filter(r=>r[1][k-1]>0).map(u=>u[0]):[]
   check(C.every(safe)&&D.every(safe)&&Z.length===D[0]&&z.length===(k?D[k-1]:0))
   out.push([m,b,k,fp(row),C,D,z,Z])
  }
  return out
 }
 return {toys,pre,solve,ser}
})(hash)
function check(q){if(!q)throw Error('mismatch')}
function replay(){
 const record=read(join(__dirname,'expected.jsonl'),'utf8')
 check(hash(record)==='5ca56662ad38fcdf0e9bec3dd1b41113ca487c6055e64aa72d045f11fdd7046a')
 const p=core.pre()
 check(record.slice(0,record.indexOf('\n')+1)===core.ser(p))
 const output=core.solve(p)
 check(record===core.ser(p)+core.ser(output))
 return output
}
module.exports={core,replay}
if(require.main===module){
 const x=process.argv[2]
 check(['--toys','--full'].includes(x))
 const t=core.toys()
 check(core.ser(t)==="[73,364,72501,674]\n")
 console.log('PASS: toys', ...t)
 if(x==='--full'){
  const output=replay()
  console.log('PASS: exact record match')
  console.log(core.ser(output).trim())
 }
}
