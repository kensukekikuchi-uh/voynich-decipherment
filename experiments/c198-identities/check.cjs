'use strict'
const {readFileSync}=require('node:fs')
const {join}=require('node:path')
const sha=x=>require('node:crypto').createHash('sha256').update(x).digest('hex')
const calc=(()=>{
'use strict'
const ok=v=>{if(!v)throw Error('common inventory check')}
const seq=n=>Array.from({length:n},(_,i)=>i)
const unique=s=>[...new Set(s)]
const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y)
function pre(){
  const out=[]
  for(let m of [29,31])for(let [p,c,a,b]of [[7,[],7,9],[5,[8,15],7,9],[5,[9,15],15,16],[5,[9,16],22,26]]){
    for(let t=a;t<=b;t++)out.push([m,p,t,c])
  }
  return out
}
function tags([m,p,t,c]){
  const f=j=>{
    if(j===t)return 0
    let i=j+Number(j<t),base=Math.max(1,...c.filter(z=>z<i))
    return 1+(i-1-base)%p
  }
  let y=seq(26).map(i=>f(i+1));ok(eq(y.slice(0,5),[1,2,3,4,5]))
  return y
}
function links(m){
  return seq(5).filter(r=>(m>>r)&1).map(r=>[1+r,9+r,16+r])
}
function graph(a,b,must,h=[7,8,15]){
  const n=a.length
  const root=seq(n)
  for(let row of must)for(let i of row)root[i]=row[0]
  const uniq=unique(root),num=root.map(i=>uniq.indexOf(i))
  const keys=uniq.map(i=>[a[i],b[i]])
  for(let r of must)for(let i of r)ok(eq(keys[num[i]],[a[i],b[i]]))
  const edges=keys.map(_=>[])
  for(let k=0;k<3;k++)for(let j=0;j<n-h[k];j++){
    let e=num[j],g=num[j+h[k]]
    edges[Math.max(e,g)].push([Math.min(e,g),k])
  }
  return {keys,edges,m:n}
}
const compatible=([x,y],[u,v])=>(!x||!u||x===u)&&(!y||!v||y===v)
const addClass=([x,y],[u,v])=>[x||u,y||v]
function collect(out,k,v){
  const delta=18*v[0]-19*v[1]
  const z=out[k]??=[0,0,0,...seq(4).map(()=>[1e9,-1e9])]
  z[0]++;z[1]+=Number(delta>0);z[2]+=Number(delta===0)
  for(let i=0;i<4;i++){
    let t=z[i+3],d=i===3?delta:v[i];if(d<t[0])t[0]=d;if(d>t[1])t[1]=d
  }
  ok(Number.isSafeInteger(z[0]))
}
function enumerate({keys,edges}){
  const y=[0,0,0],color=[],boxes=[],out={}
  function step(i){
    if(i===keys.length){collect(out,boxes.length,y);return}
    const l=boxes.length
    for(let id=0;id<=l;id++){
      const old=boxes[id]||[0,0]
      if(!compatible(old,keys[i]))continue
      color[i]=id
      boxes[id]=addClass(old,keys[i])
      for(let [r,k] of edges[i])if(color[r]===id)y[k]++
      step(i+1)
      for(let [r,k] of edges[i])if(color[r]===id)y[k]--
      if(id===l)boxes.pop();else boxes[id]=old
    }
  }
  step(0)
  return out
}
// An independent count (no lag values). First partition each bucket
// of complete tags. Add the one or two partially specified sites.
function transcript(keys){
  const bins={},extra=[]
  for(let x of keys)if(x.includes(0))extra.push(x);else bins[x]=(bins[x]||0)+1
  ok(extra.length<=2)
  const row=(n,k)=>k<1||k>n?0:n===1?1:k*row(n-1,k)+row(n-1,k-1)
  const poly={}
  const terms=Object.entries(bins).map(([v,d])=>[v.split(',').map(Number),d])
  function rec(i,n,g,N1,N2,U){
    if(i===terms.length){
      const put=(k,y)=>{if(y)poly[k]=(poly[k]||0)+g*y}
      if(extra.length===0)put(n,1)
      if(extra.length===1){put(n,N1);put(n+1,1)}
      if(extra.length===2){
        // Two assignments to existing classes; one new class for
        // either, or a shared new one; two separate new classes.
        const link=compatible(...extra)
        put(n,N1*N2-(link?0:U))
        put(n+1,N1+N2+Number(link));put(n+2,1)
      }
      return
    }
    const [pair,d]=terms[i]
    const [e,f]=extra.map(t=>Number(compatible(t,pair)))
    for(let k=1;k<=d;k++)rec(i+1,n+k,g*row(d,k),N1+k*(e||0),N2+k*(f||0),U+k*(e&&f||0))
  }
  rec(0,0,1,0,0,0)
  return poly
}
function examine(G){
 const v=enumerate(G),pol=transcript(G.keys)
 ok(eq(pol,Object.fromEntries(Object.entries(v).map(([k,r])=>[k,r[0]]))))
 ok(Math.max(...Object.keys(v).map(Number))===G.keys.length)
 return v
}
function solve(){
 const ids=pre(),rows=[]
 for(let a of ids.filter(x=>x[1]===7))for(let b of ids.filter(x=>x[1]===5&&x[0]===a[0])){
   const g=graph(tags(a),tags(b),links(a[0]))
   const v=examine(g)
   // Every untagged position can be put in an existing bucket
   // in this application. The first occupied k equals their number.
   const d=unique(g.keys.filter(t=>!t.includes(0)).map(x=>x.join(','))).length
   ok(Math.min(...Object.keys(v).map(Number))===d)
   for(let [k,r]of Object.entries(v))rows.push([a[0],a[2],b[3],b[2],Number(k),...r])
 }
 return rows
}
function toy(){
 let cases=0,total=0
 for(let r=0;r<100;r++){
  const n=5+r%3,h=[1,2,4],a=seq(n).map(i=>1+(i%2)),b=seq(n).map(i=>1+((i+r)%3))
  if(r%4)a[r%n]=0
  if(r%5)b[(r*3)%n]=0
  let must=[]
  if(r%2){a[3]=a[0]=1;b[3]=b[0]=2;must.push([0,3])}
  let v=examine(graph(a,b,must,h)),ref={},x=[]
  function rec(k){
    if(x.length!==n){for(let j=0;j<=k;j++){x.push(j);rec(Math.max(k,j+1));x.pop()}return}
    if(must.some(ids=>ids.some(i=>x[i]!==x[ids[0]])))return
    for(let t of [a,b])for(let i=0;i<n;i++)for(let j=0;j<i;j++)if(t[i]&&t[j]&&t[i]!==t[j]&&x[i]===x[j])return
    const y=h.map(d=>x.slice(d).filter((z,i)=>z===x[i]).length)
    collect(ref,k,y);total++
  }
  rec(0);ok(eq(v,ref));cases++
 }
 return [cases,total]
}
return {pre,solve,toy}
})()
const arg=process.argv.slice(2)
if(arg.length!==1||!['--toys','--full'].includes(arg[0])) throw Error('use --toys or --full')
const toy=calc.toy(),j=x=>JSON.stringify(x)+'\n'
if(JSON.stringify(toy)!=='[100,426]')throw Error('toy')
console.log('toy checks passed',toy)
if(arg[0]==='--full'){
  const expect=readFileSync(join(__dirname,'expected.jsonl'),'utf8')
  const raw=readFileSync(join(__dirname,'..','c196-lags','expected.jsonl'),'utf8')
  if(sha(raw)!=='1b447810b5fc3e4a02000856a6c1608afb1c698aadeb81cba835480e642df9ff')throw Error('source')
  const pre=calc.pre()
  if(j(pre)!==raw.split('\n')[0]+'\n')throw Error('replay')
  const score=calc.solve()
  if(sha(expect)!=='2f2804f39808ab784615e854b1de6f2a16f365f37f2d273dcf6343b3b72e2fa8'||j(pre)+j(score)!==expect)throw Error('results')
  console.log('matched partition statistics',sha(expect))
}
