'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const core=(hash=>{
 const ser=x=>JSON.stringify(x)+'\n',check=(x)=>{if(!x)throw Error('constraint')},eq=(x,y)=>ser(x)===ser(y)
 const seq=(a,b)=>Array.from({length:b-a+1},(_,i)=>i+a),M=[1,29,31],Y=[2,10,17]
 function choices(n,k,i=1){
  if(!k)return [[]]
  return seq(i,n-k).flatMap(j=>choices(n,k-1,j+1).map(v=>[j,...v]))
 }
 // The five visible numbered lines cannot have a restart between them.
 function cuts(n,b,l){
  return choices(n,b).filter(c=>c.every(z=>z===1||z>l))
 }
 function offsets(m,l){return seq(0,l-1).filter(r=>(m>>r)&1)}
 function basis(t,m,l=5,Y0=Y){
   return offsets(m,l).map(r=>Y0.map(y=>y+r<t?y+r+1:y+r===t?0:y+r))
 }
 function admiss(n,l,m,U){
  return seq(l+1,n).filter(t=>!basis(t,m,l,U).flat().includes(0))
 }
 function val(p,c,i){
   let last=1
   for(const j of c)if(j<i)last=j
   return 1+(i-last-1)%p
 }
 function ok(p,c,R){return R.every(L=>L.every(j=>val(p,c,j)===val(p,c,L[0])))}
 function direct(n,l,p,c,t,m,U){
  const D=[0,p]
  for(let j=2;j<=n;j++)D.push(c.includes(j-1)?1:1+D.at(-1)%p)
  if(!eq(D.slice(2,l+2),seq(1,l)))return false
  const H=seq(2,n); H.splice(t-1,0,0)
  return offsets(m,l).every(r=>{
    let a=U.map(x=>D[H[x+r-1]])
    return !a.includes(0)&&new Set(a).size===1
  })
 }
 function toys(){
  let N=0,F=0
  for(let [n,l,U]of [[7,1,[2,3,6]],[8,2,[2,5,7]],[10,3,[2,5,8]]])
   for(let b=0;b<=2;b++)for(let c of choices(n,b))for(let p=l;p<=n+1;p++)
    for(let m=0;m<1<<l;m++)for(let t=l+1;t<=n;t++){
     let q=direct(n,l,p,c,t,m,U)
     let R=basis(t,m,l,U)
     check(q===(c.every(j=>j===1||j>l)&&!R.flat().includes(0)&&ok(p,c,R)))
     N++;F+=+q
    }
  return [N,F]
 }
 function pre(){return [seq(0,2).map(b=>cuts(26,b,5).length),21,M.map(m=>admiss(26,5,m,Y).length)]}
 function solve(P){
  check(eq(P,pre()))
  const out=[]
  for(const m of M)for(let p=5;p<=26;p++){
   const T=admiss(26,5,m,Y),maps=T.map(t=>[t,basis(t,m)])
   const continuous=maps.filter(([t,R])=>R.every(L=>L.slice(1).every(i=>(i-L[0])%p===0))).map(([t])=>t)
   for(let b=0;b<=2;b++){
    let A=[],B=[]
    for(const c of cuts(26,b,5)){
     let Q=maps.filter(([t,R])=>ok(p,c,R)).map(([t])=>t)
     let directQ=seq(6,26).filter(t=>direct(26,5,p,c,t,m,Y))
     check(eq(Q,directQ))
     if(c.every(j=>(j-1)%p===0))check(eq(Q,continuous))
     if(Q.length){B.push([c,Q]);for(let t of Q)A.push([t,c])}
    }
    A.sort(([t],[u])=>t-u)
    out.push([m,p,b,A.length,hash(ser(A)),B])
   }
  }
  check(out.length===198)
  return out
 }
 return {pre,solve,toys,ser}
})(hash)
function check(q){if(!q)throw Error('mismatch')}
function replay(){
 const record=read(join(__dirname,'expected.jsonl'),'utf8')
 check(hash(record)==='3ec71b8eee2ab621a1b15f5f37766a8b77fc2227632bc85742eb75b70e1f9c00')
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
 check(core.ser(t)==="[30864,4221]\n")
 console.log('PASS: toys', ...t)
 if(x==='--full'){
  const output=replay()
  console.log('PASS: exact record match')
  console.log(core.ser(output).trim())
 }
}
