'use strict'
const {readFileSync}=require('node:fs')
const {join}=require('node:path')
const sha=x=>require('node:crypto').createHash('sha256').update(x).digest('hex')
const calc=(()=>{
'use strict'
const R=n=>Array.from({length:n},(_,i)=>i)
const unique=a=>[...new Set(a)]
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
const ok=c=>{if(!c)throw Error("lag audit")}
const masks=[29,31]
function maps(){
  const r=[]
  for(const m of masks)for(const p of [7,5]){
    const pairs=[]
    if(p===7)pairs.push([])
    else for(let a=1;a<=25;a++)for(let b=a+1;b<=25;b++)pairs.push([a,b])
    for(const br of pairs){
      const y=[null,p]
      for(let i=2;i<=26;i++)y.push(br.includes(i-1)?1:y.at(-1)%p+1)
      if(!eq(y.slice(2,7),[1,2,3,4,5]))continue
      for(let t=6;t<=26;t++){
        const v=R(26).map(i=>i+1===t?0:y[i+1+(i+1<t)])
        if(R(5).every(j=>!((m>>j)&1)||v[1+j]&&v[1+j]===v[9+j]&&v[9+j]===v[16+j])){
          r.push({id:[m,p,t,br],v})
        }
      }
    }
  }
  ok(r.length===26)
  return r
}
function pre(){return maps().map(x=>x.id)}
function facts(m){
  return R(5).filter(j=>(m>>j)&1).flatMap(j=>[[1+j,9+j],[1+j,16+j]])
}
const A=()=>R(26).map(j=>j<5?j+1:0)
function graph(labels,must,bij,h=[7,8,15]){
  const n=labels.length,c=R(n)
  const join=(i,j)=>{const a=c[i],b=c[j];for(let z=0;z<n;z++)if(c[z]===b)c[z]=a}
  for(const [i,j] of must)join(i,j)
  if(bij)for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)if(labels[i]&&labels[i]===labels[j])join(i,j)
  const names=unique(c),col=names.map(k=>{
    const y=unique(labels.filter((x,i)=>x&&c[i]===k))
    ok(y.length<2)
    return y[0]||0
  })
  const edges=[]
  for(let t of R(h.length))for(let i=0;i<n-h[t];i++){
    const a=names.indexOf(c[i]),b=names.indexOf(c[i+h[t]])
    if(!col[a]||!col[b]||col[a]===col[b])edges.push([a,b,t])
  }
  return {col,edges}
}
function components({col,edges},interest){
  const X=R(col.length)
  for(let [a,b,h]of edges)if(interest[h]>0){
    const x=X[a],y=X[b]
    for(let i of R(X.length))if(X[i]===y)X[i]=x
  }
  return unique(X).map(v=>{
    const ord=R(X.length).filter(i=>X[i]===v)
    return {col:ord.map(i=>col[i]),edges:edges.filter(([a,b])=>X[a]===v&&X[b]===v).map(([a,b,h])=>[ord.indexOf(a),ord.indexOf(b),h])}
  })
}
function enumerate({col,edges},cb){
  const used=[],z=[]
  let count=0
  function rec(){
    if(z.length===col.length){
      const s=[0,0,0]
      for(let [a,b,h]of edges)if(z[a]===z[b])s[h]++
      cb(s)
      count++
      return
    }
    const a=col[z.length],n=used.length
    for(let k=0;k<=n;k++){
      const old=used[k]||0
      if(old&&a&&old!==a)continue
      used[k]=old||a;z.push(k)
      rec()
      z.pop();if(k===n)used.pop();else used[k]=old
    }
  }
  rec()
  return count
}
const coeffs=[[1,0,0],[0,1,0],[0,0,1],[18,-19,0]]
const dot=(x,y)=>x[0]*y[0]+x[1]*y[1]+x[2]*y[2]
function extremes(G){
  return coeffs.map(w=>[-1,1].map(sign=>{
    const c=w.map(x=>x*sign)
    let q=0
    for(const H of components(G,c)){
      let best=-Infinity
      enumerate(H,y=>{best=Math.max(best,dot(c,y))})
      q+=best
    }
    return q*sign
  }))
}
function values(G){
  let possible=[[0,0,0]]
  for(let H of components(G,[1,1,1])){
    let tmp=new Set()
    enumerate(H,y=>tmp.add(y.join(',')))
    const out=new Set()
    for(let word of tmp){
      const y=word.split(',').map(Number)
      for(let x of possible)out.add(x.map((v,i)=>v+y[i]).join(','))
    }
    possible=[...out].map(w=>w.split(',').map(Number))
  }
  return possible
}
function view(pos){
  return coeffs.map(c=>{const q=pos.map(y=>dot(c,y));return [Math.min(...q),Math.max(...q)]})
}
function solve(){
  const ids=maps(),score=[],diag=[],proof=[]
  for(const m of masks){
    const sign=facts(m)
    score.push([m,'A',0,0,[],...extremes(graph(A(),sign,false))])
    let set={}
    for(const {id:[_,p,t,br],v} of ids.filter(x=>x.id[0]===m)){
      for(let kind of ['F','E']){
        const G=graph(v,sign,kind==='E'),pos=values(G),row=view(pos)
        ok(eq(row,extremes(G)))
        score.push([m,kind,p,t,br,...row])
        const key=kind+p
        if(!set[key])set[key]=new Map()
        for(let y of pos)if(dot(coeffs[3],y)>0)set[key].set(y.join(','),[t,br])
      }
    }
    for(let kind of ['F','E']){
      const a=set[kind+7],b=set[kind+5],shared=[...a.keys()].filter(s=>b.has(s))
      diag.push([m,kind,Number(shared.length>0)])
      const key=shared.slice().sort()[0]
      proof.push(key?[m,kind,key.split(',').map(Number),a.get(key),b.get(key)]:[m,kind,null])
    }
  }
  return {score,diag,proof}
}
function toy(){
  let profiles=0,placements=0,clashes=0
  function test(l,e,b,h){
    const n=l.length,y=[],z=[]
    function rec(k){
      if(z.length===n){
        for(let [a,c] of e)if(z[a]!==z[c])return
        for(let i=0;i<n;i++)for(let j=0;j<i;j++){
          if(!l[i]||!l[j])continue
          if(l[i]!==l[j]&&z[i]===z[j]||b&&l[i]===l[j]&&z[i]!==z[j])return
        }
        y.push(h.map(d=>R(n-d).reduce((s,i)=>s+(z[i]===z[i+d]),0)))
        placements++
        return
      }
      for(let a=0;a<=k;a++){z.push(a);rec(Math.max(k,a+1));z.pop()}
    }
    rec(0)
    if(!y.length){
      let reject=false
      try{graph(l,e,b,h)}catch{reject=true}
      ok(reject);clashes++;return
    }
    const G=graph(l,e,b,h),s=values(G)
    const set=a=>unique(a.map(u=>u.join(','))).sort()
    ok(eq(set(s),set(y))&&eq(view(y),extremes(G)));profiles++
  }
  for(let r=0;r<72;r++){
    const n=6+(r%2),labels=R(n).map(i=>(i*(r+3)+(i>>1)+r)%4)
    labels[r%n]=0
    const e=r%3===0?[]:r%3===1?[[1,4]]:[[1,3],[3,5]]
    for(let b of [true,false])test(labels,e,b,[1,2,3+r%3])
  }
  for(const h of [[1,2,4],[3,2,6],[2,5,4]])for(let b of [false,true]){
    test([1,2,3,1,2,3,0],[[1,4]],b,h)
    test([1,2,3,0,1,2,3],[[1,5]],b,h)
    test([1,2,3,1,2,3,0],[[1,5]],b,h)
  }
  ok(profiles&&placements&&clashes)
  return [profiles,placements,clashes]
}
return {pre,solve,toy}
})()
const arg=process.argv.slice(2)
if(arg.length!==1||!['--toys','--full'].includes(arg[0])) throw Error('use --toys or --full')
const toy=calc.toy(),j=x=>JSON.stringify(x)+'\n'
if(JSON.stringify(toy)!=='[100,2418,62]')throw Error('toy')
console.log('toy checks passed',toy)
if(arg[0]==='--full'){
  const expect=readFileSync(join(__dirname,'expected.jsonl'),'utf8')
  const raw=readFileSync(join(__dirname,'..','c187-periods','expected.jsonl'),'utf8')
  if(sha(raw)!=='3ec71b8eee2ab621a1b15f5f37766a8b77fc2227632bc85742eb75b70e1f9c00')throw Error('source')
  const old=JSON.parse(raw.trim().split('\n')[1])
  const recovered=[29,31].flatMap(m=>[7,5].flatMap(p=>old.find(r=>r[0]===m&&r[1]===p&&r[2]===(p===7?0:2))[5].flatMap(([cuts,tt])=>tt.map(t=>[m,p,t,cuts]))))
  const pre=calc.pre()
  if(j(pre)!==j(recovered))throw Error('replay')
  const result=calc.solve()
  if(sha(expect)!=='1b447810b5fc3e4a02000856a6c1608afb1c698aadeb81cba835480e642df9ff'||j(pre)+j(result.score)+j(result.diag)!==expect)throw Error('results')
  console.log('matched lag diagnostics',sha(expect))
  console.log('examples, if any',result.proof)
}
