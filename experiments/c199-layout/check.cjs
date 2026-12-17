'use strict'
const {join}=require('node:path')
const {readFileSync}=require('node:fs')
const hash=x=>require('node:crypto').createHash('sha256').update(x).digest('hex')
const calc=(hash=>{
'use strict'
const ok=(p,s='invariant')=>{if(!p)throw Error(s)}
const arr=(n,f)=>Array.from({length:n},(_,i)=>f(i))
const sum=y=>y.reduce((a,b)=>a+b,0n)
const eq=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i])
const C=(n,k)=>{
 if(k<0||k>n)return 0n
 k=Math.min(k,n-k);let u=1n
 for(let j=1;j<=k;j++)u=u*BigInt(n+1-j)/BigInt(j)
 return u
}
function gcd(a,b){while(b)[a,b]=[b,a%b];return a}
function display([h,a,b]){
 const g=gcd(a,b);a/=g;b/=g
 ok(a>=0n&&a<=b&&gcd(a,b)===1n)
 let t=a===0n?-1:0
 if(t===0)for(let r=10n*a;r<=b;r*=10n)t++
 ok(a===0n||(a*10n**BigInt(t)<=b&&a*10n**BigInt(t+1)>b))
 const q=(a*10n**12n+b-1n)/b
 ok(q*b>=a*10n**12n&&(q-1n)*b<a*10n**12n)
 return [h,t,Number(q),hash(a+'/'+b+'\n')]
}
function direct(B,R,D){
 let s=R-1,M=B-s
 return arr(D+1,j=>{
   let z=j===0?C(s,D):0n
   for(let k=j+1;k<=D;k++)z+=C(s,D-k)*C(k-1,j)*C(M-k+1,k-j)
   return z
 })
}
// Initial count for each k at j=0, then advance j by the binomial ratio.
function series(B,R,D){
 let s=R-1,M=B-s;ok(0<=D&&D<=B&&B>=R&&R>=1)
 if(M<2*D||s<D){let z=direct(B,R,D);return j=>z[j]||0n}
 const row=[C(s,D)]
 for(let k=0;k<D;k++){
   const n=(D-k)*(M-2*k+1)*(M-2*k), d=(s-D+k+1)*(M-k+1)*(k+1)
   ok(Number.isSafeInteger(n)&&Number.isSafeInteger(d)&&n>0&&d>0)
   row.push(row[k]*BigInt(n)/BigInt(d))
 }
 let cursor=0
 return j=>{
   ok(j===cursor++);if(!j)return sum(row)
   let total=0n
   for(let k=j+1;k<=D;k++){
     let n=(k-j)*(k-j+1),d=j*(M-2*k+j+1)
     row[k]=row[k]*BigInt(n)/BigInt(d)
     total+=row[k]
   }
   return total
 }
}
function mass(B,R,D,m){
 ok(m>=1&&B>=R&&D<=B&&R>=1)
 if(D<m)return [1,0n,1n]
 if(B>1&&(D-m)*B*(B-1)>(B-R)*D*(D-1))return [0,1n,1n]
 const den=C(B,D),gen=series(B,R,D)
 let top=0n,bottom=den,S=0n
 for(let j=0;j<=D-m;j++){S+=gen(j);top+=S}
 for(let h=1;h<=m;h++){
   if(h===m||BigInt(h)*(S+=gen(D-m+h))>=top)
      return top<=bottom?[h,top,bottom]:[0,1n,1n]
   bottom+=den;top+=S
 }
 throw Error('missing minimum')
}
function threshold(N,R,L,hi){
 const f=d=>mass(N-R+d,R,d,L)
 const small=([h,a,b])=>200n*a<=b
 let left=L-1,right=hi+1
 while(left+1<right){
    let d=Math.floor((left+right)/2)
    if(small(f(d)))left=d
    else right=d
 }
 const last=f(left),next=f(left+1)
 ok(small(last)&&(left===hi||!small(next)))
 const z=10000*(left+1),w=N-R+left+1
 const b=Math.floor((z-1)/w)
 ok(b*w<z&&(b+1)*w>=z)
 return [left,b,display(last),display(next)]
}
const source='069fb64f2d3c5825256f19e7c9933fe21808f36e2c9d6c2c64e6ef5f4e88f49c'
function input(raw){
 ok(hash(raw)===source)
 const [[_,p],a,b]=raw.trimEnd().split('\n').map(JSON.parse)
 return ['ZL','IT','RF'].map(key=>{
   const [N,R,T,G]=p[key],L=a[key][0]
   ok(T===N-R&&L===b[key][0])
   const rest=[a,b].flatMap(z=>{
     const [l,u,v,w,y,q,I,c,d,h]=z[key]
     ok(y&&q&&Math.max(u,v,w)<=156&&l<=c&&c<=d)
     ok(h.reduce((x,y)=>x+y,0)===G&&h[0]+c===G&&h.reduce((x,y,i)=>x+y*i,0)===d)
     ok(R-1>=d&&T-(R-1)>=d&&N<50000&&d<5000&&L>1)
     return [c,d]
   })
   return [key,N,R,L,...rest]
 })
}
function results([key,N,R,L,c,d,c2,d2]){
 const u=(x,y)=>display(mass(N-R+x,R,x,y))
 return [key,...threshold(N,R,L,d),u(d,c),u(d2,c2),u(d,L),u(d2,L)]
}
function toys(){
 let checks=0, layouts=0, fast=0, inserts=0, boundaries=0
 const bits=(x,n)=>arr(n,i=>(x>>i)&1)
 const runs=(w,e)=>{
   let K=0,j=0
   for(let row of e){let prev=0;for(let i=0;i<row;i++){let v=w[j++];if(v&&!prev)K++;prev=v}}
   ok(j===w.length);return K
 }
 const stars=(B,R)=>[...Array(R-1).fill(1),B-R+1]
 const hist=(B,plan)=>{
   let z=arr(B+1,d=>Array(d+1).fill(0n))
   for(let x=0;x<2**B;x++){
     let s=bits(x,B),d=s.reduce((a,b)=>a+b),k=runs(s,plan);z[d][d-k]++
   }
   return z
 }
 const hinge=(H,t)=>sum(H.map((v,j)=>v*BigInt(Math.max(0,H.length-1-j-t))))
 const vec=(B,r,f,a=[])=>{
   if(r===1){f([...a,B]);return}
   for(let b=0;b<=B;b++)vec(B-b,r-1,f,[...a,b])
 }
 for(let B=1;B<=8;B++)for(let R=1;R<=Math.min(4,B);R++){
    let extreme=stars(B,R),Y=hist(B,extreme),out=Array(2**(B+1)).fill(0)
    for(let i=0;i<2**B;i++){
      const s=bits(i,B),k=runs(s,extreme)
      for(let f=0;f<=B;f++){
        let e=s.slice();e.splice(f,0,1)
        ok(k<=runs(e,stars(B+1,R)));inserts++
        out[e.reduce((x,y,j)=>x+y*2**j,0)]++
      }
    }
    out.forEach((v,i)=>ok(v===bits(i,B+1).reduce((x,y)=>x+y,0)))
    for(let d=0;d<=B;d++){
      let h=Y[d],cnt=C(B,d),g=series(B,R,d)
      if(B-R+1>=2*d&&R-1>=d)fast++
      ok(sum(h)===cnt&&eq(h,direct(B,R,d))&&eq(h,arr(d+1,g)))
      for(let m=1;m<=B+1;m++){
        const [H,A,E]=mass(B,R,d,m)
        let q=0,top=1n,den=1n
        for(let t=1;t<=m;t++){
           let u=hinge(h,m-t),w=cnt*BigInt(t)
           if(u*den<top*w||(!q&&u*den===top*w)){q=t;top=u;den=w}
        }
        ok(H===q&&A*den===top*E)
      }
    }
    vec(B,R,p=>{
      layouts++;const z=hist(B,p)
      for(let d=0;d<=B;d++){
        for(let u=-1;u<=d;u++){
          ok(hinge(z[d],u)<=hinge(Y[d],u));checks++
        }
      }
    })
 }
 ok(eq(hist(4,[2,2])[3],[0n,4n,0n,0n]))
 ok(eq(hist(4,[1,3])[3],[1n,2n,1n,0n]))
 for(let B=9;B<=24;B+=3)for(let R=3;R<=B;R+=2){
   for(let d=0;d<=Math.min((B-R+1)/2,R-1);d++){
     let y=series(B,R,d);ok(eq(arr(d+1,y),direct(B,R,d)));fast++
   }
 }
 for(let l=1;l<=20;l++){
   for(let r=1;r<=3;r++){
      let [k,b]=threshold(22+r,r,l,l+3),largest=l-1
      for(let d=l;d<=l+3;d++){
         const [_,a,b2]=mass(22+d,r,d,l)
         if(200n*a<=b2)largest=d
      }
      ok(largest===k&&Math.floor(22*b/(10000-b))<=k)
      ok((b+1)*(22+k+1)>=10000*(k+1));boundaries++
   }
 }
 ok(display([1,30n,6000n])[3]===hash('1/200\n'))
 ok(eq(display([1,3n,300n]).slice(0,3),[1,2,10000000000]))
 ok(eq(display([1,0n,19n]).slice(0,3),[1,-1,0]))
 return [layouts,checks,fast,inserts,boundaries]
}
return {input,toys,results}
})(hash)
const opt=process.argv.slice(2)
if(opt.length!==1||!['--full','--toys'].includes(opt[0]))throw Error('use --full or --toys')
const checked=calc.toys()
if(JSON.stringify(checked)!=='[665,26979,232,16316,60]')throw Error('toy replay')
console.log('small-layout checks',checked)
if(opt[0]==='--full'){
 const input=calc.input(readFileSync(join(__dirname,'..','c116-construction','expected.jsonl'),'utf8'))
 const data=readFileSync(join(__dirname,'expected.jsonl'),'utf8')
 if(hash(data)!=='20592d61ce30234bd66c911f77f824a6a29df43ecdfe0de701b2a60aec7c1ff4')throw Error('aggregate digest')
 const encode=t=>JSON.stringify(t)+'\n'
 if(!data.startsWith(encode(input)))throw Error('preparation')
 const results=input.map(calc.results)
 if(encode(input)+encode(results)!==data)throw Error('results')
 console.log('all rows and exact fraction hashes matched',hash(data))
}
