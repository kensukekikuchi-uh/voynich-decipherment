'use strict'
// Big integers are emitted directly; a JSON parse and re-encode using
// binary64 would lose significant digits in the subtotals.
const calc=(()=>{
'use strict'
const check=x=>{if(!x)throw Error('normalizer check failed')}
const abs=x=>x<0n?-x:x
const gcd=(x,y)=>y===0n?x:gcd(y,x%y)
function f(n,d=1n){
  n=BigInt(n);d=BigInt(d);check(d!==0n)
  if(d<0n){n=-n;d=-d}
  let g=gcd(abs(n),d)
  return [n/g,d/g]
}
const neg=([x,y])=>[-x,y]
const plus=([a,b],[c,d])=>f(a*d+c*b,b*d)
const sub=(x,y)=>plus(x,neg(y))
const times=([a,b],[c,d])=>f(a*c,b*d)
const div=(p,q)=>times(p,[q[1],q[0]])
const sum=q=>q.reduce(plus,f(0))
const dot=(p,q)=>sum(p.map((x,i)=>times(x,q[i])))
const cmp=(a,b)=>{let s=sub(a,b)[0];return s>0n?1:s<0n?-1:0}
const range=p=>{check(p.length>0);let z=p.slice().sort(cmp);return [z[0],z[z.length-1]]}
const emit=x=>Array.isArray(x)?'['+x.map(emit).join(',')+']':((typeof x==='bigint'||Number.isSafeInteger(x))?String(x):(()=>{throw Error('not integer')})())
check(emit([[0,1n],[12345678901234567890123456789n,-3]])==='[[0,1],[12345678901234567890123456789,-3]]')
const matrix=v=>v.map(r=>r.map(x=>f(x)))
function det(a) {
  if(a.length===0)return f(1)
  return sum(a[0].map((v,c)=>{
    const sub=a.slice(1).map(row=>row.filter((x,k)=>k!==c))
    return times(c%2?neg(v):v,det(sub))
  }))
}
function solve(m,b) {
  const d=det(m)
  if(d[0]===0n)return null
  return m[0].map((_,j)=>div(det(m.map((row,i)=>row.map((a,k)=>k===j?b[i]:a))),d))
}
// Each slab has two finite faces. Full rank makes the common set bounded.
function corners(slabs) {
  const n=slabs[0][0].length,unique=new Map()
  let rank=false
  function rec(ids,k) {
    if(ids.length<n) {
      for(let i=k;i<=slabs.length-n+ids.length;i++)rec([...ids,i],i+1)
      return
    }
    const m=ids.map(i=>slabs[i][0])
    if(det(m)[0]===0n)return
    rank=true
    for(let t=0;t<2**n;t++){
      const p=solve(m,ids.map((i,j)=>slabs[i][1+((t>>j)&1)]))
      if(slabs.every(([a,l,u])=>{const v=dot(a,p);return cmp(v,l)>=0&&cmp(v,u)<=0}))
        unique.set(p.map(t=>t.join('/')).join(','),p)
    }
  }
  rec([],0);check(rank)
  return [...unique.values()]
}
const half=f(1,2)
function rounded([l,u]) {
  const [a,b]=sub(l,half), [c,d]=plus(u,half)
  check(a>=0n&&c>=0n)
  return [(a+b-1n)/b,c/d]
}
function band(d,p){check(d!==0&&p>0)
  return [f(2000*d*d,2*p+1),f(2000*d*d,2*p-1)]}
const read=(e,h,r)=>Math.trunc((e*1000-h*r)/1000)
function input(){
  const h=[4,2,6,2,7],rates=[5400,5449]
  const data=[[[18,12,34,10,41],[-3,1,1,0,3],[52,34,12,0,46],143,300,443],[[17,12,34,14,53],[-4,1,1,3,14],[97,34,12,258,761],1162,350,1512]]
  data.forEach(([e,d,p,s,q,a],j)=>{
    check(e.every((x,i)=>read(x,h[i],rates[j])===d[i]))
    check(read(12,3,rates[j])===-4&&s+q===a)
    check(p.reduce((a,b)=>a+b)===(j?1162:144))
  })
  return [h,rates,data,[4,1,1,1,2]]
}
const cost=(d,D)=>{check(D[0]>0n);return div(f(1000*d*d),D)}
const slab=([e,d,p,w],tilt)=>[(tilt?[w*e,w,d]:[e,1]).map(x=>f(x)),...band(d,p)]
function toy(){
  const box=(M,l,u)=>matrix(M).map((q,i)=>[q,f(l[i]),f(u[i])])
  const square=box([[1,0],[0,1]],[0,0],[1,1])
  check(corners(square).length===4&&corners([...square,...square]).length===4)
  check(corners([...square,...box([[1,1]],[2],[3])]).length===1)
  check(corners([...square,...box([[1,0]],[2],[3])]).length===0)
  const cube=box([[2,0,0],[0,-3,0],[0,0,4]],[-1,-3,-4],[1,3,4])
  check(corners(cube).length===8)
  const tri=box([[2,1],[-1,1],[0,2]],[1,1,0],[1,1,2])
  const at=corners(tri);check(at.length===1&&cmp(at[0][0],f(0))===0&&cmp(at[0][1],f(1))===0)
  let threw=false;try{corners(box([[1,2],[2,4]],[0,0],[1,2]))}catch(_){threw=true}check(threw)
  for(let d=1;d<6;d++)for(let p=1;p<=17;p++){
    let [l,u]=band(d,p)
    check(cmp(cost(d,l),plus(f(p),half))===0&&cmp(cost(-d,u),sub(f(p),half))===0)
    check(cmp(cost(d,l),cost(-d,l))===0&&cmp(cost(d,l),cost(-d,plus(l,f(1))))===1)
  }
  check(String(rounded([f(3,2),f(7,2)]))==='1,4')
  check(String(rounded([f(1501,1000),f(3499,1000)]))==='2,3')
  check(read(12,3,5400)===-4&&read(12,2,5400)===1)
  return [4,4,1,0,8,1,85]
}
function exact() {
  const [,,data,w]=input()
  const rows=data.flatMap(([e,d,p])=>e.map((x,i)=>[x,d[i],p[i],w[i]]))
  const nz=rows.filter(q=>q[1]!==0)
  const v=corners(nz.map(row=>slab(row,true)))
  const u=[4,1,2].map(j=>corners(nz.filter(q=>q[3]===j).map(row=>slab(row,false))))
  check(v.length>0&&u.every(g=>g.length>0))
  const ext=(V,a)=>range(V.map(p=>dot(p,a.map(x=>f(x)))))
  const get=([lo,hi])=>[cost(-4,hi),cost(-4,lo)]
  const t0=ext(v,[10,1,0]),u0=ext(u[1],[10,1]),td=ext(v,[12,1,-4]),ud=ext(u[1],[12,1])
  check([t0,u0,td,ud].every(([x])=>x[0]>0n))
  const tP=get(td),uP=get(ud),any=get(band(1,34))
  const tR=[0,1,2].map(k=>range(v.map(p=>p[k])))
  const tilted=[f(238,100),f(85,100),f(25,100)]
  const anchors=[[[18,-3,520],[17,-4,973]],[[12,1,336],[14,3,2580]],[[41,3,460],[53,14,7613]]]
  const lines=anchors.map(p=>solve(matrix(p.map(([e])=>[e,1])),p.map(([,d,x])=>f(10000*d*d,x))))
  function audit(t) {
    const D=(e,d,j)=>t?dot(tilted,[f(j*e),f(j),f(d)]):dot(lines[[4,1,2].indexOf(j)],[f(e),f(1)])
    const pts=data.map(([e,d])=>e.map((x,i)=>cost(d[i],D(x,d[i],w[i]))))
    const sums=pts.map(a=>sum(a)),totals=sums.map((a,i)=>plus(a,f(data[i][4])))
    const values=[...pts.flat(),...sums,...totals]
    const reported=[...data.flatMap(r=>r[2]),...data.map(r=>r[3]),...data.map(r=>r[5])]
    const test=values.map((x,k)=>{let [n,b]=sub(x,f(reported[k]));return cmp([abs(n),b],half)})
    return [...pts,sums,totals,test.filter(s=>s<=0).length,test.filter(s=>s<0).length,cost(-4,D(12,-4,1))]
  }
  return emit([v.length,[...tR,t0,td,tP],Number(tR[2][0][0]<=0n&&tR[2][1][0]>=0n),u.map(s=>s.length),u0,uP,any,[tP,uP,any].map(rounded),[audit(true),audit(false)]])
}
return {input,toy,exact}
})()
const j=x=>JSON.stringify(x)+'\n'
const check=c=>{if(!c)throw Error('C190 comparison failed')}
switch(process.argv[2]){
  case '--toys':
    check(j(calc.toy())==="[4,4,1,0,8,1,85]\n")
    console.log('PASS: slabs, symmetry, truncation, inclusive rounding and serializer')
    break
  case '--full': {
    const exp=require('node:fs').readFileSync(require('node:path').join(__dirname,'expected.jsonl'),'utf8')
    const result=j(calc.input())+calc.exact()+'\n'
    check(require('node:crypto').createHash('sha256').update(exp).digest('hex')==='7174c6d66e130d49e5af35c017685d1d3f5c026987f02548584354ffd4ba6138')
    check(result===exp)
    console.log('PASS: exact input, vertices, projected ranges and both witnesses')
    break
  }
  default: throw Error('use --toys or --full')
}
