'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const core=(hash=>{
const ser=x=>JSON.stringify(x)+'\n', ok=x=>{if(!x)throw Error('C230 invariant')},R=n=>Array.from({length:n},(_,j)=>j)
function result(n,U){
 let k=Math.min(U,n),loss=n-k,q=Math.floor(n/k),r=n-q*k
 ok(k>0)
 return [U,loss,Math.ceil(loss/2),q*(q-1)/2*k+q*r]
}
function step(n,u,v,s){
 return result(n,s===0?u:Math.min(v,u+s))
}
function prep(f){
 ok(hash(f)==='d216ca31cb8c8e8c3ebcf386e5d1c7638875363829d9c4b8aa237d35bf47b284')
 let [head,obj]=f.trim().split('\n').map(JSON.parse)
 ok(head[0]==='4d92e2b5c219595e4db00c60a45275143b8510fd50435e344ee960fd62ae0c2b')
 const hex=x=>/^[a-f0-9]{64}$/.test(x)
 let roots={}
 ok(Object.keys(head[1]).length===12&&Object.keys(obj).length===96)
 for(let key of Object.keys(obj).sort()){
  ok(/^W[01](IT|RF|ZL)[LR][LR][FQ][01]$/.test(key))
  let [H,N,A,L,B,id]=obj[key], [n,x,d]=head[1][key.slice(2,4)+key.slice(5,7)]
  ok(N>=H+1&&hex(id)&&hex(d)&&n===(key.slice(2,4)==='IT'?1059:1060)&&x<=n&&(key[6]==='F'||x===n))
  ok(typeof H==='number'&&A.length===H+1&&A[0][0]===0)
  ok(A.every(([r,l,b],i)=>Number.isInteger(r)&&Number.isInteger(l)&&Number.isInteger(b)&&b>=0&&b<=l&&l<=359&&r<=x&&(i===0||A[i-1][0]<=r)))
  for(let j of [1,2])ok(Math.min(359,...A.map(a=>a[0]+a[j]))===[0,L,B][j])
  if(key[6]==='F')continue
  let label=key.slice(0,6)
  let a=roots[label]??=[label,H]
  ok(a[1]===H&&a.length===2+Number(key[7]))
  a.push(B)
 }
 let out=Object.values(roots)
 ok(out.length===24&&out.every(a=>a.length===4))
 return out
}
function run(roots){
 return ser(roots.map(([key,H,u,v])=>[key,H,u,v,[243,330,359].map(n=>{
  let f=R(n+1).map(s=>step(n,u,v,s))
  return [n,[f[0],f[1],f[n],hash(ser(f))]]
 })]))
}
// The rest is synthetic only.
const len=x=>{let k=0;while(x){k++;x&=x-1}return k}
function graph(n,edges){
 let a=Array(n).fill(0),al=0,w=[0]
 for(let [i,j] of edges){a[i]|=1<<j;a[j]|=1<<i}
 for(let mask=1;mask<1<<n;mask++){
  let free=true,t=mask&-mask,i=Math.log2(t)
  let best=w[mask^t]
  for(let j=0;j<n;j++)if(mask>>j&1){
   if(a[j]&mask)free=false
   if(a[i]>>j&1)best=Math.max(best,1+w[mask^t^1<<j])
  }
  w.push(best);if(free)al=Math.max(al,len(mask))
 }
 return [al,w.at(-1),edges.length]
}
const get=(x,s)=>x.split('#')[0].slice(s)
const agree=(x,y)=>x.startsWith(y)||y.startsWith(x)
const lcp=(x,y)=>{let i=0;while(i<x.length&&x[i]===y[i])i++;return i}
function toyBound(A,Y,r){
 let H=0
 for(let i=0;i<A.length;i++)for(let j=0;j<i;j++)H=Math.max(H,lcp(A[i],A[j]))
 let options=Y.map(x=>R(r+1).map(s=>get(x,s)))
 let T=new Set(options.flat().map(x=>x.slice(0,H).padEnd(H,'?')))
 let upper=A.length
 for(let j=0;j<=H;j++){
  let z=options.filter(a=>a.every(x=>x.length>=j))
  function dp(g,t){
   let group=A.filter(x=>x.startsWith(g))
   let bound=z.filter(op=>op.some(x=>agree(x,t))).length
   let kids=[...new Set(group.filter(x=>x.length>g.length).map(x=>x.slice(0,g.length+1)))]
   let x=group.length
   for(let c of kids){
    let size=group.filter(q=>q.startsWith(c)).length
    if(size<2)continue
    let best=Math.max(...[...T].filter(q=>q.startsWith(t)).map(q=>dp(c,q.slice(0,c.length))))
    x+=best-size
   }
   return Math.min(x,bound)
  }
  upper=Math.min(upper,Y.length-z.length+dp('',''))
 }
 return upper
}
function tests(){
 let ng=0,nw=0,nt=0,ns=0,ne=0,nh=0
 for(let n=1;n<=6;n++){
  let edges=R(n).flatMap(i=>R(i).map(j=>[i,j])),mins=R(n+1).map(()=>[1e3,1e3])
  for(let b=0;b<1<<edges.length;b++){
   let G=edges.filter((_,i)=>(b>>i)&1),[a,m,e]=graph(n,G)
   ng++;let v=mins[a];v[0]=Math.min(v[0],m);v[1]=Math.min(v[1],e)
  }
  for(let k=1;k<=n;k++){
   ok(ser(mins[k])===ser(result(n,k).slice(2)));nw++
  }
 }
 function trial(A,Y){
  let n=A.length,u=toyBound(A,Y,0),v=toyBound(A,Y,1)
  let H=Math.max(...A.map(x=>x.length));nt++
  function place(W,Z){
   if(Z.length){for(let i=0;i<Z.length;i++)place([...W,Z[i]],[...Z.slice(0,i),...Z.slice(i+1)]);return}
   for(let b=0;b<1<<n;b++){
    let g=[],P=W.map((q,i)=>get(q,b>>i&1))
    for(let i=0;i<n;i++)for(let j=0;j<i;j++){
     let h=lcp(A[i],A[j])
     if(!agree(P[i].slice(0,h),P[j].slice(0,h)))g.push([i,j])
    }
    let [a,m,e]=graph(n,g),[U,d,M,E]=step(n,u,v,len(b))
    ok(a<=U&&n-a>=d&&m>=M&&e>=E);ns++;ne+=e
    // Test existence of a single nested extension on every independent subset.
    for(let mask=1;mask<1<<n;mask++){
     if(g.some(([i,j])=>(mask>>i&1)&&(mask>>j&1)))continue
     let assigned=new Map()
     for(let i=0;i<n;i++)if(mask>>i&1)for(let l=1;l<=Math.min(A[i].length,P[i].length);l++){
      let x=A[i].slice(0,l)
      ok(!assigned.has(x)||assigned.get(x)===P[i][l-1])
      assigned.set(x,P[i][l-1])
     }
     for(let i=0;i<n;i++)if(mask>>i&1){
      let q=R(A[i].length).map(j=>assigned.get(A[i].slice(0,j+1))??'?').join('')
      ok(agree(q,P[i]))
     }
     nh++
    }
   }
  }
  place([],Y)
 }
 trial(['aaa','aaa','aab','a'],['x##yy','xy','y',''])
 trial(['aa','ab','aa','aa','ba'],['x','x#y','xyy','zxx','y#'])
 let seed=120486,random=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>8)%n}
 for(let j=0;j<28;j++){
  let n=3+random(2),a=R(n).map(()=>R(1+random(4)).map(()=>'ab'[random(2)]).join('')),y=R(n).map(()=>R(random(5)).map(()=>'xxyy#'[random(5)]).join(''))
  trial(a,y)
 }
 return [ng,nw,nt,ns,ne,nh]
}
return {prep,run,tests}
})(hash)
const check=x=>{if(!x)throw Error('C230 mismatch')}
const mode=process.argv[2]
check(['--toys','--full'].includes(mode))
check(JSON.stringify(core.tests())==='[33867,21,30,10944,10652,170474]')
if(mode==='--full'){
 const first=raw(['..','c125-wildcards','expected.jsonl'])
 const input=core.prep(first)
 check(hash(JSON.stringify(input)+'\n')==='8e23b68b4a961002cf6915bf4509bff1c3b3d0b86d4b8931ba19e8969855fc84')
 const out=core.run(input)
 check(hash(out)==='edca953c5cf75f3956437b7e7429c2b3422db2dfdb30837c0cc192e4c3e2ebda'&&raw(['expected.jsonl'])===out)
}
console.log('C230: checks passed',mode)
