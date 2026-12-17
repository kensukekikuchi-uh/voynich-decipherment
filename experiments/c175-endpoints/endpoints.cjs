'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const core=(hash=>{
 const ok=(p,t='check')=>{if(!p)throw Error(t)}
 const r=n=>Array.from({length:n},(_,i)=>i),sum=a=>a.reduce((u,v)=>u+v,0)
 const ser=x=>JSON.stringify(x)+'\n',eq=(a,b)=>ser(a)===ser(b),fp=x=>hash(ser(x))
 const rnd=x=>Math.round(1e8*x),z=()=>[[0,0],[0,0],[0,0]]
 const g=x=>x===0?0:x*Math.log2(x)
 function entropy(q){let n=sum(q);return n?(g(n)-sum(q.map(g)))/n:0}
 function info(T){
  let p=T.map(sum),q=[0,1].map(j=>sum(T.map(t=>t[j]))),n=sum(p)
  let h=entropy(q),w=sum(T.map((t,i)=>p[i]*entropy(t)))/n
  let v=0
  T.forEach((t,i)=>t.forEach((m,j)=>{if(m)v+=m/n*Math.log2(n*m/(p[i]*q[j]))}))
  ok(Math.abs(v-h+w)<1e-11)
  return [h,w,v]
 }
 function cap(n,k,t){
  let m=k-1,a=Math.floor(t/m),b=t%m
  return (g(n)-g(n-t)-b*g(a+1)-(m-b)*g(a))/n
 }
 function bounds(arg){
  let [n,m,k,[mi,ratio,d]]=arg,n0=n-m
  let get=(i,h)=>i*(1-1/h)
  let b0=get((mi-.5)/1000,(ratio-.5)/10),b1=get((mi+.5)/1000,(ratio+.5)/10)
  let d0=(d-.5)/10000,d1=(d+.5)/10000
  let a0=d0-b1,a1=d1-b0
  let t=r(m+1).find(j=>cap(n0,k,j)>=a0)
  ok(t>0&&t<=m)
  let corners=[]
  for(let i of [mi-.5,mi+.5])for(let h of [ratio-.5,ratio+.5])for(let j of [d-.5,d+.5]){
   let B=i/1000-i/100/h,A=j/10000-B
   corners.push([B,A,A*10000/j])
  }
  let x=[b0,b1,a0,a1,a0/d0,a1/d1].map(rnd)
  let y=[0,1,2].flatMap(i=>[Math.min,Math.max].map(f=>rnd(f(...corners.map(v=>v[i])))))
  ok(eq(x,y))
  return [x,[t,rnd(cap(n0,k,t-1)),rnd(cap(n0,k,t))]]
 }
 function checked(N,A,B){
   let both=N.map((n,i)=>Math.floor((2*A[i]*B[i]+n)/(2*n)))
   let M=sum(N),L=sum(N.map((v,i)=>(i+4)*v)),F=sum(B),R=sum(A),U=N[0]
   let f=()=>[[L-M-U,0],[M-F,F],[U,0]]
   let q=()=>[[L-M-U-(R-A[0]),R-A[0]],[M,0],[U-A[0],A[0]]]
   let t=rev=>rev?[[L-3*M,0],[M,0],[0,0]]:[[L-2*M-U,0],[0,0],[U,0]]
   let all=[]
   for(let j=0;j<4;j++){
    let rev=!!(j%2),omit=j>=2
    let observed=z(),given=new Map()
    N.forEach((n,i)=>{
     let u=both[i],v=A[i]-u,w=B[i]-u
     let length=5+i
     for(let k=0;k<n;k++){
      const s=r(length).map(p=>[p===0?+(k<u+v):p===length-1?+(k<u||k>=u+v&&k<u+v+w):0,
       p===length-2?1:(p===1&&length===5)?2:0])
      if(rev)s.reverse()
      let band=+omit
      for(let p=band;p<length-1-band;p++){
       let [a,b]=[s[p][1],s[p+1][0]]
       observed[a][b]++
       let h=length*10+p
       if(!given.has(h))given.set(h,z())
       given.get(h)[a][b]++
      }
     }
    })
    let alt=omit?t(rev):rev?q():f()
    ok(eq(observed,alt),'independent tally')
    for(let m of given.values()){
      ok(m.filter(v=>sum(v)>0).length===1&&Math.abs(info(m)[2])<1e-11)
    }
    all.push([observed,...info(observed),0])
   }
   return {both,all}
 }
 function pre(){return [37016,5820,131,[230,45,2431],[733,2258,2829],[406,1250,1566],[329,1015,1271]]}
 function solve(p){
  const [n,m,k,meta,N,P,Q]=p
  ok(n===sum(N.map((v,i)=>v*(i+5)))&&m===sum(N))
  const {both,all}=checked(N,P,Q)
  let [F,R,Fi,Ri]=all
  let g=F[3]/R[3],D=R[2]-F[2],A=R[1]-F[1],B=F[3]-R[3]
  ok(Math.abs(D-A-B)<1e-10)
  let test=[Math.round(F[3]*1000),Math.round(10*g),Math.round(1e4*D)]
  return [...bounds(p),both,all.map(([T,...x])=>[T,...x.map(rnd)]),[g,-D,A,B,D,A/D,Fi[2]-Ri[2]].map(rnd),+eq(test,meta)]
 }

 function toys(){
  let trials=0,targets=0
  for(let n=1;n<=8;n++)for(let k=2;k<=4;k++){
    let vectors=[]
    function fill(a,t){
      if(a.length===k-1){let x=[...a,t];vectors.push([x,entropy(x)]);return}
      for(let u=0;u<=t;u++)fill([...a,u],t-u)
    }
    fill([],n)
    let best=Array(n+1).fill(0)
    for(let [x,h]of vectors)for(let [y,t]of vectors){
      let j=x.reduce((m,v,i)=>m+Math.max(v-y[i],0),0)
      best[j]=Math.max(best[j],h-t);trials++
    }
    for(let t=0;t<=n;t++){ok(Math.abs(best[t]-cap(n,k,t))<1e-11);targets++}
  }
  for(let i=1;i<=50;i++){
    let T=r(2).map(k=>r(3).map(j=>r(2).map(b=>(k*i+i*(j+1)+b*(j+k+1))%9)))
    if(T.some(q=>!sum(q.flat())))continue
    let [[a,b,c],[d,e,f]]=T.map(info)
    ok(Math.abs(b-e-a+d+c-f)<1e-10)
    let N=[i,i+1,i+2],A=[i%3,Math.floor(i/2),i-1],B=[i-1,0,i]
    checked(N,A,B)
  }
  return [trials,targets,50]
 }
 return {pre,solve,ser,toys,fp}
})(hash)
function check(q){if(!q)throw Error('mismatch')}
function replay(){
 const record=read(join(__dirname,'expected.jsonl'),'utf8')
 check(hash(record)==='e84bc07766eaf43fbb28e21ead0bd82e826ce679437f97cac6b8692bf2870459')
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
 check(core.ser(t)==="[58758,132,50]\n")
 console.log('PASS: toys', ...t)
 if(x==='--full'){
  const output=replay()
  console.log('PASS: exact record match')
  console.log(core.ser(output).trim())
 }
}
