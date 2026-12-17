'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const core=(hash=>{
'use strict'
const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),ok=x=>{if(!x)throw Error('C208 mismatch')}
const add=v=>v.reduce((a,b)=>a+b,0n),r=n=>Array.from({length:n},(_,i)=>i)
function law(n,k){
 let a=[1n]
 for(let j=0;j<n;j++){
  const b=Array(Math.min(k,j+1)+1).fill(0n)
  a.forEach((v,i)=>{
   b[i]+=BigInt(i)*v
   if(i<k)b[i+1]+=BigInt(k-i)*v
  })
  a=b
 }
 ok(add(a)===BigInt(k)**BigInt(n));return a
}
function combine(a,b){
 let o=Array(a.length+b.length-1).fill(0n)
 for(let i=0;i<a.length;i++)if(a[i])for(let j=0;j<b.length;j++)if(b[j])o[i+j]+=a[i]*b[j]
 return o
}
function upper(n,k,m){
 const x=Math.floor(n/m),t=n%m,a=law(x,k),b=t?law(x+1,k):null
 let w=[1n];for(let i=0;i<m;i++)w=combine(w,i<t?b:a)
 ok(add(w)===BigInt(k)**BigInt(n))
 return w
}
function checkCDF(a,b){
 let A=add(a),B=add(b),l=0n,h=0n
 ok(A>0n&&B>0n)
 for(let i=Math.max(a.length,b.length)-1;i>=0;i--){
  l+=a[i]??0n;h+=b[i]??0n
  ok(l*B<=h*A)
 }
}
function stat(p,q,stamp=true){
 let S=new Map()
 for(let [j,m]of p)S.set(j,(S.get(j)||0)+m)
 for(let [j,m]of q)S.set(j,(S.get(j)||0)+m)
 return [S.size,[...S.values()].filter(m=>m===1).length]
}
function attain(n,s,np,sp,d,u,o,b,h,f){
 // A frequency vector only; numeric IDs below have no manuscript meaning.
 const dp=u+o-d
 const layout=(N,S,D,base)=>{
  let m=N-S,c=D-S;ok(c>0&&m>=2*c)
  return r(S).map(i=>[base+i,1]).concat(r(c).map(i=>[base+S+i,Math.floor(m/c)+(i<m%c?1:0)]))
 }
 let a=layout(n,s,d,0),z=layout(np,sp,dp,n)
 for(let j=0;j<b;j++)z[j][0]=a[j][0]
 for(let j=0;j<h;j++)z[sp+j][0]=a[b+j][0]
 for(let j=0;j<o-b-h;j++)z[sp+h+j][0]=a[s+j][0]
 ok(eq(stat(a,[]),[d,s])&&eq(stat([],z),[dp,sp])&&eq(stat(a,z),[u,f]))
 const b1=new Map(a),b2=new Map(z),common=[...b1.keys()].filter(x=>b2.has(x))
 ok(common.length===o&&common.filter(x=>b1.get(x)===1&&b2.get(x)===1).length===b&&common.filter(x=>(b1.get(x)===1)!==(b2.get(x)===1)).length===h)
}
function tests(){
 // Independent enumeration of toy ordered arrays, including zero weight,
 // unequal box masses, overlapping role sets, empty and imbalanced loads.
 let allocations=0,arrays=0,cdfs=0,minors=0
 for(let k=1;k<=3;k++)for(let m=1;m<=3;m++)for(let n=0;n<=6;n++){
  let best=upper(n,k,m),den=add(best)
  const go=(i,left,group)=>{
   if(i<m-1){for(let q=0;q<=left;q++)go(i+1,left-q,group.concat(Array(q).fill(i)));return}
   group=group.concat(Array(left).fill(i));allocations++
   let w=r(m).map(h=>r(k).map(z=>BigInt((h+z+1)%4+(z===0?1:0))))
   let ways=r(4).map(()=>r(n+1).map(()=>0n))
   for(let k0=0;k0<k**n;k0++){
    let c=k0,v=1n,sep=new Set(),shared=new Set()
    for(let h of group){
     let z=c%k;c=Math.floor(c/k)
     v*=w[h][z];sep.add(h*k+z);shared.add(z===0?0:h*k+z)
    }
    arrays++
    ways[0][sep.size]++;ways[1][sep.size]+=v
    ways[2][shared.size]++;ways[3][shared.size]+=v
   }
   for(let counts of ways){checkCDF(counts,best);cdfs++}
   ok(add(ways[0])===den)
   let sizes=r(m).map(g=>group.filter(j=>j===g).length)
   if(Math.max(...sizes)-Math.min(...sizes)<=1)
    ok(ways[0].every((v,i)=>v===(best[i]||0n)))
  }
  go(0,n,[]);checkCDF(best,upper(n,k+1,m))
 }
 for(let k=1;k<=8;k++){
  let rows=r(11).map(n=>law(n,k))
  for(let y=0;y<11;y++)for(let x=y+1;x<11;x++)for(let i=0;i<k;i++)for(let j=i+1;j<=k;j++){
   let v=(q,g)=>rows[q][g]||0n
   ok(v(y,i)*v(x,j)>=v(x,i)*v(y,j));minors++
  }
 }
 return [allocations,arrays,cdfs,minors]
}
function run(raw){
 ok(hash(raw)==='88978dbf11584c6971ca18176a1c787d0172d348758a0e6d5d81403de3681f9d')
 const [n,nq,np,total,u,o,s,sp,b,h,f]=JSON.parse(raw.trim().split('\n')[2])
 ok(total===n+np&&n>s&&s+sp-2*b-h===f)
 const hi=(N,S)=>S+Math.floor((N-S)/2)
 let a=hi(np,sp),z=hi(nq,sp),d=u+o-a,D=hi(n,s)
 ok(a===z&&d>=s+1&&d<=D)
 for(let N of [np,nq])for(let y=d;y<=D;y++)attain(n,s,N,sp,y,u,o,b,h,f)
 let rows=[]
 for(let m of [30,15,10,7]){
  let map=new Map()
  for(let target of [s+1,d]){
   function tail(k){
    if(!map.has(k))map.set(k,upper(n,k,m))
    const v=map.get(k),den=add(v),p=add(v.slice(target))
    ok(den===BigInt(k)**BigInt(n));return [p,den]
   }
   const low=k=>{const [p,q]=tail(k);return p*200n<=q}
   let l=1,g=2;ok(low(l))
   while(low(g)){l=g;g*=2;ok(g<=8192)}
   while(g-l>1){
    const k=(l+g)>>1
    if(low(k))l=k;else g=k
   }
   ok(low(l)&&!low(l+1))
   const stamp=k=>{
    let [p,q]=tail(k)
    return [hash(String(p)+'\n'),hash(String(q)+'\n'),Number((p*1000000000000n)/q)]
   }
   rows.push([m,target,Math.ceil(target/m),[1,2,4,8].map(k=>Math.max(0,target-m*k)),l,stamp(l),stamp(l+1)])
  }
 }
 return JSON.stringify([[n,s,s+1,d,D,a,z],rows])+'\n'
}
return {run,tests}
})(hash)

const check=x=>{if(!x)throw Error('C208 mismatch')}
const mode=process.argv[2]
check(['--toys','--full'].includes(mode))
check(JSON.stringify(core.tests())==='[357,39095,1428,6600]')
if(mode==='--full'){
 const out=core.run(raw(['..','c202-labels','expected.jsonl']))
 check(hash(out)==='d2b933ae5afb9befc52811f7242f5d440285988e7efa26322ef8981b976fafd5'&&raw(['expected.jsonl'])===out)
}
console.log('C208: checks passed',mode)
