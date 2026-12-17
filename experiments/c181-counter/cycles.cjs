'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const core=(hash=>{
 const check=x=>{if(!x)throw Error('C181')}
 const ser=x=>JSON.stringify(x)+'\n',fp=x=>hash(ser(x)),eq=(a,b)=>ser(a)===ser(b)
 const r=(n,first=0)=>Array.from({length:n},(_,i)=>i+first),sum=a=>a.reduce((u,v)=>u+v,0)
 function *choices(n,b,min=1){
   if(b===0){yield [];return}
   for(let c=min;c<=n-b+1;++c)for(let suffix of choices(n,b-1,c+1))yield [c,...suffix]
 }
 function *phase(b,f){
   if(b===0){yield [];return}
   for(let m of r(f?5:1,1))for(let d of phase(b-1,f))yield [m,...d]
 }
 function series(s,c,t,N=26){
   let j=0,v=(6-s)%5,row=[]
   for(let i=1;i<=N;i++){
     if(c[j]===i-1)v=t[j++]-1
     row.push(1+v)
     v=(v+1)%5
   }
   check(j===c.length)
   return row
 }
 function enumeration(s,b,f){
   let out=[],c=0,n=0,h=0
   for(let cuts of choices(25,b)){
    c++
    let keep=[]
    for(let values of phase(b,f)){
     n++
     let digits=series(s,cuts,values)
     if(eq(digits.slice(s-1,s+4),[1,2,3,4,5]))keep.push([cuts,values,digits])
    }
    if(keep.length){h++;out.push(...keep)}
   }
   check(c===[1,25,300][b]&&n===c*(f?5:1)**b)
   return [[s,b,f,c,n,h,out.length,fp(out)],out]
 }
 const cases=[1,2].flatMap(s=>[[0,0],[1,0],[1,1],[2,0],[2,1]].map(q=>[s,...q]))
 const pre=()=>cases.map(k=>enumeration(...k)[0])
 function diff(s,d,k){
   const positions=[2+k,10+k,17+k]
   const a=positions.map(j=>d[j-1])
   const fixed=positions[0]<=s+4
   if(fixed)return +(a[0]!==a[1])+(a[0]!==a[2])
   return new Set(a).size-1
 }
 function score(meta,rows){
   const [s,b,f]=meta
   const counts=r(32).map(()=>r(11).fill(0)),zeros=r(32).map(()=>new Map())
   for(let [c,t,d] of rows){
    const cost=r(5).map(k=>diff(s,d,k)),C=[0],z=ser(c)
    for(let u=1;u<32;u++){
      const i=31-Math.clz32(u),err=C[u-(1<<i)]+cost[i]
      C.push(err)
      counts[u][err]++
      if(!err)zeros[u].set(z,c)
    }
   }
   return r(31,1).map(u=>{
      const h=counts[u],F=[...zeros[u].values()]
      check(sum(h)===rows.length&&h[0]>=F.length&&h[0]>=counts[31][0])
      const min=h.findIndex(a=>a>0)
      for(let v=1;v<u;v++)if((v&u)===v){
        check(counts[v][0]>=h[0]&&counts[v].findIndex(a=>a>0)<=min)
        check(F.every(c=>zeros[v].has(ser(c))))
      }
      return [s,b,f,u,min,h,F.length,fp(F),r(b).map(i=>[...new Set(F.map(c=>c[i]))].sort((x,y)=>x-y))]
   })
 }
 function solve(p){
   let out=cases.map(k=>enumeration(...k))
   check(eq(p,out.map(y=>y[0])))
   return out.flatMap(q=>score(...q))
 }
 function toys(){
  let n=0,j=0
  for(let s of [1,2])for(let [a,b,c]of phase(3,1))for(let k of r(5)){
    let d=r(26,1).map(i=>(i-s+10)%5+1)
    d[1+k]=a;d[9+k]=b;d[16+k]=c
    let v=Math.min(...r(5,1).filter(t=>2+k>s+4||a===t).map(t=>[a,b,c].filter(x=>x!==t).length))
    check(diff(s,d,k)===v)
    n++
  }
  for(let s of [1,2])for(let b of r(3))for(let z of choices(25,b)){
   let row=series(s,[],[])
   check(eq(row,series(s,z,z.map(i=>row[i]))))
   for(let t of phase(b,1)){
     const u=series(s,z,t)
     check(u.every((v,i)=>{
       const h=z.filter(c=>c<=i).length-1
       return v===(h<0?1+(i+6-s)%5:1+(i-z[h]+t[h]-1)%5)
     }))
     j++
   }
  }
  return [n,j]
 }
 return {pre,solve,toys,ser}
})(hash)
function check(q){if(!q)throw Error('mismatch')}
function replay(){
 const record=read(join(__dirname,'expected.jsonl'),'utf8')
 check(hash(record)==='f6355c4255e235359e4872b105b5b2debce8a3a58e7a57e459cd8e1c0f1f0fe6')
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
 check(core.ser(t)==="[1250,15252]\n")
 console.log('PASS: toys', ...t)
 if(x==='--full'){
  const output=replay()
  console.log('PASS: exact record match')
  console.log(core.ser(output).trim())
 }
}
