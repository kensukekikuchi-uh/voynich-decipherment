'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const core=(hash=>{
'use strict'
const ok=x=>{if(!x)throw Error('C215 check failed')}
const seq=n=>Array.from({length:n},(_,i)=>i)
const sum=v=>v.reduce((x,y)=>x+y,0)
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
const pairwise=(a,b)=>a.map((v,i)=>v+b[i])
const methods=['V','F','C','G','T','U','P','H']
const orders=['ZIR','ZRI','IZR','IRZ','RZI','RIZ']
const parties='ZIR'
function twice([z,i,r],[u,v,w]){
 ok(u>=0&&u<=z+i&&v>=0&&v<=z+r&&w>=0&&w<=i+r)
 let smallest=z+i+r+1,largest=-1
 // In ZI split u strict hits between Z dissent and I dissent.
 // In ZR split v strict hits between Z dissent and R dissent.
 // In IR split w strict hits between I dissent and R dissent.
 for(let a=Math.max(0,u-i);a<=Math.min(z,u);a++)
 for(let b=Math.max(0,v-r);b<=Math.min(z,v);b++){
  let p=Math.max(0,a+b-z),q=Math.min(a,b)
  for(let c=Math.max(0,w-r);c<=Math.min(i,w);c++){
   let low=p+Math.max(0,u-a+c-i)+Math.max(0,v-b+w-c-r)
   let high=q+Math.min(u-a,c)+Math.min(v-b,w-c)
   if(low<smallest)smallest=low
   if(high>largest)largest=high
  }
 }
 ok(0<=smallest&&smallest<=largest&&largest<=z+i+r)
 return [smallest,largest]
}
function tests(){
 let n=0,choices=0,summaries=0,ordered=0,classes=0
 for(let z=0;z<=2;z++)for(let i=0;i<=2;i++)for(let r=0;r<=2;r++){
  let sizes=[z,i,r],links=[]
  for(let k of seq(z))links.push([0,1])
  for(let k of seq(i))links.push([0,2])
  for(let k of seq(r))links.push([1,2])
  n++
  let E=new Map()
  for(let mask=0;mask<4**links.length;mask++){
   let scores=[0,0,0],both=0
   for(let [k,[a,b]] of links.entries()){
    let s=mask>>(2*k)&3
    if(s===3)both++
    scores[a]+=s&1;scores[b]+=s>>1
   }
   let key=String(scores),[l,h]=E.get(key)||[Infinity,-Infinity]
   E.set(key,[Math.min(l,both),Math.max(h,both)]);choices++
  }
  ok(E.size===(z+i+1)*(z+r+1)*(i+r+1))
  for(let [key,range] of E){
   ok(eq(twice(sizes,key.split(',').map(Number)),range));summaries++
  }
  for(let o of orders){
   let ok2=0,bad2=0
   for(let k=0;k<3;k++){
    let wins=0
    for(let j=0;j<3;j++)if(k!==j&&o.indexOf(parties[j])<o.indexOf(parties[k]))wins++
    if(wins===2)ok2+=sizes[k]
    if(wins===0)bad2+=sizes[k]
   }
   ok(ok2===sizes[parties.indexOf(o[2])]&&bad2===sizes[parties.indexOf(o[0])]);ordered++
  }
 }
 for(let a of [0,1,2])for(let b of [0,1,2])for(let c of [0,1,2]){
  let same=[[a,b,c],[a,c,b],[b,c,a]].filter(([x,y,z])=>x!==y&&(x===z||y===z))
  ok(same.length===(new Set([a,b,c]).size===2?2:0));classes++
 }
 return [n,choices,summaries,ordered,classes]
}
function run(first,second){
 ok(hash(first)==='e07b784dfc7dd54cb566e1847476141cfb0c241ca1c06c28ad6309d0be64b8c7')
 ok(hash(second)==='36660517347b182964edfd5b48d7ec559d0ce927d7e8135e3ab557b7bcdafd83')
 let [p,a,T]=first.trim().split('\n').map(JSON.parse)
 let [q,b,R]=second.trim().split('\n').map(JSON.parse)
 function source(k){
  let [n,l,r,...f]=T[k][2][0], z=R[k][0]
  ok(n===l+r&&eq([n,l,r],z.slice(0,3))&&eq(f[0],z[3][0]))
  ok(eq(T[k][0].slice(-2),[l,r]))
  let e=k.slice(0,2)+(1-Number(k.at(-1)))
  ok(eq(b[k].slice(0,2),R[e][0].slice(1,3)))
  let m=f.slice(0,3).concat(z[3].slice(1))
  ok(m.length===methods.length&&m.every(u=>u.length===3&&sum(u)===n))
  let [s,t]=b[k]
  ok(s!==t&&eq(m[3],s>t?[l,r,0]:[r,l,0]))
  return {l,r,n,m}
 }
 function row(x,sz,paired,scores){
  let N=sum(sz),best=Math.max(...sz)
  ok(paired===2*N)
  let base=orders.map(o=>[sz[parties.indexOf(o[2])],sz[parties.indexOf(o[0])]])
  let M=scores.map(([a,b,c,d,e],j)=>{
   ok(a+b+c===paired)
   return [methods[j],a,b,c,d,e,d[0]>best]
  })
  return [x,sz,N,paired,base,M]
 }
 let rows=[0,1].map(x=>{
  let [a,b,c]=['ZI','ZR','IR'].map(k=>source(k+x)),P=[a,b,c]
  ok(a.r===b.r&&a.l===c.r&&b.l===c.l)
  let sizes=[a.r,a.l,b.l]
  let M=methods.map((v,j)=>{
   let columns=[0,1,2].map(d=>P.map(q=>q.m[j][d]))
   return [...columns.map(sum),twice(sizes,columns[0]),twice(sizes,columns[1])]
  })
  return row(x,sizes,sum(P.map(k=>k.n)),M)
 })
 let [u,v]=rows
 rows.push(row(2,pairwise(u[1],v[1]),u[3]+v[3],methods.map((m,j)=>{
  let p=u[5][j],q=v[5][j]
  return [...pairwise(p.slice(1,4),q.slice(1,4)),pairwise(p[4],q[4]),pairwise(p[5],q[5])]
 })))
 return JSON.stringify(rows)+'\n'
}
return {run,tests}
})(hash)
const check=x=>{if(!x)throw Error('C215 mismatch')}
const mode=process.argv[2]
check(['--toys','--full'].includes(mode))
check(JSON.stringify(core.tests())==='[27,9261,891,162,27]')
if(mode==='--full'){
 const first=raw(['..','c120-adjudication','expected.jsonl'])
 const second=raw(['..','c122-preference','expected.jsonl'])
 const out=core.run(first,second)
 check(hash(out)==='2975d1eea304735f4f4e71e5921bd7028a33990aa5ee631aebd146a06f3667c9'&&raw(['expected.jsonl'])===out)
}
console.log('C215: checks passed',mode)
