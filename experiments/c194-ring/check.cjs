'use strict'
const {readFileSync}=require('node:fs')
const {join}=require('node:path')
const sha=x=>require('node:crypto').createHash('sha256').update(x).digest('hex')
const calc=(()=>{
'use strict'
const check=v=>{if(!v)throw Error('period check')}
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
const unique=a=>[...new Set(a)]
const gcd=(a,b)=>b?gcd(b,a%b):a
const range=n=>Array.from({length:n},(_,i)=>i)
const divisors=n=>range(n).filter(p=>p&&n%p===0)
const all=[0,0,0,0],halves=[0,0,1,1],first=[0,1,1,1]
// Each column has local class names only. A numeric equality between
// different columns conveys nothing about possible identities.
function facts(m,u){
  return range(m).map(i=>i===8?halves:i===m-2||u&&i===2?first:all)
}
function partitions(n,cb,s=[],t=0){
  if(s.length===n){cb(s.slice());return}
  for(let v=0;v<=t;v++){s.push(v);partitions(n,cb,s,Math.max(t,v+1));s.pop()}
}
const ham=(a,b)=>a.reduce((v,c,j)=>v+(b[j]!==c),0)
function pairs(a){
  const distances=[]
  for(let i=0;i<4;i++)for(let j=i+1;j<4;j++)distances.push(a.reduce((s,c)=>s+(c[i]!==c[j]),0))
  return distances
}
function cost(a,p){
  const m=a.length,d=gcd(m,p),q=p/d
  check(p>0&&4*m%p===0&&p<4*m&&[1,2,4].includes(q))
  let best=0,disjoint=0
  for(let g=0;g<d;g++){
    const columns=range(m).filter(j=>j%d===g)
    const slot=(j,t)=>((j-g+t*m)%p)/d
    const profile=Array(q).fill(0)
    for(let j of columns)for(let z of unique(a[j]))for(let b=0;b<q;b++){
      const count=a[j].filter((v,t)=>v===z&&slot(j,t)===b).length
      profile[b]=Math.max(profile[b],count)
    }
    disjoint+=profile.reduce((x,y)=>x+y,0)
    let top=0
    partitions(q,cls=>{
      let score=0
      const alphabet=range(3+Math.max(...cls))
      for(let j of columns){
        let h=4
        const y=range(4).map(i=>cls[slot(j,i)])
        for(let x of alphabet)for(let z of alphabet)if(z!==x){
          h=Math.min(h,ham(a[j].map(v=>v?z:x),y))
        }
        score+=4-h
      }
      top=Math.max(top,score)
    })
    check(top>=profile.reduce((x,y)=>x+y,0))
    best+=top
  }
  return [p,4*m-best,4*m-disjoint]
}
// All four rows; last two coincide. L1/2 on equal-sized bags
// equals minimum substitution distance allowing permutations.
function pairsCost(c){
  const differing=c.filter(x=>x.some(v=>v!==x[2]))
  check(differing.every(x=>x[2]===x[3]&&x[0]!==x[2]))
  const cnt=differing.length
  const delta=differing.filter(x=>x[1]!==x[2]).length
  // A single non-loop transfer cannot cancel. Any >=2 can be
  // routed around a cycle. Used here only for 0 or 1 in row two.
  check(delta<=1)
  return [[Number(cnt===1)+delta,cnt+delta],[Number(cnt>0),cnt]]
}
function row(c){
  return [pairs(c),...pairsCost(c),divisors(4*c.length).map(p=>cost(c,p))]
}
function run(){
  return [17,18].flatMap(m=>[0,1].map(u=>[m,u,...row(facts(m,u))]))
}
function toy(){
  let covers=0,tests=0,profiles=0,targets=0
  const refs=[[halves],[first,all],[first,halves],[all,first,halves],
    [first,first,halves],[first,halves,all,first],[all,all,all,all],[all,all,all]]
  for(const c of refs){
    const m=c.length,ds=divisors(4*m),want=row(c)
    const vars=c.map((v,j)=>v.some(t=>t!==v[0])?j:-1).filter(j=>j>=0)
    const lo=Array(ds.length+2).fill(100),hi=lo.map(_=>0)
    partitions(m+vars.length,f=>{
      if(vars.some((j,i)=>f[j]===f[m+i]))return
      covers++
      const z=range(4).map(k=>c.map((v,j)=>v[k]===0?f[j]:f[m+vars.indexOf(j)]))
      const x=z.flat(),alphabet=unique(x)
      const counts=(r,y)=>r.filter(v=>v===y).length
      const score=(t,p)=>range(p).reduce((e,k)=>{
        const y=t.filter((v,i)=>i%p===k)
        return e+y.length-Math.max(...alphabet.map(v=>counts(y,v)))
      },0)
      const costs=ds.map(p=>{
        const s=score(x,p),rot=x.slice(1).concat(x[0])
        check(score(rot,p)===s&&score(x.slice().reverse(),p)===s)
        tests++
        return s
      })
      const hist=z.map(t=>alphabet.map(a=>counts(t,a)))
      let opt=4*m
      function target(histogram,j,left){
        if(j===alphabet.length-1){
          const h=histogram.concat(left)
          const sub=hist.reduce((a,t)=>a+t.reduce((b,y,i)=>b+Math.max(0,y-h[i]),0),0)
          opt=Math.min(opt,sub);targets++
          return
        }
        for(let n=0;n<=left;n++)target(histogram.concat(n),j+1,left-n)
      }
      target([],0,m)
      let merge=0,mat=z.map(r=>r.slice())
      while(!mat.every(r=>same(r,mat[0]))){
        const a=mat.find(r=>!same(r,mat[0])),k=a.findIndex((v,i)=>v!==mat[0][i])
        const p=a[k],y=mat[0][k]
        mat=mat.map(r=>r.map(x=>x===p?y:x))
        merge++
      }
      let v=0
      for(let i=0;i<4;i++)for(let j=i+1;j<4;j++)check(ham(z[i],z[j])===want[0][v++])
      ;[opt,merge,...costs].forEach((s,k)=>{lo[k]=Math.min(lo[k],s);hi[k]=Math.max(hi[k],s)})
    })
    const got=lo.map((v,i)=>[v,hi[i]])
    check(same(got[0],want[1])&&same(got[1],want[2])&&same(ds.map((p,i)=>[p,...got[i+2]]),want[3]))
    profiles+=ds.length
  }
  return [refs.length,covers,tests,profiles,targets]
}
return {facts,run,toy}
})()
const arg=process.argv.slice(2)
if(arg.length!==1||!['--toys','--full'].includes(arg[0])) throw Error('use --toys or --full')
const toy=calc.toy()
if(JSON.stringify(toy)!=='[8,554,2323,31,19479]')throw Error('toy')
console.log('toy checks passed',toy)
if(arg[0]==='--full'){
  const expect=readFileSync(join(__dirname,'expected.jsonl'),'utf8')
  if(sha(expect)!=='01d07c179b61428c653e8d6dad2c0b7f8ff43d990626b8b146c6509a5ad87f50'||JSON.stringify(calc.run())+'\n'!==expect)throw Error('results')
  console.log('all period checks passed',sha(expect))
}
