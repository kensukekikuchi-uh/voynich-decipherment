// C144-J | Public version alignment. Offline only.
'use strict'
const {readFileSync: read}=require('node:fs'), {join}=require('node:path')
const sha=v=>require('node:crypto').createHash('sha256').update(v).digest('hex')
const sibling=join(__dirname,'..','c143-tables','tables.cjs')
if(sha(read(sibling))!=='0a007e43fec64d3235e4073484825c4dccb7b291cb22e78726bb312589c72f38') throw Error('need the pinned C143 script')
const prev=require(sibling), {core,verify,hash}=prev
const aligned=((hash,{ser})=>{
 const assert=x=>{if(!x)throw Error('alignment invariant')}
 const length=x=>x.length,total=x=>x.reduce((a,b)=>a+b,0)
 const dist=(a,b)=>{
  let x=Array.from({length:b.length+1},(_,i)=>i)
  for (let i=0;i<a.length;i++){
   let last=x[0]++
   for(let j=1;j<=b.length;j++){
    let v=x[j]
    x[j]=Math.min(x[j-1]+1,v+1,last+ +(a[i]!==b[j-1]))
    last=v
   }
  }
  return x[b.length]
 }
 function split(s,mk){
   let g=[],v=[],last=0
   for(let [i,j,t] of mk) {assert(i>=last&&j>i&&t===s.slice(i,j));g.push(s.slice(last,i));v.push(t);last=j}
   g.push(s.slice(last))
   assert(total(g.map(length))+total(v.map(length))===s.length);return [g,v]
 }
 const metrics=(g,ideal)=>{
  let d=g.map((t,i)=>Math.abs(t.length-5*ideal[i]))
  return [total(d.map(x=>x*x)),total(d),Math.max(...d)]
 }
 function columns(s,src,t,dst,h){
   const d=dist(s,t),[g,v]=split(s,src),k=v.length
   let mem=new Map()
   function val(a,b){if(!mem.has(a))mem.set(a,new Map());let m=mem.get(a);if(!m.has(b))m.set(b,dist(a,b));return m.get(b)}
   let rows=[]
   function choose(curr,off){
     if(curr.length===k){
       let [y,z]=split(t,curr),G=total(g.map((a,i)=>val(a,y[i]))),B=total(v.map((a,i)=>val(a,z[i])))
       assert(G+B>=d)
       rows.push([G,B,v.filter((a,i)=>a===z[i]).length,z.filter(a=>a==='daiin').length,...metrics(y,h)]);return
     }
     for(let i=off;i<=dst.length-k+curr.length;i++){curr.push(dst[i]);choose(curr,i+1);curr.pop()}
   }
   choose([],0)
   return [rows,[d,v.filter(a=>a==='daiin').length,...metrics(g,h)]]
 }
 function block(rows,d0,k){
   function summary(R){
     if(!R.length)return [0]
     const opt=Math.min(...R.map(r=>r[0]+r[1])),r=R.filter(z=>z[0]+z[1]===opt)
     let bounds=Array.from({length:6},(_,i)=>[Math.min(...r.map(z=>z[i+1])),Math.max(...r.map(z=>z[i+1]))])
     const rank=[4,5,6].map(i=>{
       let best=Math.min(...rows.map(z=>z[i]))
       return [r.filter(z=>z[i]===best).length,...bounds[i-1].map(n=>rows.filter(z=>z[i]<n).length)]
     })
     return [R.length,opt,r.length,opt===d0?r.length:0,opt===d0?bounds[1][1]:-1,bounds,rank]
   }
   return [[0,0],[1,0],[0,1],[1,1]].map(([i,d])=>summary(rows.filter(r=>(!i||r[2]===k)&&(!d||r[3]===4))))
 }
 function score({H,E,h,e,marks}){
   assert(H.map(a=>a[2]+a[3].slice(0,a[1])).join('')===h)
   let src=[],s=''
   for(let j=0;j<H.length;j++){
     let u=E[j][0];if(H[j][2]==='主')src.push([s.length,s.length+u.length,u])
     s+=u+E[j][3]
   }
   const gaps=h.split('主').map(length)
   assert(gaps.length===9&&src.length===8&&marks.length===15&&s.length===371&&e.length===361)
   let [rows,pre]=columns(s,src,e,marks,gaps)
   assert(rows.length===6435&&pre[0]===21)
   return [hash(ser(rows)),pre,block(rows,pre[0],8)]
 }
 function forced(s,t,src,tgt) {
   const min=(i,j,k)=>Math.min(i,j,k),vv=src.flatMap(([i,j],k)=>[[i,tgt[k][0]],[j,tgt[k][1]]])
   const mem=new Map()
   function solve(i,j,n){
    if(n<vv.length&&i===vv[n][0]&&j===vv[n][1])return solve(i,j,n+1)
    if(i>s.length||j>t.length||n<vv.length&&(i>vv[n][0]||j>vv[n][1]))return 10000
    if(i===s.length&&j===t.length)return n===vv.length?0:10000
    let p=i*10000+j*100+n
    if(!mem.has(p))mem.set(p,min(1+solve(i+1,j,n),1+solve(i,j+1,n),+(s[i]!==t[j])+solve(i+1,j+1,n)))
    return mem.get(p)
   }
   return solve(0,0,0)
 }
 function toys(){
   let z=0
   for(let i=0;i<32;i++)for(let j=0;j<16;j++){
    let s=i.toString(2).padStart(5,'0'),t=j.toString(2).padStart(4,'0'), mk=[[0,1,s[0]],[3,5,s.slice(3)]],tt=[0,1,3].map(i=>[i,i+1,t[i]])
    let [r,p]=columns(s,mk,t,tt,[0,1,0])
    let q=[[0,1],[0,2],[1,2]]
    for(let n=0;n<q.length;n++)assert(forced(s,t,mk,q[n].map(k=>tt[k]))===r[n][0]+r[n][1])
    assert(forced(s,t,[],[])===p[0]&&r.length===3);z+=r.length
   }
   assert(ser(block([[2,0,8,4,4,2,2],[1,1,7,4,5,3,2],[2,1,7,3,3,3,1]],2,8)[1])===ser([1,2,1,1,8,[[0,0],[8,8],[4,4],[4,4],[2,2],[2,2]],[[0,1,1],[1,0,0],[0,1,1]]]))
   return z
 }
 return {toys,score}
})(hash,core)
function pinned(){
 const exp=read(join(__dirname,'expected.jsonl'),'utf8')
 const [old,n]=exp.split('\n')
 verify(hash(old+'\n')==='34c2637d9ae4bcb891ff293aa65971bb9f5f8c87a3a189a10b0f2fa4c8bf44e9'&&hash(n+'\n')==='f6235dcbce43511126775d68aaad22f3d73a1a5ee8601a1952707944adfbc43b')
 const proof=core.ser(prev.pinned().trimEnd().split('\n').map(line=>hash(line+'\n')))
 const data=JSON.parse(n),[commit,[d,dai,S,L,M],rows]=data
 verify(proof+core.ser(data)===exp&&commit.length===64&&d===21&&dai===4&&M<=L&&L<=S)
 verify(rows.length===4&&rows[0][0]===6435&&rows[2][0]===1050)
 for(let [n,m,f,k,l,bounds,ranks] of rows){
  verify(n>=f&&m===d&&k===f&&f===1&&l===8)
  verify(bounds[0][1]===0&&bounds[1][0]===8&&bounds[2][0]===4&&ranks.every(([a,b,c])=>a===1&&b===0&&c===0))
 }
 return proof
}
function replay(a,b) {
 const proof=pinned(),u=prev.replay(a,b)
 const text=proof+core.ser(aligned.score(u))
 verify(text===read(join(__dirname,'expected.jsonl'),'utf8'));return u
}
module.exports={aligned,core,verify,hash,pinned,replay}
if(require.main===module){
 const args=process.argv.slice(2);verify(core.toys()&&aligned.toys()===1536)
 if(args.length===1&&args[0]==='--toys')console.log('Checks against 1536 constrained edit paths passed.')
 else if(args.length===1&&args[0]==='--aggregates'){pinned();console.log('Frozen commitments, minima and ranks verified.')}
 else {verify(args.length===2,'supply table files in chronological order');replay(...args.map(n=>read(n,'utf8')));console.log('All 6435 choices reproduced.')}
}
