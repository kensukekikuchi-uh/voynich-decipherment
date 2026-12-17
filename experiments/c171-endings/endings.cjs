'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const core=(hash=>{
 const ok=(b,s='invalid')=>{if(!b)throw Error(s)}
 const range=n=>Array.from({length:n},(_,i)=>i),sum=x=>x.reduce((a,b)=>a+b,0)
 const ser=x=>JSON.stringify(x)+'\n',fp=x=>hash(ser(x)),eq=(x,y)=>ser(x)===ser(y)
 const uniq=x=>[...new Set(x)].sort()
 function parse(text){
  text=text.replace(/\r/g,'').replace(/^[ \t]*L\d+:[ \t]*/gm,'')
  ok(text.includes('Handoff Document')&&text.includes('Léon Fernando Vlegels')&&text.includes('1–11 (2026)'),'reference')
  function table(section,end,count){
   let a=text.indexOf(section),z=text.indexOf(end,a)
   ok(a>=0&&z>a,'heading')
   let rows=[]
   for(let line of text.slice(a,z).split('\n')){
    const m=line.trim().match(/^\|?\s*([a-z]+)\s*\|\s*([0-9]+)×\s*\|\s*([a-z ]+?)\s*\|/)
    if(m)rows.push([m[1],Number(m[2]),m[3].replace(/ +/g,' ')])
   }
   ok(rows.length===count&&uniq(rows.map(x=>x[0])).length===count,'missing/duplicate')
   return rows
  }
  let Q=table('qok-paradigm (','stare paradigm (',8),T=table('stare paradigm (','Document hypothesis',10)
  ok(Q.filter(x=>x[2].includes(' ')).length===2&&T.every(x=>!x[2].includes(' ')))
  return [Q,T]
 }
 function cut(word,pref){
   ok(word.startsWith(pref)&&word.length>pref.length,'root')
   return word.slice(pref.length).replace(/ /g,'')
 }
 const roots=['acc','occhi']
 function transform([x,n,y],T){
  let i=T?+x.startsWith('qot'):+y.startsWith(roots[1])
  let a=T?['ot','qot'][i]:'qok',b=T?['st','ost'][i]:roots[i]
  return {x:cut(x,a),y:cut(y,b),i,n}
 }
 function TE(x){return cut(x,x.startsWith('qot')?'qot':'ot')}
 function predict(source,targets){
   return targets.map(x=>uniq(source.filter(v=>v.x===x).map(v=>v.y)))
 }
 function plan([Q,T]){
   let a=T.map(u=>transform(u,true)), b=Q.map(u=>transform(u,false))
   let P=predict(a,Q.map(u=>cut(u[0],'qok'))),R=predict(b,T.map(u=>TE(u[0])))
   let pre=[fp(Q),fp(T),[Q,T].map(rows=>sum(rows.map(x=>x[1]))),fp([P,R])]
   return {a,b,P,R,pre}
 }
 function metrics(rows,Y){
  ok(rows.length===Y.length)
  let out=Array(10).fill(0)
  for(let [j,{y,n}]of rows.entries()){
   let size=Y[j].length,hit=Y[j].includes(y)
   ok(size===new Set(Y[j]).size)
   let u=[1,+(size>0),size,+(size>1),+hit,+(hit&&size===1),n,size?n:0,hit?n:0,hit&&size===1?n:0]
   u.forEach((k,i)=>out[i]+=k)
  }
  // Cross-check by a separate filter per column.
  let A=rows.map((v,i)=>[v.n,new Set(Y[i]),v.y])
  let types=f=>A.filter(f).length,mass=f=>sum(A.filter(f).map(x=>x[0]))
  let any=([n,S])=>S.size>0,mult=([n,S])=>S.size>1
  let found=([n,S,y])=>S.has(y),sure=([n,S,y])=>S.size===1&&S.has(y)
  ok(eq(out,[A.length,types(any),sum(A.map(x=>x[1].size)),types(mult),types(found),types(sure),mass(()=>true),mass(any),mass(found),mass(sure)]))
  return out
 }
 function models(b,P){
  let targets=b.map(u=>({n:u.n,y:roots[u.i]+u.y}))
  return [-1,0,1,2].map(h=>metrics(targets,
   P.map((w,i)=>uniq(w.flatMap(x=>(h===2?roots:[roots[h===-1?b[i].i:h]]).map(t=>t+x))))))
 }
 function distribution(b,P){
  let n=b.length,keys=range(6).map(k=>b.map(u=>[0,u.i,u.y.length,u.i+':'+u.y.length,u.x.length,u.x.length+':'+u.y.length][k]))
  let scored=b.map((u,i)=>b.map(w=>+P[i].includes(w.y)))
  let got=sum(b.map((u,i)=>scored[i][i]))
  return keys.map(K=>{
   let zero=()=>Array(n+1).fill(0)
   let brute=zero(),seen=new Set()
   function walk(i,r){
    if(i===n){brute[r]++;return}
    for(let j=0;j<n;j++)if(K[j]===K[i]&&!seen.has(j)){
      seen.add(j);walk(i+1,r+scored[i][j]);seen.delete(j)
    }
   }
   walk(0,0)
   let V=range(1<<n).map(zero);V[0][0]=1
   // Match a fixed source index to a still free target position.
   for(let mask=0;mask<(1<<n)-1;mask++){
    let j=range(n).filter(i=>mask&(1<<i)).length
    for(let i=0;i<n;i++)if(!(mask&(1<<i))&&K[i]===K[j]){
      const a=+P[i].some(y=>y===b[j].y)
      for(let k=0;k<=j;k++)V[mask+(1<<i)][k+a]+=V[mask][k]
    }
   }
   let m=1
   for(let k of new Set(K))for(let i=2;i<=K.filter(z=>z===k).length;i++)m*=i
   let M=brute.findLastIndex(x=>x>0),upper=sum(brute.slice(got))
   ok(eq(brute,V.at(-1))&&sum(brute)===m&&brute[got]>0,'permutation')
   return [m,brute,M,brute[M],upper,+(20*upper<=m)]
  })
 }
 function score171({a,b,P,R}){
   let h=distribution(b,P)
   return [[metrics(b,P),metrics(a,R)],models(b,P),h,+(h[0][5]&&h[3][5])]
 }
 function toys(){
  let A=[['qoka',3,'accd'],['qokb',2,'occhi ee'],['qokc',4,'accd'],['qokd',1,'occhifh']]
  let B=[['ota',5,'std'],['otb',7,'stee'],['qota',4,'osth'],['otc',1,'std'],['otx',1,'stj']]
  let {a,b,P,R}=plan([A,B])
  ok(eq(P,[['d','h'],['ee'],['d'],[]])&&eq(R,[['d'],['ee'],['d'],['d'],[]]))
  ok(eq(metrics(b,P),[4,3,4,1,3,2,10,9,9,6]))
  ok(eq(metrics(a,R),[5,4,4,0,3,3,18,17,13,13]))
  ok(eq(models(b,P).map(x=>x[4]),[3,2,1,3]))
  ok(eq(TE('qotx'),TE('otx')))
  let mixed=[...A];mixed[0]=['qoka',3,'occhia'];ok(eq(plan([mixed,B]).P,P))
  let d=distribution(b,P)
  ok(eq(d.map(u=>u[0]),[24,4,4,4,24,4]))
  ok(d[0][3]===2&&d[0][2]===3&&d[0][4]===2)
  for(let n=1;n<=7;n++)for(let t=0;t<4;t++){
    let Y=range(n).map(i=>({i:i%2,x:'c'.repeat(1+i%3),y:'q'.repeat(1+(i+t)%2)}))
    let q=Y.map((v,i)=>t===0?[]:t===1?['q']:t===2?['q','qq']:[v.y])
    let tab=distribution(Y,q)
    if(t===0||t===2)ok(tab.every(v=>v[3]===v[0]&&v[4]===v[0]))
  }
  return [29,174,2]
 }
 return {plan,score171,toys,parse,ok,eq,fp,ser}
})(hash)
const {ok,eq,fp,ser}=core
function pinned(){
 const v=read(join(__dirname,'expected.jsonl'),'utf8')
 ok(hash(v)==='1b66d3092cfb177bd687220151d80b933268af2be8ad44544297a9c906d2e0b3','digest')
 let [p,s]=v.trimEnd().split('\n').map(JSON.parse)
 ok(v===ser(p)+ser(s))
 let [groups,sizes,rows,flag]=s
 ok(p[2].length===2&&groups.length===2&&sizes.length===4&&rows.length===6)
 for(let i of [0,1,3])ok(/^[a-f0-9]{64}$/.test(p[i]))
 function bounds(x,k){
  const [n,a,b,c,m,d,w,g,h,s]=x
  ok(x.length===10&&x.every(z=>Number.isInteger(z)&&z>=0))
  ok(n===[8,10][k]&&w===p[2][k]&&a<=n&&a+c<=b&&c<=a&&m<=a&&d<=m&&d<=a-c&&m-d<=c)
  ok(g<=w&&h<=g&&s<=h&&h>=m&&s>=d)
 }
 groups.forEach(bounds);sizes.forEach(x=>bounds(x,0))
 ok(ser(groups[0])===ser(sizes[0]))
 ok(sizes[1][4]+sizes[2][4]===sizes[0][4]&&sizes[3][2]===2*sizes[0][2])
 ok(sizes[1][8]+sizes[2][8]===sizes[0][8]&&sizes[3][4]===sizes[0][4]&&sizes[3][8]===sizes[0][8])
 const sum=x=>x.reduce((a,b)=>a+b,0)
 let T=groups[0][4]
 ok(rows[0][0]===40320)
 for(let [n,H,M,b,u,g]of rows){
   ok(H.length===9&&n===sum(H)&&H[T]>0&&H[M]===b&&b>0&&sum(H.slice(M+1))===0)
   ok(u===sum(H.slice(T))&&g===+(u*20<=n))
 }
 ok(flag===+(rows[0][5]&&rows[3][5]))
 // Each constrained cell of an 8 x 8 assignment occurs in 7! permutations.
 ok(sum(rows[0][1].map((f,k)=>k*f))===5040*T)
 ok(rows[3][0]===2&&rows[3][3]===1)
 return [p,s]
}
module.exports={core,pinned}
if(require.main===module){
 const [x]=process.argv.slice(2)
 if(x==='--toys'){
  ok(eq(core.toys(),[29,174,2]))
  console.log('PASS: candidate sets and 174 assignment histograms')
 }else{
  const [pre,score]=pinned()
  if(x!=='--aggregates'){
   ok(x,'provide the authorized published handoff as visible text')
   const t=read(x,'utf8')
   const a=core.plan(core.parse(t))
   ok(eq(pre,a.pre),'input and predictions')
   const b=core.plan(core.parse(t))
   ok(eq(a,b)&&eq(score,core.score171(b)))
  }
  console.log('PASS: supported Q rows and exact completions',score[0][0][1],score[0][0][4])
 }
}
