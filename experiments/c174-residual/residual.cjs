'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const core=(hash=>{
 const ok=(q,t='check')=>{if(!q)throw Error(t)}
 const ser=x=>JSON.stringify(x)+'\n', same=(x,y)=>ser(x)===ser(y),fp=x=>hash(ser(x))
 const r=n=>Array.from({length:n},(_,i)=>i)
 const sum=A=>A.reduce((u,v)=>u+v,0n),map2=(A,f)=>A.map((row,i)=>row.map((z,j)=>f(z,i,j)))
 const margin=A=>[A.map(sum),A[0].map((_,j)=>sum(A.map(row=>row[j])))]
 const inverse=(F,H)=>map2(F,(a,i,j)=>2n*H[i][j]-a)
 const norm=A=>sum(A.flat())
 const one=10000000000000000n
 function div(n,m){ok(n%m===0n,'fractional count');return n/m}
 function parts(w,b,d){let t=div(w*b,d);return [t,w-t]}
 function cells(params,kind,shuffle){
  const [P,R,W,F,U,V,L,M]=params.map(BigInt),B=1000000n
  const p=div(one*P,B),f=shuffle?div(p*p,one):div(one*F,B),b=shuffle?V:U,l=shuffle?M:L
  let A=r(5).map(()=>r(5).map(()=>0n)),e=p-f,z=one-2n*p+f
  let gap=[...parts(div(z,4n),W,B),div(3n*z,4n)]
  const t=[2,3,4],v=[0,1,4]
  function other(w){return [...parts(div(w,4n),W,B),div(3n*w,4n)]}
  // Rows and columns within each of the four coarse cells are split
  // in different orders. Integer division must be exact throughout.
  for(let i of r(3))for(let [j,x] of other(gap[i]).entries())A[t[i]][v[j]]=x
  let o=other(e),x0=div(p*R,B)-div(e*(kind===0?b:R),B),x1=f-x0
  for(let i of r(3)){
    let a=parts(o[i],R,B),c=parts(o[i],kind===0?b:R,B)
    for(let j of r(2)){A[t[i]][j+2]=a[j];A[j][v[i]]=c[j]}
  }
  for(let [i,x] of [x0,x1].entries()){
    let d=kind===1?div(x*l,B):0n
    for(let [j,y] of parts(x-d,R,B).entries())A[i][2+j]=y+(i===j?d:0n)
  }
  ok(norm(A)===one)
  return A
 }
 function fold(A,ii,jj){
  let U=r(1+Math.max(...ii)).map(()=>r(1+Math.max(...jj)).map(()=>0n))
  map2(A,(x,i,j)=>U[ii[i]][jj[j]]+=x)
  return U
 }
 function entropy(arr){
   let total=Number(sum(arr)),h=0
   for(let z of arr)if(z){let p=Number(z)/total;h-=p*Math.log2(p)}
   return h
 }
 function mi(A){let [u,v]=margin(A);return entropy(u)+entropy(v)-entropy(A.flat())}
 const logRatio=(a,b)=>a===0n?0:Math.log2(Number(a)/Number(b))
 function decompose(A,ix,iy){
   ok(A.flat().every(z=>z>0n),'support')
   let n=norm(A),[p,q]=margin(A),X=r(p.length),Y=r(q.length)
   let C=fold(A,ix,iy),[a,b]=margin(C),L=fold(A,X,iy),R=fold(A,ix,Y)
   let g=mi(A),c=mi(C),d=mi(L)-c,e=mi(R)-c,h=g-c-d-e
   let z=[true,true,true],free=[0,0,0,0,0]
   function add(t,x,u,v){
    if(t>1&&u!==v)z[t-2]=false
    free[t]+=Number(x)/Number(n)*logRatio(u,v)
   }
   map2(A,(m,i,j)=>{
    let u=ix[i],v=iy[j]
    add(0,m,n*m,p[i]*q[j])
    add(1,m,n*C[u][v],a[u]*b[v])
    add(2,m,L[i][v]*a[u],p[i]*C[u][v])
    add(3,m,R[u][j]*b[v],C[u][v]*q[j])
    add(4,m,m*C[u][v],L[i][v]*R[u][j])
   })
   ok(free.every((v,i)=>Math.abs(v-[g,c,d,e,h][i])<1e-9),'chain')
   // Recompute each within-classes term as a conditional block average.
   let B=0
   for(let i in a)for(let j in b){
    let D=X.filter(x=>ix[x]===+i).map(x=>Y.filter(y=>iy[y]===+j).map(y=>A[x][y]))
    B+=mi(D)*Number(norm(D))/Number(n)
   }
   ok(Math.abs(B-h)<1e-9,'within block')
   return {v:[g,c,g-c,d,e,h],z,C}
 }
 function pre(){return [[3,30,2,68,28],[892000,120000,5000,806000,860300,425400,763100,344200],[70,33,28,786,806,230,7,223,30,49,0,49]]}
 const round=(x,n=8)=>Math.round(x*10**n)

 function expand(A,units){
   const K=7140n
   let idx=units.flatMap((n,i)=>r(n).map(()=>i))
   return idx.map(i=>idx.map(j=>A[i][j]*div(K,BigInt(units[i]))*div(K,BigInt(units[j]))))
 }
 function roles(A){
   let [p,q]=margin(A),E=[0,0,0,0,0],I=[]
   for(let i=0;i<p.length;i++){
    if(q[i]>2n*p[i]){E[0]++;I.push(1)}
    else if(p[i]>2n*q[i]){E[1]++;I.push(0)}
    else {E[2]++;I.push(2)}
    ok(q[i]!==2n*p[i]&&p[i]!==2n*q[i])
    E[3]+=+(q[i]>100n*p[i]);E[4]+=+(p[i]>100n*q[i])
   }
   return [I,E]
 }
 function dec(A){return map2(A,x=>String(x))}
 function analyse(P,units){
   let I=[0,0,1,1,2]
   let [K]=roles(P);ok(same(K,I))
   let T=decompose(P,I,I)
   let B=expand(P,units),[J,E]=roles(B)
   ok(same(J,units.flatMap((n,i)=>Array(n).fill(I[i]))))
   let U=decompose(B,J,J)
   let ints=T.v.map(x=>round(x))
   ok(same(ints,U.v.map(x=>round(x)))&&same(U.z,T.z))
   return {info:T.v,coarse:T.C,zero:T.z,rec:[fp(dec(P)),E,ints]}
 }
 function solve(arg){
   let [units,params,want]=arg,M=null
   return [0,1].map(kind=>{
    let F=cells(params,kind,false),H=cells(params,kind,true),Z=inverse(F,H)
    let D=[F,H,Z].map(m=>{
      ok(norm(m)===one&&m.flat().every(x=>x>0n))
      let s=fp(dec(margin(m)))
      if(M===null)M=s
      ok(s===M,'all margins')
      return analyse(m,units)
    })
    let [i,j]=D,[u,v,w]=i.info,[a,b,c]=j.info
    let [st,en,ne,se,ee]=i.rec[1]
    let got=[st,en,ne,round((st+en)/(st+en+ne),3),round(Number(i.coarse[0][1])/Number(one),3),
     round(u,3),round(v,3),round(w,3),round(100*v/u,1),round(a,3),round(b,3),round(c,3)]
    let zer=D.every(d=>d.zero[1]&&d.zero[kind===0?2:0])
    return [+(same(want,got)&&se+ee>=5&&se*ee>0),+zer,M,D.map(d=>d.rec)]
   })
 }
 function toys(){
   let I=[0,0,1,1],build=f=>r(4).map(i=>r(4).map(j=>BigInt(f(i,j))))
   let solo=build((i,j)=>(1+i)*(1+j)),inside=build((i,j)=>i%2===j%2?7:1)
   let left=build((i,j)=>(i%2)===(j>>1)?9:1),right=build((i,j)=>(j%2)===(i>>1)?9:1)
   let tests=[solo,left,right,inside]
   tests.forEach((A,k)=>{
    let {v,z}=decompose(A,I,I)
    ok(Math.abs(v[1])<1e-11)
    ok(z.every((x,j)=>x===(k!==j+1)))
    if(k)ok(v[k+2]>.3&&Math.abs(v[k+2]-v[0])<1e-11)
   })
   let F=build((i,j)=>1+(i+j)%3),R=build((i,j)=>1+(i+j+1)%3)
   let D=map2(F,(x,i,j)=>x+R[i][j])
   ok(same(dec(inverse(map2(F,x=>2n*x),D)),dec(map2(R,x=>2n*x))))
   let B=map2(F,x=>0n)
   map2(F,(x,i,j)=>map2(R,(y,k,l)=>{B[i][j]+=x*y;B[k][l]+=x*y}))
   ok(same(dec(B),dec(map2(F,(x,i,j)=>x*norm(R)+R[i][j]*norm(F)))))
   return [tests.length,F.length**4]
 }
 return {pre,solve,toys,ser,same,fp}
})(hash)
function check(q){if(!q)throw Error('mismatch')}
function replay(){
 const record=read(join(__dirname,'expected.jsonl'),'utf8')
 check(hash(record)==='aef2b2d3431d6de593cccb1594e01159f24b476248b3f2cb2e1e7a3258cda006')
 const p=core.pre()
 check(record.slice(0,record.indexOf('\n')+1)===core.ser(p))
 const output=core.solve(p)
 check(record===core.ser(p)+core.ser(output))
 return output
}
module.exports={core,replay}
if(require.main===module){
 const x=process.argv[2]
 check(['--toys','--full'].includes(x))
 const t=core.toys()
 check(core.ser(t)==="[4,256]\n")
 console.log('PASS: toys', ...t)
 if(x==='--full'){
  const output=replay()
  console.log('PASS: exact record match')
  console.log(core.ser(output).trim())
 }
}
