'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const core=(hash=>{
'use strict'
const assert=x=>{if(!x)throw Error('C223 mismatch')}
const ser=x=>JSON.stringify(x)+'\n',eq=(x,y)=>ser(x)===ser(y)
const idx=n=>Array.from({length:n},(_,i)=>i)
const sum=a=>a.reduce((x,y)=>x+y,0)
function cmp(a,b){for(let j=0;j<a.length;j++)if(a[j]!==b[j])return a[j]-b[j];return 0}
const ones=x=>x.filter(z=>z===1).length
const val=(s,n)=>n? s>=2*n:s===0
// Multisets of d frequencies taken from r repeated B types
// with total repeated mass b and with optional known spectrum.
function choose(d,r,b,known){
 let out=[],p=[]
 function rec(left,lo,k){
  if(k===0){if(val(left,r-d))out.push(p.slice());return}
  let top=Math.floor((left-2*(r-d))/k)
  for(let j=lo;j<=top;j++){
   if(known&&p.filter(t=>t===j).length>=(known[j-1]||0))continue
   p.push(j);rec(left-j,j,k-1);p.pop()
  }
 }
 rec(b,2,d)
 return out
}
// u types combined, t shared, g singletons on both sides,
// j singletons on one side only. Singletons within a side ma, mb.
function build({na,nb,ma,mb,u,t,g,j},marginals=null,add=-1){
 let out=new Set(),s=t-g-j,a=na-ma,b=nb-mb
 assert(s>=0&&t>0)
 if(marginals)for(let [A,B] of marginals){
  assert(A[0]===ma&&B[0]===mb&&sum(A)+sum(B)===u+t)
  assert([A,B].every((v,k)=>sum(v.map((x,l)=>(l+1)*x))===(k===0?na:nb)))
 }
 for(let [A,B] of marginals||[[null,null]]){
  for(let rb=0;rb<=Math.floor(b/2);rb++){
   let ra=u+t-ma-mb-rb
   if(ra<0||!val(a,ra)||!val(b,rb)||A&&(sum(B)!==rb+mb||sum(A)!==ra+ma))continue
   for(let z=0;z<=j;z++){
    // z of the j have a singleton on A but a repeated type on B.
    let sa=g+z,sb=g+j-z,da=s+j-z,db=s+z
    if(ma<sa||mb<sb||ra<da||rb<db)continue
    if(add===4&&ma===sa||add===5&&ra===da)continue
    for(let q of choose(db,rb,b,B)){
     let v=Array(sb+(add===4||add===5?1:0)).fill(1).concat(q)
     assert(v.length===t+ +(add===4||add===5))
     out.add(ser(v))
    }
   }
  }
 }
 return Array.from(out,JSON.parse).sort(cmp)
}
function minima(v,cap,distinct){
 let t=v.length
 if(distinct)return t-Math.min(ones(v),cap)
 let i=0
 for(;i<t&&v[i]<=cap;i++)cap-=v[i]
 return t-i
}
function record(tag,vectors){
 let len=vectors[0].length
 assert(vectors.every(x=>x.length===len))
 let bounds=f=>[Math.min(...vectors.map(f)),Math.max(...vectors.map(f))]
 let curve=b=>idx(33).map(c=>Math.min(...vectors.map(v=>minima(v,c,b))))
 return [tag,vectors.length,hash(ser(vectors)),len,bounds(sum),bounds(ones),curve(false),curve(true)]
}
function tests(){
 // Exhaust all partial identifications of type names for each pair
 // of small lists of up to five tokens. Then all subsets as vessels.
 function part(n,l=1){
  if(!n)return [[]]
  let out=[]
  for(let k=l;k<=n;k++)for(let a of part(n-k,k))out.push([k,...a])
  return out
 }
 let count=0,M=new Map(),w=0,trials=0,types=0
 for(let na=1;na<=5;na++)for(let nb=1;nb<=5;nb++)for(let A of part(na))for(let B of part(nb)){
  let avail=A.map(()=>true),pair=[]
  function simulate(i){
   if(i<B.length){
    simulate(i+1)
    for(let k=0;k<A.length;k++)if(avail[k]){
     avail[k]=false;pair.push([k,i]);simulate(i+1);pair.pop();avail[k]=true
    }
    return
   }
   if(!pair.length)return
   count++
   let t=pair.length,g=pair.filter(([k,j])=>A[k]===1&&B[j]===1).length,j=pair.filter(([k,j])=>(A[k]===1)!==(B[j]===1)).length
   let item={na,nb,ma:ones(A),mb:ones(B),u:A.length+B.length-t,t,g,j}
   let hist=x=>idx(x.at(-1)).map(y=>x.filter(z=>z===y+1).length)
   for(let add of [-1,0,4,5])for(let restricted of [false,true]){
    let m=restricted?[[hist(A),hist(B)]]:null
    let r=ser([item,m,add])
    if(!M.has(r))M.set(r,new Set())
    if(add>=4&&!avail.some((x,k)=>x&&(add===4?A[k]===1:A[k]>1)))continue
    let V=pair.map(x=>B[x[1]])
    if(add>=4)V.push(1)
    M.get(r).add(ser(V.sort((a,b)=>a-b)))
   }
  }
  simulate(0)
 }
 for(let [k,v] of M){assert(eq(build(...JSON.parse(k)),Array.from(v,JSON.parse).sort(cmp)));w++}
 for(let n=1;n<=10;n++)for(let v of part(n)){
  let z=v.flatMap((x,j)=>Array(x).fill(j))
  let D=[Array(n+1).fill(Infinity),Array(n+1).fill(Infinity)]
  for(let mask=0;mask<2**n;mask++){
   let a=[],b=new Set();trials++
   for(let j=0;j<n;j++)if(mask>>j&1)a.push(z[j]);else b.add(z[j])
   for(let q=0;q<2;q++)if(!q||new Set(a).size===a.length)for(let c=a.length;c<=n;c++)D[q][c]=Math.min(D[q][c],b.size)
  }
  assert(D.every((a,q)=>a.every((t,c)=>t===minima(v,c,q))))
  types++
 }
 return [count,w,types,trials]
}
function prep(first,second){
 assert(hash(first)==='88978dbf11584c6971ca18176a1c787d0172d348758a0e6d5d81403de3681f9d')
 assert(hash(second)==='a48e94184d3f2920af2635baa91bc88348c228160503ffcaac0b738631c6c5b5')
 let [na,nn,nb,n,u,t,ma,mb,g,j,h]=JSON.parse(first.trim().split('\n')[2])
 assert(na+nb===n&&nb+1===nn&&ma+mb-2*g-j===h)
 let known=JSON.parse(second)[3]
 assert(known.length===2)
 return [{na,nb,ma,mb,u,t,g,j},known]
}
function run([fixed,marg]){
 let v=build(fixed),old=record('OLD',v),rank=build(fixed,marg)
 let orig=new Set(v.map(ser))
 assert(rank.every(a=>orig.has(ser(a))))
 let out=[old,record('RANK',rank)]
 for(let code of [0,4,5]){
  let z=build(fixed,marg,code)
  assert(z.every(p=>code===0?orig.has(ser(p)):p[0]===1&&orig.has(ser(p.slice(1)))))
  out.push(record('NEW'+code,z))
 }
 return ser(out)
}
return {prep,tests,run}
})(hash)
const check=x=>{if(!x)throw Error('C223 mismatch')}
const mode=process.argv[2]
check(['--toys','--full'].includes(mode))
check(JSON.stringify(core.tests())==='[9164,7832,138,66962]')
if(mode==='--full'){
 const first=raw(['..','c202-labels','expected.jsonl'])
 const second=raw(['..','c212-ranks','expected.jsonl'])
 const input=core.prep(first,second)
 check(hash(JSON.stringify(input)+'\n')==='020d69e10d0bb4c1b1d1dcbe5d0feaf0f61e78dc49ae56e573aa96b624ad8d4f')
 const out=core.run(input)
 const tally=raw(['counts.json'])
 check(hash(tally)==='96c718149a1f889e806748f8ebd026851d6af45b2a91f6e63fe3dafe63905f10')
 const records=JSON.parse(tally)
 const total=r=>r.reduce((z,[id,draw,c,p,all])=>{
   if(c===null)check(p===all)
   z[0]+=draw??0; z[1]+=c??0; z[2]+=p; z[3]+=all??(c+p)
   return z
 },[0,0,0,0])
 check(JSON.stringify(total(records.slice(0,6)))==='[15,19,65,84]')
 check(JSON.stringify(total(records.slice(6)))==='[24,21,129,148]')
 check(JSON.stringify(total(records))==='[39,40,194,232]')
 check(records.filter(r=>r[1]===null).length===2)
 const mismatch=records.filter(([,d,c,p,all])=>all!==null&&c!==null&&c+p!==all)
 check(JSON.stringify(mismatch)==='[["f102r2",3,5,2,5]]')
 check(hash(out)==='3c1e6db1339da10e84b7d432e742c010fe6843b3b5488cd3aea6bca13f977986'&&raw(['expected.jsonl'])===out)
}
console.log('C223: checks passed',mode)
