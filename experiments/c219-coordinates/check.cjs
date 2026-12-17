'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const core=(hash=>{
'use strict'
const ok=x=>{if(!x)throw Error('C219 check')}
const seq=n=>Array.from({length:n},(_,i)=>i)
const sum=v=>v.reduce((x,y)=>x+y,0)
const ser=x=>JSON.stringify(x)+'\n'
const order=(x,y)=>{for(let i=0;i<x.length;i++)if(x[i]!==y[i])return x[i]-y[i];return 0}
function partitions(n){
 let buf=[],p=[]
 function visit(left,lo){
  if(!left){buf.push(p.slice());return}
  for(let t=lo;t<=left;t++){p.push(t);visit(left-t,t);p.pop()}
 }
 visit(n,1)
 let a=[1,...Array(n).fill(0)]
 for(let j=1;j<=n;j++)for(let i=j;i<=n;i++)a[i]+=a[i-j]
 ok(buf.length===a[n])
 return buf
}
// [number of types, frequencies 1..5]. Larger types need no distinction.
function profile(p){
 let a=[p.length,0,0,0,0,0]
 for(let x of p)if(x<=5)a[x]++
 return a
}
function prod(a,b){
 return [a[0]*b[0],a[1]*b[1],a[2]*b[1]+a[1]*b[2],
 a[3]*b[1]+a[1]*b[3],a[4]*b[1]+a[2]*b[2]+a[1]*b[4],a[5]*b[1]+a[1]*b[5]]
}
function one(a,k){
 let b=[a[1]>0?-1:null,a[2]>0?1:null,a[0]>a[1]+a[2]?0:null]
 return Math.min(...b.filter(x=>x!==null).map(x=>Math.abs(a[1]+x-k)))
}
function cost(a,v){
 let overlap=0,x=a[0],y=sum(v),loss=1,n=0
 for(let j=1;j<=5;j++){
  n+=v[j-1]*j
  overlap+=Math.min(x,y)
  if(a[j]>0&&x>y)loss=0
  x-=a[j];y-=v[j-1]
 }
 if(x)loss=0
 return n-overlap+loss
}
function tests(){
 let matches=0,checks=0,dels=0
 for(let m=1;m<=6;m++)for(let n=1;m*n<=6;n++){
  for(let p of partitions(m))for(let q of partitions(n)){
   let b=p.flatMap(i=>q.map(j=>i*j)),a=prod(profile(p),profile(q))
   ok(ser(a)===ser(profile(b)))
   for(let targets of partitions(m*n-1)){
    let k=0,t=Infinity,h=Infinity
    for(let val of b){
     let u=b.slice();u[u.indexOf(val)]--;dels++
     h=Math.min(h,Math.abs(profile(u)[1]-profile(targets)[1]))
     let w=targets.slice();while(w.length<u.length)w.push(0)
     function attempt(i,g){
      if(i===u.length){k=Math.max(k,g);matches++;return}
      for(let j=i;j<w.length;j++){
       let z=w[j];w[j]=w[i];w[i]=z
       attempt(i+1,g+Math.min(u[i],z))
       w[i]=w[j];w[j]=z
      }
     }
     attempt(0,0)
    }
    ok(cost(a,profile(targets).slice(1))===m*n-1-k)
    ok(one(a,profile(targets)[1])===h);checks++
   }
  }
 }
 return [checks,dels,matches]
}
function prep(first,second){
 ok(hash(first)==='a48e94184d3f2920af2635baa91bc88348c228160503ffcaac0b738631c6c5b5')
 ok(hash(second)==='9a78438d33531009d6c1e16d24a9abbdc06210946c6ca947a90364ee2682a779')
 let [B,,,J]=JSON.parse(first),C=J.map(x=>x[0]),A=[]
 let [,,L]=second.trim().split('\n').map(JSON.parse)
 ok(ser(L)===ser(['zodiac',10,299,238,300,1,null]))
 for(let a=0;a<=30;a++)for(let b=0;b<=20;b++)for(let c=0;c<=15;c++){
  let d=(61-2*a-3*b-4*c)/5
  if(Number.isInteger(d)&&d>0)A.push([238,a,b,c,d])
 }
 ok(B.length===52&&C.length===2)
 for(let [V,T] of [[B,A],[C,B]]){
  let S=new Set(T.map(ser));ok(V.every(x=>S.delete(ser(x))))
 }
 return [A,B,C]
}
function run(fams){
 let out=[]
 for(let [m,n] of [[10,30],[20,15]]){
  let p=partitions(m).map(profile),q=partitions(n).map(profile)
  for(let rule of ['free','row','col','both']){
   let X=new Map(),cnt=0,h=Infinity
   for(let a of p)for(let b of q){
    if((rule==='row'||rule==='both')&&a[0]!==m)continue
    if((rule==='col'||rule==='both')&&b[0]!==n)continue
    let A=prod(a,b)
    X.set(String(A),A);cnt++
   }
   for(let A of X.values())h=Math.min(h,one(A,238))
   let score=new Map()
   let L=fams.map(V=>{
    let e=V.map(v=>{
     let key=String(v)
     if(!score.has(key)){
      let z=300
      for(let a of X.values())z=Math.min(z,cost(a,v))
      ok(z>=0&&z<=299)
      score.set(key,z)
     }
     return [...v,score.get(key)]
    }).sort(order)
    let a=e.map(x=>x[5])
    return [a.length,Math.min(...a),Math.max(...a),hash(ser(e))]
   })
   out.push([m,n,rule,cnt,h,L])
  }
 }
 return ser(out)
}
return {prep,run,tests}
})(hash)
const check=x=>{if(!x)throw Error('C219 mismatch')}
const mode=process.argv[2]
check(['--toys','--full'].includes(mode))
check(JSON.stringify(core.tests())==='[367,1072,148479]')
if(mode==='--full'){
 const first=raw(['..','c212-ranks','expected.jsonl'])
 const second=raw(['..','c214-degrees','expected.jsonl'])
 const input=core.prep(first,second)
 check(hash(JSON.stringify(input)+'\n')==='7f8cb0ba983f2a7dcfffbbbb5afd0ea5f45157759625f4f269bbf0dacd1f581a')
 const out=core.run(input)
 check(hash(out)==='b6d207967ab8b5a835298df1f3cdd29a4abe9a29a6198cc6f8df25fae3b255e5'&&raw(['expected.jsonl'])===out)
}
console.log('C219: checks passed',mode)
