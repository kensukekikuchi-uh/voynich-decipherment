'use strict'
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const hash=x=>crypto.createHash('sha256').update(x).digest('hex'),read=(...p)=>fs.readFileSync(path.join(__dirname,...p),'utf8')
const engine=(hash=>{
'use strict'
const ok=b=>{if(!b)throw Error("C206 mismatch")},sum=a=>a.reduce((x,y)=>x+y,0),count=a=>a.filter(Boolean).length,json=x=>JSON.stringify(x)
const globalMin=(Z,T,A)=>T===0?0:Math.max(1,A-(Z-T))
function minSupport(z,t,cap){
 let a=z.map(x=>Math.min(cap,x)).sort((x,y)=>y-x)
 const dp=[0,...Array(t).fill(Infinity)]
 for(let k of a)
  for(let j=t;j>0;j--)
   for(let take=1;take<=k&&take<=j;take++)
    dp[j]=Math.min(dp[j],dp[j-take]+1)
 let left=t,used=0
 for(let k of a)if(left&&k){used++;left-=Math.min(left,k)}
 let s=left?Infinity:used
 ok(dp[t]===s);return s
}
function tests(){
 let stats=[0,0,0,0,0]
 for(let n=1;n<=4;n++){
  let best=new Map()
  for(let seed=0;seed<4**n;seed++){
   let z=Array.from({length:n},(_,i)=>(seed>>2*i)&3),Z=sum(z),A=count(z)
   for(let cap of [1,2,Infinity]){
    let low=Array(Z+1).fill(Infinity)
    function go(i,t,s){
     if(i===n){stats[0]++;low[t]=Math.min(low[t],s);return}
     for(let b=0;b<=Math.min(z[i],cap);b++)go(i+1,t+b,s+(b>0))
    }
    go(0,0,0)
    for(let t=0;t<=Z;t++){
     stats[1]++
     let got=minSupport(z,t,cap)
     ok(got===low[t]&&got>=globalMin(Z,t,A))
     if(cap===Infinity){
      let key=[Z,A,t].join(',')
      best.set(key,Math.min(got,best.get(key)??Infinity))
     }
    }
   }
  }
  // Compare totals without the histogram. At most one bin needs >1 broad count.
  for(let [k,b]of best){
   let [Z,A,T]=k.split(',').map(Number)
   ok(b>=globalMin(Z,T,A));stats[2]++
   if(Z<=3||Z-A<=2){ok(b===globalMin(Z,T,A));stats[3]++}
  }
 }
 for(let n=1;n<=20;n++)for(let z=1;z<=24;z++)for(let a=1;a<=Math.min(z,n);a++)for(let t=0;t<=z;t++){
  let r=[z-a+1,...Array(a-1).fill(1)]
  let g=t===0?0:t<=r[0]?1:1+t-r[0]
  ok(g===globalMin(z,t,a));stats[4]++
 }
 return stats
}
function run(c100,c101,c115){
 const f=(s,h,i)=>{ok(hash(s)===h);return JSON.parse(s.split('\n')[i])}
 let p=f(c100,'ae81b570ced11d5371c30d5a84fe759c875cbab78efaddac5bd539561527c1aa',3)[0],g=JSON.parse(c100.split('\n')[2])
 let a=f(c101,'143472b87869140e051d5c5a589c1e422f0540b98a310e4f41597033cbd88522',1).W1
 let [,[M,I,J],starts]=f(c115,'1a19ade936a9714cae28ca1d2b202dfe769cbb5b39efbc960ba45ec4f82033cd',0)
 ok(M===I&&M===283&&J===276)
 const vol=a.slice(0,3).map(x=>{
  let [n,,,,z,t,u,v,,,hz,ht]=x
  let nums=b=>b.flatMap((ct,i)=>Array(ct).fill(i))
  let q=nums(hz),r=nums(ht)
  ok(n===q.length&&n===r.length&&sum(q)===z&&sum(r)===t&&count(q)===u&&count(r)===v)
  return [n,z,t,u,v,minSupport(q,t,Infinity),minSupport(q,t,5)]
 })
 const [N,Z,T,A,B,d,e]=vol[0].map((_,i)=>sum(vol.map(q=>q[i])))
 let last=a[3]
 ok(json([N,Z,T,A,B])===json([last[0],...last.slice(4,8)]))
 ok(N===359&&Z===398&&T===338&&A===358)
 const c=globalMin(Z,T,A)
 ok(c<=d&&d<=e&&e<=B)
 let out=[]
 for(let tag of ['ZL','IT','RF']){
  let key=tag+'L'+(tag==='IT'?'I0':'Z0')
  ok(starts[tag][2]===J&&starts[tag][3]===23&&g[key][2]===M&&g[key][1]===0)
  if(tag!=='RF')ok(json(p[key].slice(0,4))===json(p[tag+'LF0'].slice(0,4)))
  for(let mode of ['V','U']){
   let good=p[key][5]+(tag==='RF'?M-J:0)+(mode==='U'?g[key][5]:0)
   let minFree=Math.max(0,J-good),maxB=N-minFree,maxA=Math.min(N,maxB+Z-T)
   out.push([tag,mode,good,minFree,maxB,maxA,...[B,c,d,e].map(b=>Math.max(0,b-maxB))])
  }
 }
 // Count-only countermodel to identification by 359,398,338 alone.
 // 169 entries with exactly two pairs, 60 others with one broad-only, rest empty.
 ok(169+60<=N&&2*169===T&&T+60===Z)
 ok(out.filter(x=>x[1]==='V').every(x=>169<=x[4]&&B>x[4]))
 return json([[N,Z,T,A,B,Z-T,c],vol,out])+'\n'
}
return {run,tests}
})(hash)
const mode=process.argv[2]
if(!['--toys','--full'].includes(mode))throw Error('use --toys or --full')
const a=engine.tests()
if(JSON.stringify(a)!=='[21290,6654,294,124,59395]')throw Error('toy mismatch')
if(mode==='--toys')console.log('C206 synthetic checks OK')
else {
 const s=engine.run(read('..','c100-cohort','expected.jsonl'),read('..','c101-markers','expected.jsonl'),read('..','c115-editorial','expected.jsonl'))
 if(hash(s)!=='2a9eb9611ac22b8f5d5a4128002c09fe0826e6083af4d421e2ccd344b03012d8'||read('expected.jsonl')!==s)throw Error('C206 mismatch')
 console.log('C206 aggregate replay OK')
}
