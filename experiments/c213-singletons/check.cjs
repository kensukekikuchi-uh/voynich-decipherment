'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const core=(hash=>{
'use strict'
const ok=b=>{if(!b)throw Error('C209 check failed')},seq=n=>Array.from({length:n},(_,i)=>i)
const sum=a=>a.reduce((x,y)=>x+y,0),add=a=>a.reduce((x,y)=>x+y,0n)
const ser=x=>JSON.stringify(x)+'\n',eq=(x,y)=>ser(x)===ser(y)
const order=(a,b)=>{for(let j=0;j<Math.min(a.length,b.length);j++)if(a[j]!==b[j])return a[j]-b[j];return a.length-b.length}
const B=[]
function bin(n){
 if(!B[n]){
  let v=[1n]
  for(let j=1;j<=n;j++)v.push(v[j-1]*BigInt(n-j+1)/BigInt(j))
  B[n]=v
 }
 return B[n]
}
function advance(F,m,t){
 let nr=F[0].length,k=bin(m),H=seq(Math.min(t+1,F.length+1)).map(()=>Array(nr+m).fill(0n))
 for(let y=0;y<F.length;y++){
  let z=H[y],next=H[y+1]
  for(let i=0;i<nr;i++){
   let v=F[y][i];if(!v)continue
   z[i]+=v;z[i+m]+=v
   if(next)for(let j=1;j<m;j++)next[i+j]+=v*k[j]
  }
 }
 return H
}
function weight(F,h,b,t){
 let v=0n,l=bin(h)
 for(let i=0;i<F[0].length;i++){
  if(b-i<0||b-i>h)continue
  let w=0n
  for(let j=0;j<F.length&&j<=t;j++)w+=F[j][i]
  v+=l[b-i]*w
 }
 return v
}
// Enumerate all nondecreasing multiplicity vectors with entries >=2,
// reusing prefix products. Positive exponents above t never contribute.
function walk(m,e,t,fn){
 const path=[]
 function visit(n,remaining,min,F){
  if(n===0){if(remaining===0)fn(path,F);return}
  let start=n===1?remaining:min
  for(let x=start;x*n<=remaining;x++){
   ok(x>=min)
   path.push(x+2)
   visit(n-1,remaining-x,x,advance(F,x+2,t))
   path.pop()
  }
 }
 if(m===0){ok(e===0);fn([],[[1n]])}else visit(m,e,0,[[1n]])
}
function partitions(m,e){
 let a=Array(e+1).fill(0);a[0]=1
 for(let j=1;j<=m;j++)for(let i=j;i<=e;i++)a[i]+=a[i-j]
 return a[e]
}
// Bit b stands for b occurrences belonging to types repeated in B.
// q double singleton shares are fixed first. The identities of the
// m=2 types chosen for those shares do not affect feasibility.
function hitbits(v,q,r,s){
 if(q>v.length||q&&v[q-1]!==2)return 0n
 let h=s+1,n=(r+1)*h,F=Array(n).fill(0n);F[0]=1n
 for(let m of v.slice(q)){
  const G=Array(n).fill(0n)
  for(let u=0;u<n;u++){
   let bits=F[u];if(!bits)continue
   G[u]|=bits|(bits<<BigInt(m))
   if(m>=3&&u+h<n)G[u+h]|=bits|(bits<<BigInt(m-1))
   if(m>=4&&u%h<s)for(let j=2;j<=m-2;j++)G[u+1]|=bits<<BigInt(j)
  }
  F=G
 }
 return F[n-1]
}
function eligible(v,A,B,sa,sb,q,r,s,H){
 ok(H===sa+sb-2*q-r&&sa>=q+r&&sb>=q+r)
 ok(A+B===sum(v)+H)
 ok(A-sa+B-sb===sum(v)-2*q-r)
 return (hitbits(v,q,r,s)&(1n<<BigInt(B-sb)))!==0n
}
function tests(){
 let mc=0,sub=0,coeff=0,hbits=0,branches=0
 for(let n=1;n<=10;n++)for(let j=0;j<=n;j++){
  let M=n-j
  for(let r=0;r<=Math.floor(M/2);r++){
   if(!r&&M)continue
   let e=M-2*r,ct=0,previous=null
   walk(r,e,r,(v,F)=>{
    if(previous)ok(order(previous,v)<0);previous=v.slice();ct++;mc++
    let C=seq(n+1).map(()=>seq(r+1).map(()=>0n))
    let D=new Map()
    for(let mask=0;mask<2**n;mask++){
     let pos=0,q=0,r1=0,s=0,sb=0,b=0
     for(let m of v.concat(Array(j).fill(1))){
      let k=0;for(let i=0;i<m;i++)k+=mask>>pos++&1
      b+=k;if(k===1)sb++
      if(k&&k!==m){
       if(m===2)q++
       else if(k===1||m-k===1)r1++
       else s++
      }
     }
     C[b][q+r1+s]++;sub++
     let a=[q,r1,s].join(',')
     D.set(a,(D.get(a)||0n)|(1n<<BigInt(b-sb)))
    }
    for(let b=0;b<=n;b++){
     ok(add(C[b])===bin(n)[b])
     for(let t=0;t<=r;t++){
      ok(weight(F,j,b,t)===add(C[b].slice(0,t+1)));coeff++
     }
    }
    for(let q=0;q<=r;q++)for(let p=0;p+q<=r;p++)for(let s=0;s+p+q<=r;s++){
     ok((D.get([q,p,s].join(','))||0n)===hitbits(v,q,p,s));hbits++
    }
   })
   ok(ct===partitions(r,e))
  }
 }
 // Check append features from every abstract binary assignment on
 // two labels, plus one unseen type as a possible appended B token.
 for(let a of [0,1,2])for(let b of [0,1,2]){
  function old(x,y){return [Number(x+y>0),Number(x+y===1),Number(x>0&&y>0)]}
  let diff=old(a,b+1).map((v,i)=>v-old(a,b)[i])
  let expect=!a&&!b?[1,1,0]:b?(a+b===1?[0,-1,0]:[0,0,0]):[0,-Number(a===1),1]
  ok(eq(diff,expect));branches++
 }
 return [mc,sub,coeff,hbits,branches]
}
function run(raw){
 ok(hash(raw)==='88978dbf11584c6971ca18176a1c787d0172d348758a0e6d5d81403de3681f9d')
 let [A,newB,B,N,U,t,sa,sb,q,r,H]=JSON.parse(raw.trim().split('\n')[2])
 ok(A+B===N&&newB===B+1&&sa+sb-2*q-r===H)
 let scenarios=[[N,U,H,t],[N+1,U+1,H+1,t],[N+1,U,H,t],[N+1,U,H-1,t],[N+1,U,H-1,t+1],[N+1,U,H,t+1],[N,U,H,t]]
 let work=new Map()
 const buf=scenarios.map(([n,u,h,k],i)=>{
  let m=u-h,e=n-h-2*m,den=bin(n)[n-A],ct=0
  let low=den+1n,high=-1n,lo=[],hi=[]
  function accept(v,F){
   if(i===6&&!eligible(v,A,B,sa,sb,q,r,t-q-r,H))return
   if(i===6)scores.get(-2).push(v.slice())
   let w=weight(F,h,n-A,k)
   ok(w>=0n&&w<=den&&v.length===m&&sum(v)+h===n);ct++
   if(w<low){low=w;lo=[]}
   if(w===low)lo.push(v.slice())
   if(w>high){high=w;hi=[]}
   if(w===high)hi.push(v.slice())
  }
  let key=m+','+e
  if(!work.has(key))work.set(key,{m,e,lim:k,jobs:[]})
  let g=work.get(key);g.jobs.push(accept);g.lim=Math.max(g.lim,k)
  return ()=>{
   ok(ct>0&&(i===6||ct===partitions(m,e)))
   function extreme(n,arr){return [String(n),Number(n*1000000000000n/den),arr.length,hash(ser(arr.sort(order)))]}
   return [n,u,h,k,Number(i===6),ct,String(den),extreme(low,lo),extreme(high,hi)]
  }
 })
 for(let g of work.values()){
  let ct=0
  walk(g.m,g.e,g.lim,(v,F)=>{
   for(let fn of g.jobs)fn(v,F)
   ct++
  })
  ok(ct===partitions(g.m,g.e))
 }
 let z=buf.map(f=>f())
 ok(z[6][5]<=z[0][5])
 ok(BigInt(z[6][7][0])>=BigInt(z[0][7][0])&&BigInt(z[6][8][0])<=BigInt(z[0][8][0]))
 return ser(z)
}

// C212: rank upper limits and top-three rounded means.
function sorted(S){return Array.from(S,x=>JSON.parse(x)).sort(order)}
const rounded=(num,den)=>Math.floor((num*2+den)/(den*2))
function expand(z){return z.flatMap((n,d)=>Array(n).fill(d+1))}
function spectra(n,cap,max,w10,one,percent){
 let a=Array(max).fill(0),ans=[]
 function go(j,left,room){
  if(j===1){
   a[0]=left
   if(one!==null&&one!==left)return
   if(percent!==null&&rounded(100*left,n)!==percent)return
   let v=expand(a)
   if(v.length<3||v.at(-1)!==max)return
   if(rounded(10*(3*v.at(-1)+2*v.at(-2)+v.at(-3)),6)!==w10)return
   ans.push(a.slice());return
  }
  for(let x=Number(j===max);x<=room&&x*j<=left;x++){
   a[j-1]=x
   go(j-1,left-j*x,room-x)
  }
 }
 go(max,n,cap)
 return ans.sort(order)
}
function pred(v){
 const B=[]
 for(let i=0;i<v.length;i++)if(v[i]){
  let w=v.slice();w[i]--
  if(i>0)w[i-1]++
  B.push([w,i])
 }
 return B
}
// Each matched cell subtracts one type from each of two marginal bins.
// The ordered sequences of cell counts are distinct by construction.
function matrices(A,B,q,r,s,accept){
 let a=A.slice(),b=B.slice()
 const m=a.length,n=b.length,L=m*n,M=Array(L).fill(0)
 if(!m||!n||Math.min(a[0],b[0])<q)return
 M[0]=q;a[0]-=q;b[0]-=q
 let edge=[],inside=[]
 for(let i=1;i<L;i++)(i<n||i%n===0?edge:inside).push(i)
 function rec(p,k,last,K){
  if(p===k.length){
   if(last===0){
    if(k===edge)rec(0,inside,s,true)
    else accept(M,a,b)
   }
   return
  }
  let ix=k[p],i=Math.floor(ix/n),j=ix%n
  let lim=Math.min(a[i],b[j],last)
  let begin=(p+1===k.length)?last:0
  for(let z=begin;z<=lim;z++){
   a[i]-=z;b[j]-=z;M[ix]=z
   rec(p+1,k,last-z,K)
   a[i]+=z;b[j]+=z
  }
 }
 rec(0,edge,r,false)
}
function pool(M,a,b){
 let n=b.length,out=expand(a).map(x=>[x,0]).concat(expand(b).map(x=>[0,x]))
 for(let i=0;i<M.length;i++){
  for(let j=0;j<M[i];j++)out.push([1+Math.floor(i/n),1+i%n])
 }
 return out
}
function advanceType(a,b){return b>1?1:b===1?(a===0?3:2):a===0?0:a===1?4:5}
function updates(pool,removed){
 let v=pool.map(([a,b])=>a+b).filter(x=>x>1).sort((a,b)=>a-b),w=new Map()
 for(let [a,b] of pool.concat([[0,0]])){
  if(!removed.has(b))continue
  let c=advanceType(a,b),d=a+b,key=String([c,d])
  if(w.has(key))continue
  let u=v.slice()
  if(d>=2){let j=u.indexOf(d);ok(j>=0);u[j]++}
  else if(d===1)u.push(2)
  w.set(key,[c,u.sort((x,y)=>x-y)])
 }
 return [v,Array.from(w.values())]
}
function verify212(){
 let specs=0,triples=0,hit=0,caseCt=0,marg=0
 // Compare the rank enumerator against independent integer partitions.
 for(let n=5;n<=12;n++){
  let pool=[],S=new Set()
  function go(mx,left){
   if(left===0){
    if(pool.length>=3&&pool[0]===3&&pool.filter(d=>d>1).length<=4){
     let w=Math.round(10*(pool[0]/2+pool[1]/3+pool[2]/6))
     let v=[1,2,3].map(x=>pool.filter(d=>d===x).length)
     S.add(ser([w,v]))
    }
    return
   }
   for(let d=1;d<=Math.min(mx,left);d++){pool.push(d);go(d,left-d);pool.pop()}
  }
  go(3,n)
  for(let w=0;w<=30;w++)for(let a of spectra(n,4,3,w,null,null)){
   ok(S.delete(ser([w,a])));marg++
   ok(pred(a).every(([b,j])=>sum(expand(b))===n-1))
  }
  ok(!S.size)
 }
 for(let A of [[2,1,1],[1,2,0],[0,0,1],[2,0,0]])for(let B of [[2,1,0],[1,1,1],[0,0,1],[1,0,0]]){
  let aa=expand(A),bb=expand(B),used=new Set(),M=Array(9).fill(0),S=new Set()
  function pair(i){
   if(i===aa.length){S.add(ser(M));triples++;return}
   pair(i+1)
   for(let j=0;j<bb.length;j++)if(!used.has(j)){
    let k=(aa[i]-1)*3+(bb[j]-1)
    M[k]++;used.add(j);pair(i+1);used.delete(j);M[k]--
   }
  }
  pair(0);specs++
  for(let q=0;q<=4;q++)for(let r=0;r+q<=4;r++)for(let s=0;s+r+q<=4;s++){
   matrices(A,B,q,r,s,(M,a,b)=>{
    hit++;ok(S.delete(ser(M)))
    let z=pool(M,a,b),old=z.map(([x,y])=>x+y).filter(x=>x>1).sort((x,y)=>x-y)
    ok(z.filter(([x,y])=>x===1&&y===1).length===q)
    ok(z.filter(([x,y])=>Math.min(x,y)===1&&x+y>=3).length===r)
    ok(z.filter(([x,y])=>Math.min(x,y)>=2).length===s)
    for(let f=0;f<=3;f++){
     let [orig,w]=updates(z,new Set([f])),expected=new Set()
     ok(eq(orig,old))
     let F=z.concat([[0,0]])
     for(let [i,[x,y]] of F.entries())if(y===f){
      let row=F.map(([g,h],j)=>g+h+Number(i===j)).filter(d=>d>1).sort((a,b)=>a-b)
      let k=f===0?x===0?0:x===1?4:5:f===1?x?2:3:1
      expected.add(ser([k,row]))
     }
     ok(w.length===expected.size&&w.every(t=>expected.has(ser(t))));caseCt++
    }
   })
  }
  ok(!S.size)
 }
 return [specs,triples,hit,caseCt,marg]
}
function main212(src,data){
 ok(hash(src)==='88978dbf11584c6971ca18176a1c787d0172d348758a0e6d5d81403de3681f9d')
 ok(hash(data)==='5397c24c42ae8c7a4e0de68cef88ce7dc95ff9e8bcea9cb625b26f6f54101c6c')
 let [A,Y,B,N,U,t,sa,sb,q,r,H]=JSON.parse(src.trim().split('\n')[2])
 let [first,second]=data.trim().split('\n').map(JSON.parse)
 let Av=spectra(A,30-4,5,48,sa,null),Bv=spectra(Y,13-1,3,28,null,89)
 let byrank=[]
 for(let x=1;x<=26;x++)for(let y=1;y<=12;y++){
  if(sa+sb+x+y===U+t&&x*2<=A-sa&&y*2<=B-sb)byrank.push([sa+x,sb+y])
 }
 let Bpred=new Map()
 for(let b of Bv)for(let [o,j] of pred(b))if(o[0]===sb){
  let k=ser(o)
  if(!Bpred.has(k))Bpred.set(k,new Set())
  Bpred.get(k).add(j)
 }
 let counts=seq(7).map(i=>({c:i-1,n:0,old:new Set(),pairs:new Set(),all:new Set()})),J=[]
 for(let a of Av)for(let b of sorted(Bpred.keys())){
  if(sum(a)+sum(b)!==U+t)continue
  let used=0
  matrices(a,b,q,r,t-q-r,(M,ar,br)=>{
   let z=pool(M,ar,br)
   ok(z.length===U&&z.filter(([x,y])=>x+y===1).length===H)
   ok(sum(z.map(x=>x[0]))===A&&sum(z.map(x=>x[1]))===B)
   let [v,extra]=updates(z,Bpred.get(ser(b)))
   if(!extra.length)return
   used++
   let counted=new Set()
   for(let [c,w] of [[-1,v],...extra]){
    let R=counts[c+1]
    if(!counted.has(c)){R.n++;counted.add(c)}
    R.old.add(ser(v));R.pairs.add(ser([v,w]));R.all.add(ser(w))
   }
  })
  if(used)J.push([a,b])
 }
 ok(Av.length&&Bv.length&&J.length&&counts[0].n>0)
 return ser([Av,Bv,byrank,J,counts.map(({c,n,old,pairs,all})=>{
  if(!n)return [c,0]
  let other=c<0?first[6]:second[c],u=other[1],h=other[2],k=other[3],l=other.at(-2),g=other.at(-1)
  let nb=c<0?B:Y,den=bin(A+nb)[nb],arr=sorted(all)
  scores.set(c,arr)
  ok(String(den)===other.at(-3))
  let lo=den+1n,hi=-1n,low=[],high=[]
  for(let v of arr){
   ok(v.length===u-h&&sum(v)===A+nb-h)
   let w=weight(v.reduce((F,d)=>advance(F,d,k),[[1n]]),h,nb,k)
   ok(w>=BigInt(l[0])&&w<=BigInt(g[0]))
   if(w<lo){lo=w;low=[]}
   if(w===lo)low.push(v)
   if(w>hi){hi=w;high=[]}
   if(w===hi)high.push(v)
  }
  function ext(w,list){return [String(w),Number(w*1000000000000n/den),list.length,hash(ser(list))]}
  return [c,u,h,k,n,old.size,pairs.size,all.size,hash(ser(arr)),String(den),ext(lo,low),ext(hi,high)]
 })])
}

// A flag on a pooled singleton does not create a cross-list match.
// Each repeated type contributes its B-repeated token count (b), total
// within-list singletons (u), the B share of those (v), and overlap (t).
const scores=new Map()
function kd(b,u,v,t){return b+64*(u+64*(v+64*t))}
function advance3(D,m,bc,uc){
 ok(m>=3&&bc<64&&uc<64)
 let E=new Map(),terms=[]
 for(let j=0;j<=Math.min(m,bc+1);j++){
  let b=j>=2?j:0,u=Number(j===1||m-j===1),v=Number(j===1),t=Number(j>0&&j<m)
  terms.push([b,u,kd(b,u,v,t),bin(m)[j]])
 }
 for(let [p,v] of D){
  let b=p%64,u=(p>>6)%64
  for(let [db,du,k,w] of terms){
   if(b+db<=bc&&u+du<=uc)E.set(p+k,(E.get(p+k)||0n)+v*w)
  }
 }
 return E
}
function finish(D,m2,H,b,sa,sb){
 let F=new Map(),B=b-sb,d=sa+sb-H
 if(B<0||d<0)return F
 for(let [p,v] of D){
  let q=(d-((p>>6)%64))/2,f=(B-p%64)/2
  if(q<0||f<0||!Number.isInteger(q)||!Number.isInteger(f)||q+f>m2)continue
  let z=sb-((p>>12)%64)-q
  if(z<0||z>H)continue
  let w=bin(m2)[q]*(1n<<BigInt(q))*bin(m2-q)[f]*bin(H)[z]
  let t=(p>>18)+q
  F.set(t,(F.get(t)||0n)+w*v)
 }
 return F
}
function testU(){
 let nt=0,ns=0,ct=0,impossible=0,forced=0,variable=0
 for(let n=1;n<=9;n++)for(let H=0;H<=n;H++)for(let m=0;2*m<=n-H;m++){
  if(!m&&n!==H)continue
  walk(m,n-H-2*m,0,V=>{
   nt++;let A=new Map(),G=V.concat(Array(H).fill(1))
   for(let k=0;k<2**n;k++){
    let a=0,b=0,t=0,i=0,p=0
    for(let d of G){
     let j=0;for(let l=0;l<d;l++)j+=(k>>i++)&1
     if(d-j===1)a++;if(j===1)b++
     if(j>0&&d>j)t++
     p+=j
    }
    let name=String([p,a,b,t])
    A.set(name,(A.get(name)||0n)+1n);ns++
   }
   let L=V.filter(d=>d>=3),D=L.reduce((P,m)=>advance3(P,m,n,n),new Map([[0,1n]]))
   for(let p=0;p<=n;p++)for(let a=0;a<=n-p;a++)for(let b=0;b<=p;b++){
    let F=finish(D,V.length-L.length,H,p,a,b)
    if(!F.size)impossible++;else if(F.size===1)forced++;else variable++
    for(let t=0;t<=m;t++){ok((F.get(t)||0n)===(A.get(String([p,a,b,t]))||0n));ct++}
    ok(Array.from(F.keys()).every(t=>t>=0&&t<=m))
   }
  })
 }
 ok(!!impossible&&!!forced&&!!variable)
 return [nt,ns,ct,impossible,forced,variable]
}
function checkU(src,base,novel){
 ok(hash(novel)==='a48e94184d3f2920af2635baa91bc88348c228160503ffcaac0b738631c6c5b5')
 scores.clear()
 scores.set(-2,[])
 let old=run(src)
 ok(old===base.split('\n')[0]+'\n')
 let next=main212(src,base)
 ok(next===novel)
 let R=JSON.parse(next)[4]
 let S=[-2,-1,0,4,5].map(c=>{
  let arr=scores.get(c).sort(order),d=hash(ser(arr))
  let p=c===-2?JSON.parse(old)[6]:R[c+1]
  ok((c===-2&&arr.length===p[5])||(c!==-2&&d===p[8]&&arr.length===p[7]))
  return [c,p[2],p[3],arr.length,d]
 })
 return ser([hash(old),hash(next),S])
}
function workU(receipt){
 let [a,b,groups]=JSON.parse(receipt)
 ok(a==='aa7414cf3a6608f5427b71aeb06eea895b4f196db80635d4fa73a1b5fdc387ba'&&b==='a48e94184d3f2920af2635baa91bc88348c228160503ffcaac0b738631c6c5b5')
 let limit=Math.max(...groups.map(([c,H])=>238+207+Number(c>=0)-H))
 ok(limit===19)
 let out=[],tree={children:new Map(),leaves:[]}
 for(let [c,H,t,n,d] of groups){
  let V=scores.get(c)
  ok(hash(ser(V))===d&&n===V.length)
  let log=[]
  for(let v of V){
   let node=tree,count2=0
   for(let x of v){
    if(x===2){count2++;continue}
    if(!node.children.has(x))node.children.set(x,{children:new Map(),leaves:[]})
    node=node.children.get(x)
   }
   node.leaves.push([v,count2,H,233+Number(c>=0),207+Number(c>=0),t,log])
  }
  out.push([c,n,log])
 }
 function visit(node,D){
  for(let [v,m2,H,b,sb,t,log] of node.leaves){
   ok(b-sb===26&&238+sb-H<=limit&&v.length<64&&sum(v)+H===299+b)
   let F=finish(D,m2,H,b,238,sb),num=0n,den=0n
   for(let [k,z] of F){den+=z;if(k<=t)num+=z}
   ok(num>0n&&num<=den&&F.has(t))
   log.push([v,String(num),String(den),Math.min(...F.keys()),Math.max(...F.keys())])
  }
  for(let [m,child] of node.children)visit(child,advance3(D,m,26,limit))
 }
 visit(tree,new Map([[0,1n]]))
 return ser(out.map(([c,n,L])=>{
  ok(L.length===n)
  L.sort((x,y)=>order(x[0],y[0]))
  let lo=[1n,0n],hi=[-1n,1n],minList=[],maxList=[],pass=0,forced=0
  for(let [v,a,b,p,q] of L){
   let u=BigInt(a),w=BigInt(b)
   if(200n*u<=w)pass++
   if(p===q)forced++
   if(u*lo[1]<w*lo[0]){lo=[u,w];minList=[]}
   if(u*lo[1]===w*lo[0])minList.push(v)
   if(u*hi[1]>w*hi[0]){hi=[u,w];maxList=[]}
   if(u*hi[1]===w*hi[0])maxList.push(v)
  }
  function bound(x,v){return [Number(1000000000000n*x[0]/x[1]),v.length,hash(ser(v))]}
  let p=L.map(z=>z[3]),q=L.map(z=>z[4])
  return [c,n,pass,forced,Math.min(...p),Math.max(...q),Math.min(...q),Math.max(...p),hash(ser(L)),bound(lo,minList),bound(hi,maxList)]
 }))
}
return {tests:()=>[tests(),verify212(),testU()],replay:checkU,run:workU}


})(hash)
const check=x=>{if(!x)throw Error('C213 mismatch')}
const mode=process.argv[2]
check(['--toys','--full'].includes(mode))
check(JSON.stringify(core.tests())==='[[138,66962,3656,1491,9],[16,276,140,560,46],[96,23954,38687,11480,2023,102]]')
if(mode==='--full'){
 const first=raw(['..','c202-labels','expected.jsonl'])
 const second=raw(['..','c209-overlap','expected.jsonl'])
 const third=raw(['..','c212-ranks','expected.jsonl'])
 const rec=core.replay(first,second,third)
 check(hash(rec)==='4f2a27fe6ea703f2340dc8906326ffb9109287e7862fb35f71bcedbb8760b104')
 const out=core.run(rec)
 check(hash(out)==='5ac9af2f6c1f9224f5995a731f8cd614da88196852ceb3a21b511e960f03019c'&&raw(['expected.jsonl'])===out)
}
console.log('C213: checks passed',mode)
