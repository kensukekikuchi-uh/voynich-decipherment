'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const core=(hash=>{
'use strict'
const ok=x=>{if(!x)throw Error('C216 mismatch')}
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
const jj=x=>JSON.stringify(x)+'\n'
const sum=v=>v.reduce((a,b)=>a+b,0)
const zip=(x,y,f=(a,b)=>a+b)=>x.map((v,i)=>f(v,y[i]))
const seq=n=>Array.from({length:n},(_,j)=>j)
const names=['V','G','T','U','P','H']
const tags='ASDN'
const variables='ZIR'
const pairs=['ZI','ZR','IR']
function shape(n,a,b){
 ok(a>=0&&a<=n&&b>=0&&b<=n)
 return [n,a,b,Math.max(0,a+b-n),Math.min(a,b)]
}
function prep(first,second){
 ok(hash(first)==='e07b784dfc7dd54cb566e1847476141cfb0c241ca1c06c28ad6309d0be64b8c7')
 ok(hash(second)==='36660517347b182964edfd5b48d7ec559d0ce927d7e8135e3ab557b7bcdafd83')
 let T=first.trim().split('\n').map(JSON.parse)[2]
 let R=second.trim().split('\n').map(JSON.parse)[2]
 function data(k,id){
  let old=T[k][2],row=R[k]
  for(let [a,b] of [[0,0],[1,2]]){
   ok(eq(old[a].slice(0,3),row[b].slice(0,3))&&eq(old[a][3],row[b][3][0]))
  }
  let [all,sup,nov]=row
  function read(z){return [...z.slice(0,3),z[3].flat()]}
  let sub=zip(read(all).flat(),read(sup).flat(),(a,b)=>a-b)
  let d=[...sub.slice(0,3),sub.slice(3)]
  let [n,l,r,z]=[read(all),read(sup),d,read(nov)][id]
  let y=seq(names.length).map(i=>z.slice(3*i,3*i+3))
  ok(n===l+r&&z.length===18&&[n,l,r,...z].every(x=>Number.isInteger(x)&&x>=0))
  ok(y.every(triple=>sum(triple)===n))
  if(id===2)ok(eq(y[2],y[1])&&eq(y[4],y[3]))
  return [l,r,y,all[1],all[2]]
 }
 return Array.from(tags,(tag,id)=>[tag,...[0,1].map(x=>{
  let [q,k,w]=pairs.map(t=>data(t+x,id))
  ok(q[4]===k[4]&&q[3]===w[4]&&k[3]===w[3])
  let e=[shape(q[4],q[1],k[1]),shape(q[3],q[0],w[1]),shape(k[3],k[0],w[0])]
  return [e,[q[2],k[2],w[2]]]
 })])
}
// Min of (h-k)_+ + (ell-h)_+ over integer L<=h<=U.
const trough=(k,ell,L,U)=>Math.max(0,ell-k,L-k,ell-U)
function limits(groups,[A,B,C]){
 let [[,az,bz,lz,hz],[,ai,bi,li,hi],[,ar,br,lr,hr]]=groups
 let xL=Math.max(0,A-ai),xH=Math.min(A,az)
 let yL=Math.max(0,B-ar),yH=Math.min(B,bz)
 let hL=Math.max(0,C-br),hH=Math.min(C,bi)
 ok(xL<=xH&&yL<=yH&&hL<=hH)
 let low=Infinity,high=-1,gz=Infinity,gi=Infinity,gr=Infinity
 for(let x=xL;x<=xH;x++)for(let y=yL;y<=yH;y++){
  let z=x+y-az-bz,a=ai+bi-A+x,b=C+B-y-ar-br
  let g=Math.max(0,z+lz)
  let tail=trough(a-li,b+lr,hL,hH)
  low=Math.min(low,g+tail)
  high=Math.max(high,Math.min(x,y)+C-trough(A-x,C-B+y,hL,hH))
  gz=Math.min(gz,Math.max(0,z+hz)+tail-hz)
  gi=Math.min(gi,g+trough(a-hi,b+lr,hL,hH)-hi)
  gr=Math.min(gr,g+trough(a-li,b+hr,hL,hH)-hr)
 }
 ok(low>=0&&low<=high&&high<=hz+hi+hr)
 return [[low,high],[gz,gi,gr]]
}
function tests(){
 let n=0,cases=0,tables=0,checks=0
 for(let L=0;L<=5;L++)for(let U=L;U<=6;U++)
 for(let a=-4;a<=7;a++)for(let b=-4;b<=7;b++){
  let e=Math.min(...seq(U-L+1).map(t=>Math.max(0,t+L-a)+Math.max(0,b-t-L)))
  ok(e===trough(a,b,L,U));checks++
 }
 for(let z of seq(3))for(let i of seq(3))for(let r of seq(3)){
  let N=z+i+r
  if(N>4)continue
  n++
  let dic=new Map()
  let rows=[...seq(z).map(()=>0),...seq(i).map(()=>1),...seq(r).map(()=>2)]
  for(let digits=0;digits<9**N;digits++){
   let t=digits,m=[0,0,0],a=[0,0,0],b=[0,0,0],c=[0,0,0],both=0
   for(let e of rows){
    let u=t%3;t=Math.floor(t/3);let v=t%3;t=Math.floor(t/3)
    if(u)a[e]++;if(v)b[e]++
    if(u===2)c[e===2?1:0]++
    if(v===2)c[e===0?1:2]++
    if(v&&u)m[e]++
    if(u===2&&v===2)both++
   }
   cases++
   let k=[...a,...b,...c].join(',')
   let p=dic.get(k)||[Infinity,-1,[Infinity,Infinity,Infinity],[Infinity,Infinity,Infinity],[-1,-1,-1]]
   p[0]=Math.min(p[0],both);p[1]=Math.max(p[1],both)
   for(let e=0;e<3;e++){
    p[2][e]=Math.min(p[2][e],both-m[e])
    p[3][e]=Math.min(p[3][e],m[e])
    p[4][e]=Math.max(p[4][e],m[e])
   }
   dic.set(k,p)
  }
  for(let [k,e] of dic){
   let q=k.split(',').map(Number),g=[z,i,r].map((t,j)=>shape(t,q[j],q[j+3]))
   ok(eq(limits(g,q.slice(6)),[e.slice(0,2),e[2]]))
   ok(eq(g.map(a=>a[3]),e[3])&&eq(g.map(a=>a[4]),e[4]))
   tables++
  }
 }
 return [n,cases,tables,checks]
}
function score(arr){
 function fold([g,p]){
  return [g,[3,4].map(j=>sum(g.map(e=>e[j]))),names.map((name,k)=>{
   let success=p.map(r=>r[k][0]),[both,gaps]=limits(g,success)
   return [name,...[0,1,2].map(i=>sum(p.map(r=>r[k][i]))),both,gaps,Math.min(...gaps)]
  })]
 }
 function pooled([g,x,p],[j,y,q]){
  return [zip(g,j,(a,b)=>zip(a,b)),zip(x,y),zip(p,q,(a,b)=>{
   let gaps=zip(a[5],b[5])
   return [a[0],...zip(a.slice(1,4),b.slice(1,4)),zip(a[4],b[4]),gaps,Math.min(...gaps)]
  })]
 }
 return jj(arr.map(([tag,a,b])=>{
  let p=fold(a),q=fold(b)
  return [tag,p,q,pooled(p,q)]
 }))
}
return {tests,prep,score}
})(hash)
const check=x=>{if(!x)throw Error('C216 mismatch')}
const mode=process.argv[2]
check(['--toys','--full'].includes(mode))
check(JSON.stringify(core.tests())==='[23,44983,10800,3888]')
if(mode==='--full'){
 const first=raw(['..','c120-adjudication','expected.jsonl'])
 const second=raw(['..','c122-preference','expected.jsonl'])
 const input=core.prep(first,second)
 check(hash(JSON.stringify(input)+'\n')==='4c59698d0042ee9a6508ff2ea126a676739ff608651a34bb90372ee2b6a51179')
 const out=core.score(input)
 check(hash(out)==='6e15ebabf531c51cadad0293035e27f7775dc387bb06121e4da55fa38cd4af09'&&raw(['expected.jsonl'])===out)
}
console.log('C216: checks passed',mode)
