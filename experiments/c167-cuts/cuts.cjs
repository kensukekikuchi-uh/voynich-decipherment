'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const dep=join(__dirname,'../c166-radius/radius.cjs')
if(hash(read(dep,'utf8'))!=='672a1e4bb81bc7345f993865338e341fd6d82f42b479b4a246e364cafdbdc68a')throw Error('previous code')
const old=require(dep),calc=(old=>{
 const {eq,fp,ser,distance}=old
 const check=(q,why='invalid')=>{if(!q)throw Error(why)}
 const span=n=>Array.from({length:n},(_,i)=>i)
 const rot=(s,k)=>s.slice(k)+s.slice(0,k)
 const rev=s=>[...s].reverse().join('')
 function panel(gaps,cap){
  let [x,y,z]=gaps,[Q,W]=cap
  check(x.length>=2&&Q>=2&&W>=2&&Q<=y.length&&W<=z.length)
  let U=span(y.length).map(k=>rot(y,k)), V=span(z.length).map(k=>rot(z,k))
  let turns=[]
  for(let [i,a]of U.entries())for(let [j,b]of V.entries()){
   turns.push([i,j,+(a.at(-1)===y.at(-1)&&b.at(-1)===z.at(-1)),+((!i||i>=Q)&&(!j||j>=W))])
  }
  let pre=[[y.length,z.length],cap,fp(turns),[turns.length,...[2,3].map(k=>turns.filter(t=>t[k]).length)]]
  return {pre,x,turns,A:U.map(t=>t.slice(-Q)),B:V.map(t=>t.slice(-W))}
 }
 // Old registration signs every admissible layout. Only the specified gaps are exposed here.
 function prepare(E,data,signatures){
  let panels=[2,0].map(mode=>{
   let choices=data[mode].filter(q=>q.is)
   check(choices.length===1)
   let {u,e,T}=choices[0]
   let gaps=u.filter((a,i)=>mode===0||i%2===0)
   let v=(mode?[0,2,4]:[0,1,2]).map(i=>E.slice(i?u[i-1][1]:0,u[i][0]))
   check(v[0].length===13&&v.every((q,i)=>q.endsWith(T[i]))&&gaps.length===3)
   return panel(v,T.slice(1).map(s=>s.length))
  })
  return {panels,pre:signatures.concat(panels.map(p=>p.pre))}
 }
 // Levenshtein final row. A free leading prefix lets the left output start later.
 // At j>=1 and with a nonempty source, any empty minimizer can be replaced by
 // the final single letter at cost <= the source length, so both outputs stay positive.
 function vector(x,y,free){
   let z=span(y.length+1).map(j=>free?0:j)
   for(let a of x){
    let old=z[0]++
    for(let j=1;j<=y.length;j++){
     let d=z[j]
     z[j]=Math.min(z[j-1]+1,d+1,old+(a!==y[j-1]))
     old=d
    }
   }
   return z
 }
 function costs(x,y){
  return span(x.length-1).map(k=>{
   let a=vector(x.slice(0,k+1),y,true),b=vector(rev(x.slice(k+1)),rev(y),false)
   let f=Infinity,t=Infinity
   for(let j=1;j<y.length;j++){
    let c=a[j],d=b[y.length-j]
    f=Math.min(f,Math.max(c,d));t=Math.min(t,c+d)
   }
   return [f,t]
  })
 }
 function atTurn(L,R){
  let best=U=>{let z=Math.min(...U);return [z,U.filter(x=>x===z).length]}
  return best(L.map(([f],k)=>Math.max(f,R[k][0]))).concat(best(L.map(([f,t],k)=>t+R[k][1])))
 }
 function array(p){
  let {A,B,x,turns}=p
  let L=A.map(y=>costs(x,y)),R=B.map(y=>costs(x,y))
  return turns.map(([i,j])=>atTurn(L[i],R[j]))
 }
 function solve({panels}){
  return panels.map(p=>{
   let z=array(p),observed=z[0]
   check(observed[0]===5,'old first')
   let stats=[null,2,3].map(s=>{
    let cells=z.filter((r,i)=>s===null||p.turns[i][s])
    return [cells.length,...[0,2].map(k=>{
     let y=cells.map(row=>row[k]),p=observed[k]
     let lo=y.filter(q=>q<p).length,same=y.filter(q=>q===p).length
     check(same>0)
     return [Math.min(...y),Math.max(...y),lo,same,y.length-lo-same,y.reduce((a,b)=>a+b,0),+(20*(lo+same)<=y.length)]
    })]
   })
   check(eq(stats.map(r=>r[0]),p.pre[3]))
   return [fp(z),observed,stats]
  })
 }
 function toys(){
  let n=0,ties=0,diffs=0,st=981
  let word=k=>span(k).map(()=>((st=(Math.imul(st,1664525)+1013904223)>>>0)>>>11)%2?'a':'b').join('')
  function brute(x,y,z){
   let a=Infinity,b=Infinity,F=[],T=[]
   function cuts(w){return span(w.length-1).flatMap(j=>span(j+1).map(k=>[w.slice(k,j+1),w.slice(j+1)]))}
   for(let i=1;i<x.length;i++){
    let l=x.slice(0,i),r=x.slice(i)
    let values=Y=>cuts(Y).map(([u,v])=>[distance(l,u),distance(r,v)])
    let L=values(y),R=values(z)
    for(let [a1,a2] of L)for(let [b1,b2]of R){
     let m=Math.max(a1,a2,b1,b2),t=a1+a2+b1+b2
     if(m<a){a=m;F=[]}if(m===a)F.push(i)
     if(t<b){b=t;T=[]}if(t===b)T.push(i)
    }
   }
   return [a,new Set(F).size,b,new Set(T).size]
  }
  for(let k=0;k<90;k++){
   let x=word(2+k%4),y=word(4+k%2),z=word(3+k%3)
   let c=2+k%(y.length-1),d=2+(3*k+1)%(z.length-1)
   let p=panel([x,y,z],[c,d]),v=array(p)
   check(p.pre[3][2]===(y.length-c+1)*(z.length-d+1))
   check(p.pre[3][1]===Array.from(y).filter(a=>a===y.at(-1)).length*Array.from(z).filter(a=>a===z.at(-1)).length)
   for(let [j,[i,l]]of p.turns.entries()){
    let r=brute(x,(y+y).slice(y.length+i-c,y.length+i),(z+z).slice(z.length+l-d,z.length+l))
    check(eq(v[j],r),'toy')
    ties+=+(r[1]>1);diffs+=+(r[1]!==r[3]);n++
   }
  }
  check(n&&ties&&diffs)
  return [n,ties,diffs]
 }
 return {toys,prepare,solve}
})(old.engine)
const {eq,fp,ser}=old.engine
function ck(v){if(!v)throw Error('invariant')}
function pinned(){
 let s=read(join(__dirname,'expected.jsonl'),'utf8')
 ck(hash(s)==='37cab09b5156084e86356589f86dbfecdd9389e55c15e0c82ea521c9ec499144')
 let [pre,score]=s.trimEnd().split('\n').map(l=>JSON.parse(l))
 ck(s===ser(pre)+ser(score)&&eq(pre.slice(0,2),old.pinned().map(fp)))
 ck(score.length===2&&pre.length===4)
 for(let [i,[sig,obs,stats]]of score.entries()){
  let [[m,n],[a,b],hash,sizes]=pre[i+2]
  ck(sizes[0]===m*n&&sizes[2]===(m-a+1)*(n-b+1))
  ck(sig.length===64&&hash.length===64&&stats.length===3&&obs[0]===5)
  ck(obs[1]>=1&&obs[3]>=1&&obs[1]<=12&&obs[3]<=12&&obs[2]>=5)
  for(let [j,[q,g,d]]of stats.entries()){
   ck(q===sizes[j])
   for(let [k,[mn,mx,l,r,u,sum,ok]]of [g,d].entries()){
    ck(mn<=obs[2*k]&&obs[2*k]<=mx&&r>=1&&q===l+r+u&&sum>=q*mn&&sum<=q*mx)
    ck(ok===+(20*(l+r)<=q))
   }
  }
 }
 return [pre,score]
}
module.exports={pinned,calc}
if(require.main===module){
 const x=process.argv[2]
 if(x==='--toys'){
  ck(eq(calc.toys(),[1620,775,779]))
  console.log('PASS: 1620 rotation/split checks.')
 }else{
  const [pre,score]=pinned()
  if(x!=='--aggregates'){
   let file=read(x,'utf8')
   function step(){
    let {H,E}=old.parse(file),u=old.engine.prepare(H,E),sign=[fp(u.pre),fp(old.engine.rows(u))]
    ck(eq(sign,pre.slice(0,2)))
    return calc.prepare(E,u.data,sign)
   }
   let p=step()
   ck(eq(pre,p.pre)&&eq(p,step()))
   ck(eq(calc.solve(p),score))
  }
  console.log('PASS: counts no worse under full rotations, max/total:',score.map(r=>r[2][0].slice(1).map(x=>x[2]+x[3])))
 }
}
