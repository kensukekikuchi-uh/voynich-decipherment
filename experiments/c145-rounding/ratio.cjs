// C145-L | Offline checking of ratios and extra constraints in two public comparisons.
'use strict'
const {readFileSync: read}=require('node:fs'), {join}=require('node:path')
const sha=v=>require('node:crypto').createHash('sha256').update(v).digest('hex')
const sibling=join(__dirname,'..','c144-connect','connect.cjs')
if(sha(read(sibling))!=='3f7ccad39c93198bc5389affb58fe1f42af759b9fcb4080b90ace74b8759549e') throw Error('need the pinned C144 script')
const old=require(sibling),{core,verify,hash}=old
// Same primitives as C144, exposing only its block alignment data in memory.
const prev=((hash,{ser})=>{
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
 return {dist,split,columns}
})(hash,core)
const ratio=((hash,core,prev)=>{
 const sum=x=>x.reduce((p,q)=>p+q,0),ok=x=>{if(!x)throw Error('invariant')}
 const cmp=([a,b],[c,d])=>a*d-c*b,gcd=(x,y)=>y===0?Math.abs(x):gcd(y,x%y)
 const edge=(a,b,c)=>{let d=gcd(a,b);return [a/d,b/d,+c]}
 function inter([l,r],[u,v]){
  let small=(x,y)=>cmp(x,y)===0?[x[0],x[1],Math.min(x[2],y[2])]:null
  return [small(l,u)||(cmp(l,u)>0?l:u),small(r,v)||(cmp(r,v)<0?r:v)]
 }
 function span(i,h,e,p){
  let y=e-p;ok(h>0)
  let lo=(d,c)=>edge(y+d,h,c),a=[lo(0,1),lo(1,0)],b=[lo(-1,0),lo(0,1)],both=[lo(-1,0),lo(1,0)]
  return [a,b,[edge(2*y-1,2*h,1),edge(2*y+1,2*h,0)],p>0?b:p<0?a:both,both][i]
 }
 function admits([a,b],x){
  return +(cmp(a,x)<a[2]&&cmp(x,b)<b[2])
 }
 function A(rows){
  return [0,1,2,3,4].map(i=>{
    let spans=rows.map(row=>span(i,...row)),[l,r]=spans.reduce(inter,[[5,1,0],[6,1,0]])
    let z=(cmp(l,r)<0||cmp(l,r)===0&&l[2]&&r[2])?[...l,...r]:[]
    return [z,...[[5,1],[371,72],[361,72]].map(x=>sum(spans.map(t=>admits(t,x))))]
  })
 }
 function literals(t,u){
   const offsets=[];for(let k=0;(k=t.indexOf(u,k))!==-1;k++)offsets.push(k)
   return offsets
 }
 function tally(x,y,src,tgt,extra){
   const g=prev.split(x,src)[0],r=prev.split(y,tgt)[0],count=[]
   let choices=extra.map(([a,b,t])=>{
    let k=src.filter(([u,v])=>v<=a).length
    let left=k?src[k-1][1]:0,right=k<src.length?src[k][0]:x.length
    ok(a>=left&&b<=right&&b-a===t.length)
    let off=k?tgt[k-1][1]:0
    return literals(r[k],t).map(z=>[off+z,off+z+t.length,t])
   })
   function push(q){
    for(let i=1;i<q.length;i++)if(q[i-1][1]>q[i][0])return
    const sort=(a,b)=>a[0]-b[0],old=[...src,...extra].sort(sort),news=[...tgt,...q].sort(sort)
    const [l0,v]=prev.split(x,old),[l1,w]=prev.split(y,news)
    ok(v.every((t,i)=>t===w[i]))
    count.push(sum(l0.map((s,k)=>prev.dist(s,l1[k]))))
   }
   for(let a of choices[0])if(extra.length===1)push([a]);else for(let b of choices[1])push([a,b])
   let m=count.length?Math.min(...count):-1
   return [count.length,m,count.filter(t=>t===m).length,count.filter(t=>t===21).length]
 }
 function score(z,article){
   let {H,E,h,e,marks}=z,x='',src=[],extra=[]
   let L=article.split('\n').find(t=>/^L71:/.test(t)&&t.includes('correspond to'))
   ok(L)
   let words=L.split('correspond to')[1].split('.')[0].match(/\b[a-z]+\b/g).filter(x=>x!=='and')
   ok(words.every(t=>marks.some(m=>m[2]===t)))
   for(let i=0;i<E.length;i++) {
    let [t,,,s]=E[i]
    if(i)(H[i][2]==='主'?src:extra).push([x.length,x.length+t.length,t])
    x+=t+s
   }
   ok(src.length===8&&extra.length===2)
   const gaps=h.split('主').map(x=>x.length),rows=prev.columns(x,src,e,marks,gaps)[0]
   const indexes=rows.map((r,i)=>r[0]+r[1]===21?i:-1).filter(i=>i>=0)
   ok(indexes.length===1&&rows[indexes[0]][1]===0)
   let left=indexes[0],tgt=[]
   const choose=(n,k)=>{let z=1;for(let i=1;i<=k;i++)z=z*(n+1-i)/i;ok(Number.isInteger(z));return z}
   for(let i=0;i<marks.length&&tgt.length<8;i++){
    let sub=choose(marks.length-i-1,8-tgt.length-1)
    if(left>=sub)left-=sub;else tgt.push(marks[i])
   }
   ok(tgt.length===8&&left===0&&tgt.every((t,i)=>t[2]===src[i][2]))
   let [a]=prev.split(x,src),[b]=prev.split(e,tgt);ok(sum(a.map((s,k)=>prev.dist(s,b[k])))===21)
   let p=E.map(v=>v[2]),abs=p.map(Math.abs).sort((a,b)=>b-a)
   let equals=src.filter((q,i)=>core.ser(src.filter((r,j)=>j!==i).map(t=>t[2]))===core.ser(words)).length
   let B=[8,words.length,equals,abs.filter(t=>t>=5).length,+(p[0]===-7),...abs.slice(0,2)]
   return [A(E.map((r,i)=>[H[i][1],r[1],r[2]])),B,[[extra[0]],[extra[1]],extra].map(s=>tally(x,e,src,tgt,s))]
 }
 function toys(){
  let n=0
  for(let h=1;h<8;h++)for(let e=0;e<10;e++)for(let p=-5;p<=8;p++)for(let d=1;d<9;d++)for(let z=0;z<=12;z++){
   let u=z*h,y=e-p
   const f=Math.floor(u/d),c=Math.ceil(u/d),expect=[f===y,c===y,Math.floor((2*u+d)/(2*d))===y,Math.trunc((e*d-u)/d)===p,f===y||c===y]
   for(let i=0;i<5;i++){ok(admits(span(i,h,e,p),[z,d])===+expect[i]);n++}
  }
  const d=[0,1,'x']
  ok(core.ser(tally('xaaaa','xaaaaa',[d],[d],[[1,3,'aa'],[3,5,'aa']]))===core.ser([3,1,3,0]))
  ok(core.ser(tally('xaab','xbb',[d],[d],[[1,3,'aa']]))===core.ser([0,-1,0,0]))
  return n
 }
 return {score,toys}
})(hash,core,prev)
function pinned(){
 const txt=read(join(__dirname,'expected.jsonl'),'utf8')
 const [p,s]=txt.split('\n')
 verify(hash(p+'\n')==='cb8e9d906e9d16456f93c1267021081b1078c11a902680fec6aaad1923c7973b'&&hash(s+'\n')==='ac5eea438fc9aca1e5c98eb21a4a5599e46565030f6c0a39230e7d00ad4e482e')
 const proof=JSON.parse(p)
 verify(old.pinned()===core.ser(proof.slice(0,2))&&proof[2]==='f6235dcbce43511126775d68aaad22f3d73a1a5ee8601a1952707944adfbc43b')
 const [A,B,C]=JSON.parse(s)
 verify(txt===core.ser(proof)+core.ser([A,B,C]))
 verify(A.length===5&&A.slice(0,3).every(z=>z[0].length===0&&z[1]===4))
 for(const [interval,x,y,z] of A.slice(3)){
  let [a,b,c,d,e,f]=interval
  verify(x===4&&y<z&&z===11&&a===5*b&&c===0&&d*72>361*e&&d*72<371*e&&[0,1].includes(f))
 }
 verify(B[0]===B[1]+1&&B[2]===1&&B[3]===2&&B[4]===1&&B[5]===7&&B[6]===6)
 verify(C.length===3&&C.every(([n,k,l,t])=>n===1&&k===21&&l===t&&l===1))
 return txt
}
function replay(a,b){
 const z=old.replay(a,b)
 const proof=core.ser([core.pre(z),core.score(z),old.aligned.score(z)].map(x=>hash(core.ser(x))))
 verify(proof+core.ser(ratio.score(z,a))===pinned())
}
module.exports={core,hash,verify,ratio,pinned,replay}
if(require.main===module){
 const args=process.argv.slice(2)
 verify(core.toys()&&old.aligned.toys()===1536&&ratio.toys()===509600)
 if(args.length===1&&args[0]==='--toys')console.log('Interval arithmetic and extra occurrence tests passed.')
 else if(args.length===1&&args[0]==='--aggregates'){pinned();console.log('Signatures and aggregate constraints verified.')}
 else {verify(args.length===2,'supply both table files');replay(...args.map(n=>read(n,'utf8')));console.log('All three comparisons reproduced.')}
}
