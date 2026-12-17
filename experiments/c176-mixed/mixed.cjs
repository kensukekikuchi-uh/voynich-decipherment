'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const core=(hash=>{
 const ok=(t,s='check')=>{if(!t)throw Error(s)}
 const r=n=>Array.from({length:n},(_,i)=>i),sum=a=>a.reduce((u,v)=>u+v,0)
 const ser=x=>JSON.stringify(x)+'\n',eq=(u,v)=>ser(u)===ser(v),fp=x=>hash(ser(x))
 function material(){
   const first=[[0,1,2,1],[0,1,0,1]]
   let P=first.flatMap(x=>{
    let i=new Set(x).size
    return [[0,1,2,2,3],[0,1,1,2]].map(z=>[x,z.map(y=>y+i)])
   })
   // This is only the equality feasibility graph, not the letter readings.
   let fuzzy=[0,6,8],wild=[5,10]
   let G=r(11).map(i=>r(11).map(j=>+(i===j||wild.includes(i)||wild.includes(j)||
     (fuzzy.includes(i)&&fuzzy.includes(j)))))
   return {P,G}
 }
 function pre({P,G}){
  let obs=P.map(([a,b])=>{
   let z=a.concat(b),n=new Set(z).size
   ok([...new Set(z)].every(s=>z.filter(w=>w===s).length<=2))
   return [a.length,b.length,n,z.length-n]
  })
  return [fp(P),fp(G),obs]
 }
 function allocations(X,L,evaluate){
  // Enumerate positive widths by inserting cuts. The same unit must
  // keep its width, irrespective of possible letter substitutions.
  for(let mask=0;mask<1<<(L-1);mask++){
   let c=[0,...r(L-1).filter(i=>mask&(1<<i)).map(i=>i+1),L]
   if(c.length!==X.length+1)continue
   let seen=new Map(),pairs=[],works=true
   for(let [j,k]of X.entries()){
     let n=c[j+1]-c[j]
     if(seen.has(k)){
      let i=seen.get(k)
      if(c[i+1]-c[i]!==n){works=false;break}
      for(let t=0;t<n;t++)pairs.push([c[i]+t,c[j]+t])
     }else seen.set(k,j)
   }
   if(works){
    ok(new Set(pairs.flat()).size===2*pairs.length)
    evaluate(pairs,c)
   }
  }
 }
 function count(X,L){
  // Coefficient of t^L from the product over distinct units.
  let A=r(L+1).map(i=>+(i===0))
  for(let k of new Set(X)){
   let w=X.filter(t=>t===k).length
   let B=r(L+1).map(()=>0)
   for(let i=w;i<=L;i++)B[i]=A[i-w]+B[i-w]
   A=B
  }
  return A[L]
 }
 function hist(){return Array(6).fill(0)}
 function pack(H){return [sum(H),H,sum(H)?H.findIndex(n=>n>0):null]}
 function audit(G,S,X,K=null,brute=null){
   let W=hist(),L=hist(),success=new Set()
   allocations(X,S.length,(E,c)=>{
      let fail=E.filter(([i,j])=>!G[S[i]][S[j]])
      let d=fail.length
      if(brute!==null)ok(brute(E,S)===d,'direct letters')
      L[d]++
      if(!K||c[K[0]]===K[1]){
       W[d]++
       for(let i of S){
        let a=fail.every(([u,v])=>S[u]===i||S[v]===i)
        let b=E.every(([u,v])=>S[u]===i||S[v]===i||G[S[u]][S[v]])
        ok(a===b)
        if(a)success.add(i)
       }
      }
   })
   ok(count(X,S.length)===sum(L))
   if(K){
    let [p,q]=K
    ok(X.slice(p).every(k=>!X.slice(0,p).includes(k)))
    ok(sum(W)===count(X.slice(0,p),q)*count(X.slice(p),S.length-q))
   }
   return [pack(W),pack(L),success.size]
 }
 function solve({P,G}){
   let full=[],extra=[],A=r(6),B=r(5).map(i=>i+6)
   for(let [i,[x,y]]of P.entries()){
    for(let k of [0,1]){
     let [M,N]=k?[B,A]:[A,B]
     full.push([i,k,...audit(G,M.concat(N),x.concat(y),[x.length,M.length])])
    }
    for(let [k,S]of [A,B].entries()){
     let row=[i%2,17+k,audit(G,S,y)[0]]
     if(i<2)extra.push(row);else ok(eq(extra[(i-2)*2+k],row))
    }
   }
   return [full,extra]
 }

 function toys(){
   let trials=0,checked=0,strings=0
   for(let n=4;n<=7;n++){
    for(let k=0;k<6;k++){
     const A=r(n).map(i=>r(3).filter(j=>k===0||((i*4+j*2+k)%7+1)&(1<<(i%3))||j===(i+k)%3))
     const G=A.map(v=>A.map(w=>+v.some(u=>w.includes(u))))
     let order=r(n).map(i=>(i+k)%n)
     function brute(E,S){
      let best=n,word=[]
      function rec(i){
        if(i===n){
         strings++
         best=Math.min(best,E.filter(([a,b])=>word[a]!==word[b]).length)
        }else for(let a of A[S[i]]){
         word[i]=a;rec(i+1)
        }
      }
      rec(0);checked++
      return best
     }
     for(let X of [[0,1,1],[0,1,0],[0,0,1,1],[0,1,2,1],[0,1,0,1],[0,1,2,1,2]]){
      let b=(X[0]===X[2]||X[0]===X[1])?null:[1,2]
      let [W,L,f]=audit(G,order,X,b,brute)
      if(!k){ok(L[0]===L[1][0]);ok(!W[0]||f===n)}
      trials++
     }
    }
   }
   return [trials,checked,strings]
 }
 return {material,pre,solve,ser,toys,fp}
})(hash)
function check(q){if(!q)throw Error('mismatch')}
function replay(){
 const record=read(join(__dirname,'expected.jsonl'),'utf8')
 check(hash(record)==='c9544fd3f760da92297913cdc03abb52e43f048dfe47a9af52262c8a2eaaa806')
 const p=core.pre(core.material())
 check(record.slice(0,record.indexOf('\n')+1)===core.ser(p))
 const output=core.solve(core.material())
 check(record===core.ser(p)+core.ser(output))
 return output
}
module.exports={core,replay}
if(require.main===module){
 const x=process.argv[2]
 check(['--toys','--full'].includes(x))
 const t=core.toys()
 check(core.ser(t)==="[144,240,64128]\n")
 console.log('PASS: toys', ...t)
 if(x==='--full'){
  const output=replay()
  console.log('PASS: exact record match')
  console.log(core.ser(output).trim())
 }
}
