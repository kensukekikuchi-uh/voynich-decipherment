'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const parse=(hash=>{
 const Hs='184790d2bd967be375c125c3044616343857b3acba4a2d486fe3398d8bc447bd',Es='99d0d1ea1656571bbba25c31f21015330d9cb3a65d1779866f45879859a4b1aa'
 return c=>{
  const bee=c.split(/\r?\n/).map(l=>l.replace(/^L\d+:\s*/,'').trim()).filter(Boolean)
  let H='',E=''
  const han=x=>(x.match(/\p{Script=Han}/gu)||[]).join('')
  const checkH=z=>{for(let k=0;k+44<=z.length;k++)if(hash(z.slice(k,k+44))===Hs) H=z.slice(k,k+44)}
  const t=bee.join('\n')
  for(const m of t.matchAll(/\(A\)([\s\S]{0,5000}?)\(C32\)([^\n]*)/g)){
    let a=m[1].split(/\(A1\)[\s\S]*?(?=\([ABC]\d*\))/).join('')+'\n'+m[2]
    checkH(han(a))
    let row=a.split(/\([ABC]\d*\)/)
    for(const f of [x=>han(x.split('\n')[0]),x=>(x.trim().match(/^[^\p{Script=Han}]*([\p{Script=Han}]+)/u)||[])[1]||'',x=>(x.match(/\p{Script=Han}+/gu)||[])[0]||''])checkH(row.map(f).join(''))
  }
  if(!H){
    let lines=bee.filter(x=>/\([ABC]\d*\)/.test(x)&&!/\(A1\)/.test(x))
    for(let a of [lines,lines.map(x=>x.replace(/\([^)]*\)/g,''))])for(let f of [x=>han(x),x=>(x.match(/\p{Script=Han}+/gu)||[])[0]||'',x=>han(x.split(/[："“|=]/)[0])])checkH(a.map(f).join(''))
  }
  for(let i=0;i<bee.length;i++)if(bee[i].includes('0.355')&&bee[i].includes('236')){
    let strip=bee.slice(i+1,i+15).map(l=>(l.match(/([a-z]+)\s*$/)||[])[1]).filter(Boolean)
    for(let k=0;k+4<=strip.length;k++){
      let a=strip.slice(k,k+4).join('daiin')
      if(a.length===236&&hash(a)===Es)E=a
    }
  }
  if(!H||!E)throw Error('missing display')
  return{H,E}
 }
})(hash)
const engine=(hash=>{
 const must=(x,t='check')=>{if(!x)throw Error(t)}
 const ser=x=>JSON.stringify(x)+'\n',fp=x=>hash(ser(x)),eq=(a,b)=>ser(a)===ser(b)
 const rev=s=>[...s].reverse().join('')
 function distance(a,b){
  let X=Array.from({length:b.length+1},(_,i)=>i)
  for(let p of a){
   let c=X[0]++
   for(let j=1;j<=b.length;j++){
    let y=X[j]
    X[j]=Math.min(y+1,X[j-1]+1,c+(p!==b[j-1]))
    c=y
   }
  }
  return X[b.length]
 }
 // Meet three edit-distance balls on positive prefixes of three reversed strings.
 // Each source is either the origin or a possible joint break between the two characters.
 // Costs are reset at the break. Store only non-dominated partial paths at one coordinate.
 function meet(X,r,fixed,starts,finish){
   const [u,v,w]=X
   const n=u.length-1+Number(finish),m=v.length-1+Number(finish),l=w.length-1+Number(finish)
   if(n<1||m<1||l<1||n>Math.min(m,l)+(finish?4:2)*r&&finish)return []
   const pool=new Map(),q=Array.from({length:n+m+l+1},()=>[])
   const at=(i,j,k)=>(i*(m+1)+j)*(l+1)+k
   function add(i,j,k,a,b,c,flag,from,letter,seed){
    if(a>r||b>r||c>r||(fixed&&a)||i>n||j>m||k>l)return
    if(finish&&(n-i+a>Math.min(m-j+r-b,l-k+r-c)+r))return
    if((i===n&&!(flag&1))||(j===m&&!(flag&2))||(k===l&&!(flag&4)))return
    let key=at(i,j,k),group=pool.get(key)
    if(!group){
     group=[]
     pool.set(key,group);q[i+j+k].push(key)
    }
    for(let h of group)if(h.a<=a&&h.b<=b&&h.c<=c&&(h.flag&flag)===flag)return
    for(let z=group.length-1;z>=0;z--){
     let h=group[z]
     if(a<=h.a&&b<=h.b&&c<=h.c&&(h.flag&flag)===h.flag){
      group[z]=group[group.length-1];group.pop()
     }
    }
    group.push({i,j,k,a,b,c,flag,from,letter,seed})
   }
   for(let p of starts)add(p.i,p.j,p.k,0,0,0,0,null,'',p)
   let out=[]
   for(let layer of q)for(let key of layer){
    let group=pool.get(key)
    pool.delete(key)
    let kept=false
    for(let g of group){
     let {i,j,k,a,b,c,flag,seed}=g
     if(flag===15){
      if(finish&&i===n)return [g]
      if(!finish&&!kept){out.push(g);kept=true}
     }
     // A letter in a target opposite an alignment gap in the common dictionary.
     if(!fixed&&a<r&&i<n)add(i+1,j,k,a+1,b,c,flag|1,g,'',seed)
     if(b<r&&j<m)add(i,j+1,k,a,b+1,c,flag|2,g,'',seed)
     if(c<r&&k<l)add(i,j,k+1,a,b,c+1,flag|4,g,'',seed)
     // One emitted dictionary letter. Letters with no matched occurrence are dominated.
     const can=(i<n?1:0)|(j<m?2:0)|(k<l?4:0)
     for(let h=can;h;h=(h-1)&can){
      const da=h&1,db=h>>1&1,dc=h>>2&1
      if(!da&&(a===r||fixed)||!db&&b===r||!dc&&c===r)continue
      if(da)add(i+da,j+db,k+dc,a,b+(!db||u[i]!==v[j]),c+(!dc||u[i]!==w[k]),flag|h|8,g,u[i],seed)
      if(!fixed&&db&&(!da||v[j]!==u[i]))add(i+da,j+db,k+dc,a+1,b,c+(!dc||v[j]!==w[k]),flag|h|8,g,v[j],seed)
      if(!fixed&&dc&&(!da||w[k]!==u[i])&&(!db||w[k]!==v[j]))add(i+da,j+db,k+dc,a+1,b+1,c,flag|h|8,g,w[k],seed)
     }
    }
   }
   return out
 }
 function feasible(t,r,fixed){
  const n=t[0].length
  if(Math.min(...t.map(x=>x.length))<2||n>Math.min(t[1].length,t[2].length)+r*(fixed?2:4))return false
  let p=t.map(x=>rev(x).slice(0,n+r*(fixed?2:4)))
  let cuts=meet(p,r,fixed,[{i:0,j:0,k:0}],false)
  if(!cuts.length)return false
  let [g]=meet(p,r,fixed,cuts,true)
  if(!g)return false
  // Rebuild both centers and all six outputs, independently recompute Levenshtein cost.
  function center(s){let h='';while(s.from){h+=s.letter;s=s.from}return h}
  let left=center(g),right=center(g.seed)
  must(left&&right)
  for(let i=0;i<3;i++){
   let key='ijk'[i],a=g.seed[key],b=g[key],allowed=fixed&&!i?0:r
   must(a>0&&a<b&&b<=t[i].length&&(i||b===n))
   let tail=t[i].slice(-b),x=tail.slice(0,b-a),y=tail.slice(-a)
   must(x.length&&y.length&&distance(x,left)<=allowed&&distance(y,right)<=allowed)
  }
  return true
 }
 const ALIAS=['daiin','daim','dain','dair','kaiin','laiin']
 const exact=['daiin']
 function type(t){
  const m=(t&1)?ALIAS:exact
  return t<2?{h:[2,25,12,2],o:[13,131,62,15],pos:[0,1,2],rules:[m,m,m]}:
   {h:[2,12,12,8,3,2],o:[13,64,63,40,17,15],pos:[0,2,4],rules:[m,t===3?['chdy','cheody','cheydy']:['chdy'],m,['chedy'],m]}
 }
 function layouts(E,mode){
  let {h,o,pos,rules}=type(mode),all=[]
  let hits=rules.map(R=>{
   let v=[]
   for(let i=0;i<E.length;i++)for(let p of R)if(E.startsWith(p,i))v.push([i,i+p.length])
   return v.sort((a,b)=>a[0]-b[0]||a[1]-b[1])
  })
  function visit(i,prev,u,z){
    if(i===hits.length){
     let end=E.slice(prev)
     if(end.length<h[i])return
     let gaps=z.concat(end),e=gaps.map(s=>s.length)
     let T=pos.map(j=>gaps[j].slice(h[j]-2))
     all.push({u,e,T,is:eq(e,o)})
     return
    }
    for(let p of hits[i])if(p[0]>=prev+h[i])visit(i+1,p[1],u.concat([p]),z.concat(E.slice(prev,p[0])))
  }
  visit(0,0,[],[])
  return all
 }
 function prepare(H,E){
  must(H.length===44&&E.length===236&&/^[a-z]+$/.test(E))
  let x=hash(H),y=hash(E)
  must(x==='184790d2bd967be375c125c3044616343857b3acba4a2d486fe3398d8bc447bd')
  must(y==='99d0d1ea1656571bbba25c31f21015330d9cb3a65d1779866f45879859a4b1aa')
  for(let i of [0,2]){
   let g=H.split(i?/[主令气]/:/主/)
   must(eq(g.map(s=>s.length),type(i).h))
   must(type(i).pos.every(j=>g[j].endsWith(g[0])))
  }
  let data=[0,1,2,3].map(i=>layouts(E,i))
  must(eq(data.map(v=>v.length),[14,82,12,59]))
  let pre=[x,y,data.map(v=>[v.length,v.filter(p=>p.is).length,fp(v.map(p=>p.u))])]
  return {pre,data}
 }
 function rows({data}){
  let cache=new Map()
  function ok(t,r,f){
   let k=ser([t.map(u=>u.slice(-t[0].length-(f?2:4)*r)),r,f])
   if(!cache.has(k))cache.set(k,+feasible(t,r,f))
   return cache.get(k)
  }
  function best(V){
   if(!V.length)return [0,-1,0]
   let m=Math.min(...V)
   return [V.length,m,V.filter(x=>x===m).length]
  }
  return data.map((opts,mode)=>{
   let {h,o}=type(mode)
   let S=e=>e.reduce((z,l,i)=>z+(1000*l-5338*h[i])**2,0)
   let L=[],R=[]
   for(let {T,e,is}of opts){
    let row=[S(e)]
    for(let r=0;r<=2;r++)for(let f of [false,true])row.push(ok(T,r,f))
    must(!row[1]&&!row[2]&&row[3]>=row[4]&&row[5]>=row[6]&&row[5]>=row[3]&&row[6]>=row[4])
    L.push(row)
    if(is)R.push([false,true].map(f=>{
     for(let r=0;r<=T[0].length;r++)if(ok(T,r,f))return r
     throw Error('radius')
    }))
   }
   must(R.length&&R.every(([a,b])=>a<=b))
   return [fp(L),[3,4,5,6].map(j=>best(L.filter(r=>r[j]).map(r=>r[0]))),...best(L.map(r=>r[0])).slice(1),S(o),R]
  })
 }
 return {feasible,distance,layouts,prepare,rows,fp,ser,eq}
})(hash)
const tests=(core=>{
 const {distance,feasible}=core
 const verify=v=>{if(!v)throw Error('test')}
 // Enumerate independent codebooks by length over the full effective toy alphabet.
 function words(n){let z=[''],out=[];for(let i=1;i<=n;i++){z=z.flatMap(x=>[x+'a',x+'b']);out.push(...z)}return out}
 let calls=0,possible=0,sep=0,unused=0
 const cache=new Map()
 function known(t,r,f){
  const k=t.join(':')+':'+r+':'+f
  if(!cache.has(k)){
   let centers=f?[t[0]]:words(Math.min(...t.map(s=>s.length))+r)
   cache.set(k,centers.some(w=>t.every(x=>distance(x,w)<=r)))
  }
  return cache.get(k)
 }
 function brute(t,r,f){
  function split(x,full){
   let out=[]
   for(let i=full?0:x.length-2;i>=0;i--)
    for(let j=i+1;j<x.length;j++)out.push([x.slice(i,j),x.slice(j)])
   return out
  }
  for(let a of split(t[0],true))for(let b of split(t[1],false))for(let c of split(t[2],false)){
   if(known([a[0],b[0],c[0]],r,f)&&known([a[1],b[1],c[1]],r,f))return true
  }
  return false
 }
 function check(t,r){
  let results=[]
  for(let f of [false,true]){
   let p=brute(t,r,f),q=feasible(t,r,f)
   if(p!==q)throw Error('toy mismatch '+JSON.stringify([t,r,f,p,q]))
   calls++;possible+=+q;results.push(q)
  }
  verify(results[0]>=results[1]);sep+=+(results[0]&&!results[1])
 }
 let S=words(3).filter(s=>s.length>=2)
 for(let a of S)for(let b of S)for(let c of S)for(let r of [0,1])check([a,b,c],r)
 let w=71093,rand=n=>((w=(Math.imul(1664525,w)+1013904223)>>>0)>>>7)%n
 for(let i=0;i<220;i++){
  let T=Array.from({length:3},()=>Array.from({length:2+rand(5)},()=>'ab'[rand(2)]).join(''))
  check(T,rand(3))
 }
 verify(distance('abba','baba')===2&&distance('','a')===1&&distance('aaa','aa')===1)
 verify(sep>0&&possible<calls)
 verify(!feasible(['ab','b','ab'],2,false))
 // Artificial marker layout: repeated primary choices and long fixed slots.
 let z=['aa','a'.repeat(25),'b'.repeat(12),'bb'].join('daiin')
 verify(core.layouts(z,0).length===1&&core.layouts(z,1).length===1&&core.layouts(z,2).length===0)
 return [calls,possible,sep]
})
const {eq,fp,ser}=engine
function ck(v){if(!v)throw Error('invariant')}
function pinned(){
 let s=read(join(__dirname,'expected.jsonl'),'utf8')
 ck(hash(s)==='2e73d5e40f3521ef8bcfda5a153ce5c45744cc8add22dbce473e9a79231c8168')
 let [pre,score]=s.trimEnd().split('\n').map(l=>JSON.parse(l))
 ck(s===ser(pre)+ser(score))
 ck(eq(pre[2].map(r=>r[0]),[14,82,12,59])&&score.length===4)
 for(let [i,[sig,res,best,n,s,v]]of score.entries()){
  ck(n>0&&n<=pre[2][i][0]&&best<=s&&sig.length===64)
  ck(v.length===pre[2][i][1]&&v.length>0&&v.every(([a,b])=>a>0&&a<=b))
  ck(res.length===4)
  for(let [j,[q,x,r]]of res.entries()){
   ck(r>=0&&q>=r&&q<=pre[2][i][0]&&(q?r>0&&x>=best:x===-1&&r===0))
   ck(q>=v.filter(w=>w[j%2]<=1+(j>>1)).length)
   if(j%2)ck(q<=res[j-1][0]&&(!q||res[j-1][1]<=x))
   if(j>=2)ck(q>=res[j-2][0]&&(!res[j-2][0]||x<=res[j-2][1]))
  }
 }
 return [pre,score]
}
module.exports={engine,parse,tests,pinned}
if(require.main===module){
 const x=process.argv[2]
 if(x==='--toys'){
  ck(eq(tests(engine),[7352,3709,135]))
  console.log('PASS: 7352 dictionary-radius checks, including 135 free/first contrasts.')
 }else{
  const [pre,score]=pinned()
  if(x!=='--aggregates'){
   let file=read(x,'utf8')
   function data(){let {H,E}=parse(file);return engine.prepare(H,E)}
   let u=data()
   ck(eq(pre,u.pre)&&eq(u,data()))
   ck(eq(engine.rows(u),score))
  }
  console.log('PASS: reported gaps, pairs of free and first-anchored radii:',JSON.stringify(score.map(r=>r[5])))
 }
}
