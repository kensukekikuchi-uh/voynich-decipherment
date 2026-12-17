'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const core=(hash=>{
'use strict'
function assert(x){if(!x)throw Error('C225 check')}
const ser=a=>JSON.stringify(a)+'\n',eq=(a,b)=>ser(a)===ser(b)
const sum=a=>a.reduce((x,y)=>x+y,0),span=n=>Array.from({length:n},(_,i)=>i)
const cmp=(a,b)=>{for(let j=0;j<a.length;j++)if(a[j]!==b[j])return a[j]-b[j];return 0}
const uniq=a=>Array.from(new Set(a.map(ser)),JSON.parse).sort(cmp)
const hist=v=>span(5).map(j=>v.filter(k=>k===j+1).length)
function profiles(m,C){
 let a=[],p=[]
 function step(total,count,k){
  if(count>total||count*5<total||k>5)return
  if(!count){a.push(hist(p));return}
  for(let d=k;d<=5&&d<=total;d++){
   p.push(d);step(total-d,count-1,d);p.pop()
  }
 }
 step(m,C,1)
 return a
}
// Each type of the occupied grid receives a distinct final spelling.
// Assign larger retained types first; within a size allocate counts,
// not names. Singleton source types may consume the singleton target
// bin but only if all other occupied types fit in at least size two.
function allocate(P,f,e){
 let T=f.slice(),Q=new Set()
 function visit(i,h,g){
  if(h>e)return
  if(i===-1){
   let w=sum(T.slice(1))
   assert(h+sum(T.map((k,j)=>k*(j+1)))===e)
   Q.add(ser([h,g,w]));return
  }
  if(!P[i]){visit(i-1,h,g);return}
  if(P[i]>sum(T.slice(i)))return
  function bin(j,left,cost,ng){
   if(cost>e)return
   if(!left){visit(i-1,cost,ng);return}
   if(j===5)return
   let lo=Math.max(0,left-sum(T.slice(j+1))),hi=Math.min(left,T[j])
   for(let u=lo;u<=hi;u++){
    T[j]-=u
    bin(j+1,left-u,cost+u*(j-i),ng+(i===j?0:u))
    T[j]+=u
   }
  }
  bin(i,P[i],h,g)
 }
 visit(4,0,0)
 return Array.from(Q,JSON.parse)
}
function solve(n,m,C,f,v){
 assert(n>=v&&v>=1&&sum(f.map((k,i)=>(i+1)*k))===n*m-1&&m-C<=4)
 let result=[]
 for(let p of profiles(m,C)){
  let z=Array(5).fill(0)
  function visit(k,left,lo,hi){
   if(k===5){
    if(left)return
    let P=p.map((x,j)=>x*n-z[j]+(z[j+1]||0))
    assert(P.every(x=>x>=0)&&sum(P.map((x,i)=>x*(i+1)))===n*m-v)
    for(let [h,g,w] of allocate(P,f,v-1))for(let d=lo;d<=hi;d++)
     result.push([v,...f.slice(1),...p.slice(1),...z,d,h,g,w])
    return
   }
   let w=p[k]*(k+1)
   for(let b=0;b<=(w?left:0);b++){
    z[k]=b
    visit(k+1,left-b,lo+ +(b>0),hi+Math.min(b,w))
   }
  }
  visit(0,v,0,0)
 }
 return uniq(result)
}
function checkSmall(n,m,C){
 // Directly enumerate all physical vacancy choices and all additions,
 // including canonical names for newly appearing types and every row
 // for the extras. Compare the attainability of the spanning upper bound.
 let ops=0,full=0,checks=0,seen=new Map()
 let b=Array(m).fill(0)
 function shapes(i,top){
  if(i===m){
   if(top!==C)return
   let sz=span(C).map(c=>b.filter(k=>k===c).length),p=hist(sz)
   let x=Array(n).fill(-1)
   function dfs(t){
    if(t<n){for(let j=-1;j<m;j++){x[t]=j;dfs(t+1)}return}
    let D=x.filter(j=>j>=0),v=D.length
    if(!v)return
    ops++
    let d=new Set(D).size,z=hist(D.map(j=>sz[b[j]]))
    let occ=span(n*C).map(i=>Array(n).fill(0))
    for(let i=0;i<n;i++)for(let j=0;j<m;j++)if(x[i]!==j)occ[i*C+b[j]][i]++
    occ=occ.filter(row=>sum(row));let grid=occ.map(sum)
    function add(k){
     if(k<v-1){
      let L=occ.length
      for(let j=0;j<=L;j++){
       if(j===L)occ.push(Array(n).fill(0))
       for(let row=0;row<n;row++){occ[j][row]++;add(k+1);occ[j][row]--}
       if(j===L)occ.pop()
      }
      return
     }
     full++
     let freq=occ.map(sum)
     if(freq.some(t=>t>5))return
     let f=hist(freq),h=sum(freq.slice(0,grid.length))-sum(grid)
     let g=grid.filter((x,i)=>x<freq[i]).length,w=freq.slice(grid.length).filter(x=>x>=2).length
     let cnt=occ.filter(row=>row.filter(x=>x>0).length>=2).length
     assert(cnt<=g+w)
     let key=ser([f,v]),sub=seen.get(key)
     if(!sub){sub=new Map();seen.set(key,sub)}
     let row=ser([v,...f.slice(1),...p.slice(1),...z,d,h,g,w])
     sub.set(row,Math.max(cnt,sub.get(row)??0))
    }
    add(0)
   }
   dfs(0);return
  }
  for(let j=0;j<=Math.min(top,C-1);j++){
   b[i]=j;shapes(i+1,Math.max(top,j+1))
  }
 }
 shapes(0,0)
 for(let t=1;t<n*m;t++)for(let f of profiles(n*m-1,t))for(let v=1;v<=n;v++){
  let M=seen.get(ser([f,v]))||new Map(),raw=Array.from(M.keys(),JSON.parse).sort(cmp)
  for(let a of raw)assert(M.get(ser(a))===a[16]+a[17])
  assert(eq(raw,solve(n,m,C,f,v)))
  checks++
 }
 return [ops,full,checks,seen.size]
}
function tests(){
 let out=[]
 for(let [n,m] of [[2,2],[2,4],[3,2],[3,3]])for(let c=1;c<=m;c++)out.push(checkSmall(n,m,c))
 return [out.length,...span(4).map(j=>sum(out.map(t=>t[j])))]
}
function prep(prior){
 assert(hash(prior)==='b146afc134f8b2e67069feb2276edb7f29e7d4cc89b96bd6465a55fb0375254a')
 let [m,D]=JSON.parse(prior)
 for(let [v,n,a,b,c,d,Q] of D){
  assert(n===238&&(v===9||v===10)&&Q.every(([r,s])=>r===10&&s===26))
  assert(2*a+3*b+4*c+5*d===61)
 }
 let x=m.filter(z=>z[0]==='C')
 assert(x.every(r=>D.filter(a=>a[0]===r[1]).length===r[2]))
 return D
}
function run(D){
 let all=[]
 for(let [v,n,a,b,c,d,Q] of D){
  let T=solve(10,30,26,[n,a,b,c,d],v)
  assert(eq(uniq(T.map(row=>[10,26,row[14],row[15]])),Q))
  assert(T.every(row=>row.length===18))
  all.push(...T)
 }
 assert(all.length===uniq(all).length)
 return ser(uniq(all))
}
return {prep,run,tests}
})(hash)
const check=x=>{if(!x)throw Error('C225 mismatch')}
const mode=process.argv[2]
check(['--toys','--full'].includes(mode))
check(JSON.stringify(core.tests())==='[11,743,51784,320,83]')
if(mode==='--full'){
 const first=raw(['..','c222-separation','expected.jsonl'])
 const input=core.prep(first)
 check(hash(JSON.stringify(input)+'\n')==='549f598178200318cdc432e2de4574b9f8d784213192ecd3b82baa8e02bd3fbe')
 const out=core.run(input)
 check(hash(out)==='0a421ab8ce3c6c3e55caa713473b1b15c48512aa9d1a7d1cd1e4ec0d764b335e'&&raw(['expected.jsonl'])===out)
}
console.log('C225: checks passed',mode)
