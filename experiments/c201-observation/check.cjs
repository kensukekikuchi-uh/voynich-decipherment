'use strict'
const {join}=require('node:path')
const {readFileSync}=require('node:fs')
const sha=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const lock=(s,w)=>{if(sha(s)!==w)throw Error('record changed')}
const asLine=x=>JSON.stringify(x)+'\n'
const calc=(()=>{
'use strict'
function ok(x){if(!x)throw Error('panel invariant')}
const seq=n=>Array.from({length:n},(_,i)=>i)
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
function unique(x){return [...new Set(x)]}
function pc(x){
  x-=(x>>>1)&0x55555555
  x=(x&0x33333333)+((x>>>2)&0x33333333)
  return ((((x+(x>>>4))&0x0f0f0f0f)*0x01010101)>>>24)
}
function parse(file){
  const a=JSON.parse(file.split('\n')[0])
  let ref=[]
  for(let m of [29,31])for(let [p,c,l,h] of [[7,[],7,9],[5,[8,15],7,9],[5,[9,15],15,16],[5,[9,16],22,26]])
    for(let t=l;t<=h;t++)ref.push([m,p,t,c])
  ok(eq(a,ref))
  return a
}
function tags([m,p,t,cc]){
  const v=seq(26).map(k=>{
    let i=k+1
    if(i===t)return 0
    let j=i+Number(i<t)
    return 1+(j-1-Math.max(1,...cc.filter(d=>d<j)))%p
  })
  ok(eq(v.slice(0,5),[1,2,3,4,5]))
  for(let r=0;r<5;r++)if(m>>r&1)ok(v[1+r]&&v[1+r]===v[9+r]&&v[1+r]===v[16+r])
  return v
}
// Distinct nonblank tag pairs form edges of a simple bipartite graph.
// Leaving a cell out costs as many inspected positions as it contains.
function instance(a,b){
  const C=[],D={},n=a.length
  for(let i=0;i<n;i++){
    let x=a[i],y=b[i],k=x+','+y
    if(!x||!y)continue
    if(!D[k]){D[k]=[x,y,0];C.push(D[k])}
    D[k][2]|=1<<i
  }
  ok(C.length<25)
  return [n,C]
}
function dimension(C){
  let deg={}
  for(let [r,c] of C)for(let x of ['r'+r,'c'+c])deg[x]=1+(deg[x]||0)
  return Math.max(1,...Object.values(deg))
}
// All inclusion-minimal erasures making agreement possible
function costs(C,cap){
  const X={},Y={},ans=[]
  function rec(i,removed){
    if(i===C.length){
      for(let [x,y,f] of C)if((f&removed)&&(X[x]||0)<cap&&(Y[y]||0)<cap)return
      ans.push(removed)
      return
    }
    let [x,y,f]=C[i]
    if((X[x]||0)<cap&&(Y[y]||0)<cap){
      X[x]=1+(X[x]||0);Y[y]=1+(Y[y]||0)
      rec(i+1,removed)
      X[x]--;Y[y]--
    }
    rec(i+1,removed|f)
  }
  rec(0,0)
  ok(ans.length)
  return ans
}
function antichain(arr){
  let sorted=unique(arr).sort((x,y)=>pc(x)-pc(y)||x-y),out=[]
  for(let m of sorted)if(!out.some(d=>(d&m)===d))out.push(m)
  return out
}
function dist(F,s){
  let best=31
  for(let f of F)best=Math.min(best,pc(f&s))
  return best
}
function spots(n,s){return seq(n).filter(i=>s>>i&1).map(i=>i+1)}
function lex(x,y){let a=x^y;return !!(x&(a&-a))}
function panels(n,arr,r){
  const full=2**n-1
  if(dist(arr,full)<r)return [-1,0,[]]
  for(let k=r;k<=n;k++){
    let first=0,count=0
    // Iterate all k-subsets in increasing bitmask order.
    next:for(let s=(1<<k)-1;s<=full;){
      let old=s,l=s&-s,z=s+l
      s=z|Math.floor((z^s)/4/l)
      for(let j=0;j<arr.length;j++){
        let d=old&arr[j]
        if(r>1)d&=d-1
        if(r>2)d&=d-1
        if(!d)continue next
      }
      if(!count||lex(old,first))first=old
      count++
    }
    if(count){ok(dist(arr,first)>=r);return [k,count,spots(n,first)]}
  }
  throw Error('complete panel unexpectedly missing')
}
// Independent check: maximize agreement while processing one left tag
// at a time, packing used capacities of right tags in bases cap+1.
function byRow(C,S,cap){
  const d=unique(C.map(q=>q[1])),base=cap+1
  const A=unique(C.map(q=>q[0])),buckets=A.map(i=>C.filter(c=>c[0]===i).map(([x,y,f])=>[base**d.indexOf(y),pc(f&S)]))
  const seen=A.map(()=>new Map())
  function go(i,v){
    if(i===buckets.length)return 0
    if(seen[i].has(v))return seen[i].get(v)
    let best=0
    function assign(j,left,V,total){
      let l=buckets[i]
      if(j===l.length||left===0){best=Math.max(best,total+go(i+1,V));return}
      const [r,weight]=l[j]
      assign(j+1,left,V,total)
      if(weight>0&&Math.floor(V/r)%base<cap)assign(j+1,left-1,V+r,total+weight)
    }
    assign(0,cap,v,0)
    seen[i].set(v,best);return best
  }
  return C.reduce((s,[x,y,f])=>s+pc(S&f),0)-go(0,0)
}
function solve(input){
  const out=[],P=[]
  for(let m of [29,31]){
    let z=input.filter(a=>a[0]===m),F=[null,[],[]],graphs=[],full=2**26-1
    for(let x of z.filter(a=>a[1]===7))for(let y of z.filter(a=>a[1]===5)){
      const [n,C]=instance(tags(x),tags(y))
      let d=[]
      for(let c of [1,2]){
        const M=costs(C,c),v=dist(M,full)
        ok(v===byRow(C,full,c))
        d.push(v);F[c].push(...M)
      }
      let u=dimension(C)
      ok(byRow(C,full,u)===0)
      if(u>1)ok(byRow(C,full,u-1)>0)
      out.push([m,x[2],y[3],y[2],...d,u])
      graphs.push(C)
    }
    for(let c of [1,2]){
      let red=antichain(F[c])
      for(let r of [1,2,3]){
        let v=panels(26,red,r)
        P.push([m,c,r,...v])
        if(v[0]<0){ok(graphs.some(C=>byRow(C,full,c)<r));continue}
        const S=v[2].reduce((b,i)=>b|1<<(i-1),0)
        ok(v[2].length===v[0]&&graphs.every(C=>byRow(C,S,c)>=r))
        for(let i of v[2])ok(dist(F[c],S^(1<<(i-1)))<r)
      }
    }
  }
  ok(out.length===60&&P.length===12)
  ok(eq(out.slice(0,30).map(v=>v.slice(1)),out.slice(30).map(v=>v.slice(1))))
  ok(eq(P.slice(0,6).map(v=>v.slice(1)),P.slice(6).map(v=>v.slice(1))))
  return [out,P]
}
function toy(){
  // Enumerate all partitions separately before comparing the two.
  function parts(A,cap,must){
    let x=[],ans=[]
    function extend(k){
      let i=x.length
      if(i<A.length){
        for(let j=0;j<=k;j++){
          x.push(j);extend(Math.max(k,j+1));x.pop()
        }
        return
      }
      if(must.some(([a,b])=>x[a]!==x[b]))return
      let p={},r={}
      for(let j=0;j<i;j++)if(A[j]){
        if((r[x[j]]||A[j])!==A[j])return
        r[x[j]]=A[j]
        ;(p[A[j]]??=new Set()).add(x[j])
        if(p[A[j]].size>cap)return
      }
      ans.push(x.slice())
    }
    extend(0)
    return ans
  }
  let cases=0,completed=0,checks=0
  for(let n=3;n<=7;n++)for(let seed=0;seed<12;seed++){
    let a=seq(n).map(i=>1+(seed+i)%3),b=seq(n).map(i=>1+((i+seed)>>1)%2)
    if(seed%3!==0)a[(seed+2)%n]=0
    if(seed%4)b[(3*seed+1)%n]=0
    let must=[]
    if(seed%2&&n>4){a[n-1]=a[0]=1;b[n-1]=b[0]=2;must.push([0,n-1])}
    let C=instance(a,b)[1]
    for(let c of [1,2]){
      let A=parts(a,c,must),B=parts(b,c,must),direct=seq(2**n).map(()=>false)
      for(let x of A)for(let y of B){
        completed++
        let conflicts=[]
        for(let j=1;j<n;j++)for(let i=0;i<j;i++)if((x[i]===x[j])!==(y[i]===y[j]))conflicts.push((1<<i)|(1<<j))
        for(let s=0;s<2**n;s++)if(!direct[s]&&!conflicts.some(f=>(s&f)===f))direct[s]=true
      }
      let cost=costs(C,c),ds=direct.map((yes,s)=>{
        let hi=0
        for(let t=s;t;t=(t-1)&s)if(direct[t])hi=Math.max(hi,pc(t))
        let d=pc(s)-hi
        ok(d===dist(cost,s)&&d===byRow(C,s,c));checks++
        return d
      })
      for(let r of [1,2,3]){
        let a=seq(ds.length).filter(i=>ds[i]>=r).map(i=>spots(n,i)).sort((x,y)=>x.length-y.length||x.join('').localeCompare(y.join('')))
        let v=a.length?[a[0].length,a.filter(x=>x.length===a[0].length).length,a[0]]:[-1,0,[]]
        ok(eq(v,panels(n,cost,r)))
      }
      cases++
    }
  }
  return [cases,completed,checks]
}
function align(input,original){
 let out=[]
 for(let m of [29,31])for(let u of [0,9,16,22,23,26]){
  let F=[],num=0
  for(let [mask,t,cuts,v,d1,d2] of original){
   if(mask!==m||(u===0?t!==v:Math.max(t,v)>u))continue
   let a=tags([m,7,t,[]]),b=tags([m,5,v,cuts])
   const C=instance(a,b)[1],cost=costs(C,2)
   ok(byRow(C,(1<<26)-1,2)===d2)
   F.push(...cost);num++
  }
  const result=panels(26,antichain(F),1)
  out.push([m,u,num,dist(F,(1<<26)-1),...result,dist(F,1|32|(1<<25))])
 }
 return out
}
return {toy,parse,solve,align}
})()
const t=calc.toy()
if(JSON.stringify(t)!=='[120,17805,5952]')throw Error('toy')
const flag=process.argv[2]
if(flag==='--toys')console.log(t)
else if(flag==='--full'){
 const first=readFileSync(join(__dirname,'../c198-identities/expected.jsonl'),'utf8').split('\n')[0]+'\n'
 lock(first,'db3de96658c518d7e8a5537a31bcabffe2d0c1ae697a3bc1d90185236bdc0071')
 const a=calc.parse(first)
 if(asLine(a)!==first)throw Error('input lines')
 const totals=calc.solve(a)
 const previous=first+totals.map(asLine).join('')
 lock(previous,'e8edb75823b9dddb67f00fc378f6e4d039dad297fdc54659fed3eeaf7395aba5')
 const extra=calc.align(a,totals[0])
 const result=previous+asLine(extra)
 const answer=readFileSync(join(__dirname,'expected.jsonl'),'utf8')
 lock(answer,'fc1dc9d07ca502d8dcd8997717296772c04a35a7479d803ce2448ce6a1b2874e')
 if(result!==answer)throw Error('summary mismatch')
 console.log('30 placement pairs per mask; 12 panels and 12 follow-up rows verified')
}else throw Error('choose --toys or --full')
