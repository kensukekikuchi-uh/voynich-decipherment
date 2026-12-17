'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const core=(hash=>{
 const r=n=>Array.from({length:n},(_,i)=>i),ser=x=>JSON.stringify(x)+'\n',eq=(a,b)=>ser(a)===ser(b),fp=x=>hash(ser(x))
 const sum=x=>x.reduce((u,v)=>u+v,0),check=x=>{if(!x)throw Error('check')}
 function dist(a,b){
   let v=r(b.length+1)
   for(let t of a){
     let u=[1+v[0]]
     for(let j=0;j<b.length;j++)u.push(Math.min(u[j]+1,v[j+1]+1,v[j]+(t!==b[j])))
     v=u
   }
   return v[b.length]
 }
 function layout(){
   let out=[]
   for(let q of r(13))for(let e of r(2))for(let j of r(4)){
    let U=[],D=[]
    for(let c of r(4)){
     let i=3+4*c,x=700+800*c
     U.push([i,x])
     if(j<2&&c<2){
      if(j===c)D.push([i,x-160])
      D.push([i+1,x])
     }else D.push([i,x],[i+1,x+160])
    }
    for(let [i,x]of U)for(let [l,y]of D){
     let h=Math.abs(y-x)
     if(h<=60||(h>=120&&h<=300))out.push([q,e,j,i,l,y-x])
    }
   }
   return out
 }
 function strata(row,k){
   // Equal lengths, no breaks and manual boxes make several strata coincide.
   let [q,e,j,i,l]=row,d=l-i,h=18+d
   switch(k){
   case 1:return [q,e,j,d]
   case 2:return [q,e,h,4,4,i]
   case 3:return [q,e,h,4,4,d]
   default:return [q,e,h,4,4]
   }
 }
 function group(S,key){
  let z=new Map()
  for(let [id,v]of S.entries()){
   let t=JSON.stringify(key(v))
   if(!z.has(t))z.set(t,[[],[]])
   z.get(t)[+(Math.abs(v[5])>60)].push(id)
  }
  return [...z.values()].filter(([a,b])=>a.length&&b.length)
 }
 function match(S){
  let g=r(8).map(k=>group(S,row=>strata(row,k)))
  let P=group(S,y=>y.slice(0,4)).filter(([a,b])=>{
   if(a.length!==1)return false
   let [,,,i,l]=S[a[0]]
   return i!==l&&b.filter(t=>S[t][3]===S[t][4]).length===1
  })
  for(let [a,b]of P){
   check(b.length===1)
   for(let id of [a[0],b[0]])for(let y of g)check(y.some(z=>z.flat().includes(id)))
  }
  return [g,P]
 }
 function pre(){
   let S=layout(),[g,P]=match(S)
   return [S.length,fp(S),g.map(y=>[y.length,sum(y.map(([a])=>a.length)),sum(y.map(([,b])=>b.length)),
     sum(y.map(([a,b])=>a.length*b.length)),sum(y.map(([a,b])=>Math.min(a.length,b.length)))]),P.length]
 }
 function histogram(H){
   let M=new Map([[0,1]])
   for(let g of H){
    let N=new Map()
    for(let [k,w]of M)for(let t of [k+g,k-g])N.set(t,w+(N.get(t)||0))
    M=N
   }
   let m=sum(H),n=0,s=0,u=0
   for(let [k,w]of M){if(k>=m)n+=w;if(k<=m)s+=w;if(k===m)u+=w}
   check(n+s-u===2**H.length)
   return [n,s,u]
 }
 function join(a,b,Y,paired){
   // Counts over the complete Cartesian product, or the paired prefixes.
   if(!paired){
    let u=sum(a.map(i=>Y[i])),v=sum(b.map(i=>Y[i]))
    return [a.length*b.length,u*(b.length-v),v*(a.length-u)]
   }
   let n=Math.min(a.length,b.length),u=0,v=0
   for(let j=0;j<n;j++){
     u+=+(Y[a[j]]>Y[b[j]])
     v+=+(Y[a[j]]<Y[b[j]])
   }
   return [n,u,v]
 }
 function stats(S,G,Y,k,audit=null){
   let H=r(13).fill(0),n=0,pos=0,neg=0
   for(let [a,b]of G){
    let [t,u,v]=join(a,b,Y,k)
    if(audit)audit.push([a.length,b.length,sum(a.map(i=>Y[i])),sum(b.map(i=>Y[i])),t,u,v])
    n+=t;pos+=u;neg+=v
    H[S[a[0]][0]]+=u-v
   }
   let z=sum(H)
   return [n,pos,neg,n-pos-neg,z,H.filter(Boolean).length,...histogram(H),z-Math.max(...H),z-Math.min(...H)]
 }
 function solve(p){
   check(eq(pre(),p))
   let S=layout(),[g,P]=match(S),test=[]
   let answer=[0,1].map(w=>{
     let D=S.map(([q,e,j,i,l])=>{
      let c=(i-3)/4
      let hit=l===i?j===0&&c===0:j<2&&c<2&&+(j!==c)===w
      return dist('0000',hit?(e?'0001':'0000'):'2222')
     })
     let Y=[1,2,3,4,5].map((_,k)=>D.map(v=>+[v<=1,v===0,v===1,v<=2,v<=1][k]))
     let audit=[]
     let A=g.flatMap(y=>Y.flatMap(v=>[false,true].map(k=>stats(S,y,v,k,audit))))
     let B=Y.map(v=>stats(S,P,v,true))
     test.push(fp(audit))
     return [fp(D),A,B]
   })
   check(test[0]===test[1])
   return answer
 }
 function toys(){
  check(dist('01','10')===2&&dist('012','02')===1&&dist('012','0')===2&&dist('012','')===3&&dist('','0')===1)
  let m=0,n=0
  for(let k of r(9))for(let j of r(13)){
   let H=r(k).map(i=>((i*(j+1)+j)%7)-3),q=histogram(H),C=[0,0,0]
   for(let u of r(1<<k)){
    let s=sum(H.map((v,i)=>v*((1<<i)&u?-1:1))),b=sum(H)
    C[0]+=+(s>=b);C[1]+=+(s<=b);C[2]+=+(s===b)
   }
   check(eq(C,q));m++
  }
  for(let y of r(128)){
   let Y=r(7).map(i=>(y>>i)&1)
   for(let a of r(6)){
    let left=r(a),right=r(7-a).map(i=>i+a)
    for(let k of [false,true]){
     let raw=left.flatMap((x,i)=>right.flatMap((z,j)=>!k||i===j?[Y[x]-Y[z]]:[]))
     check(eq(join(left,right,Y,k),[raw.length,raw.filter(d=>d>0).length,raw.filter(d=>d<0).length]))
     n++
    }
   }
  }
  check(eq(group([[1,0,0,0,0,10],[1,0,0,0,0,150],[2,0,0,0,0,150]],v=>v[0]),[[[0],[1]]]))
  return [m,n]
 }
 return {pre,solve,toys,ser}
})(hash)
function check(q){if(!q)throw Error('mismatch')}
function replay(){
 const record=read(join(__dirname,'expected.jsonl'),'utf8')
 check(hash(record)==='f0f94637ee64aedb4fe93cb48d68d3ffdb6dc74250a8b2241b92a2b355cd97ff')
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
 check(core.ser(t)==="[117,1536]\n")
 console.log('PASS: toys', ...t)
 if(x==='--full'){
  const output=replay()
  console.log('PASS: exact record match')
  console.log(core.ser(output).trim())
 }
}
