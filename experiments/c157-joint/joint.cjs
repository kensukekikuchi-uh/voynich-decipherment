'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const dep=join(__dirname,'../c151-marginals/marginals.cjs')
if(hash(read(dep,'utf8'))!=='cff3f0ac974c695cdb9a9414de3fe3be6c440aba8add6e1cc54826d10bc2ee3c')throw Error('prior code digest')
const base=require(dep)
const joint=(hash=>{
const old=base.core
const {assert,equal,fp,ser}=old
const sum=v=>v.reduce((a,b)=>a+b,0n),prod=v=>v.reduce((a,b)=>a*b,1n)
const range=n=>Array.from({length:n},(_,i)=>i)
function table(u,W){
 const {I,v,slots,na}=u
 // Compute side-specific marginal counts and segments, but keep labels only by shared substring IDs.
 let n=Math.max(...I.map(r=>r.length)),m=Math.max(...v.map(s=>s.length))
 const ways=range(n+1).map(()=>Array(m+1).fill(0n))
 ways[0][0]=1n
 for(let r=1;r<=n;r++){
   let z=0n
   for(let k=1;k<=m;k++){
     z+=ways[r-1][k-1]
     if(k>W)z-=ways[r-1][k-W-1]
     ways[r][k]=z
   }
 }
 let g=I.map((z,i)=>ways[z.length][v[i].length]),total=prod(g)
 assert(total>0n)
 let names=new Map(),lens=[]
 const id=s=>{
   if(!names.has(s)){names.set(s,names.size);lens.push(s.length)}
   return names.get(s)
 }
 const sides=[[],[]],dictionaries=[new Set(),new Set()]
 for(let z=0;z<I.length;z++){
   let side=+(z>=na),text=v[z],w=I[z],len=text.length
   for(let i=0;i<w.length;i++){
     let rank=slots.indexOf(w[i]);if(rank<0)continue
     let arcs=[],cnt=new Map()
     for(let s=0;s<len;s++)if(ways[i][s])for(let t=s+1;t<=Math.min(s+W,len);t++){
       const pre=ways[i][s],aft=ways[w.length-i-1][len-t]
       if(!aft)continue
       let key=id(text.slice(s,t))
       cnt.set(key,(cnt.get(key)||0n)+pre*aft)
       arcs.push({s,t,key,pre,aft});dictionaries[side].add(key)
     }
     assert(sum([...cnt.values()])===g[z])
     assert(!sides[side][rank])
     sides[side][rank]={i,z,arcs,cnt}
   }
 }
 let scale=names.size+1
 assert(scale*scale<=Number.MAX_SAFE_INTEGER)
 for(let r of [0,1])for(let q of sides[r])q.arcs=q.arcs.filter(x=>dictionaries[1-r].has(x.key))
 const once=(a,b)=>{
   const q=total/(g[a.z]*g[b.z])
   let z=[0n,0n,0n]
   for(let [key,w] of a.cnt){
     let p=b.cnt.get(key)
     if(p)for(let i=0;i<Math.min(3,lens[key]);i++)z[i]+=w*p*q
   }
   return z
 }
 let marg=sides[0].map(a=>sides[1].map(b=>once(a,b)))
 let matrices=[0,1,2].map(t=>marg.map(r=>r.map(e=>e[t])))
 let memo=new Map()
 function pair(a,b){
   if(a.z!==b.z)return null
   let ck=[a.z,a.i,b.i].join('_')
   if(memo.has(ck))return memo.get(ck)
   let back=a.i>b.i,[l,r]=back?[b,a]:[a,b]
   let hm=new Map(),mid=ways[r.i-l.i-1]
   for(let q of l.arcs)for(let p of r.arcs){
     if(p.s<q.t||!mid[p.s-q.t])continue
     let key=back?p.key*scale+q.key:q.key*scale+p.key
     hm.set(key,(hm.get(key)||0n)+q.pre*mid[p.s-q.t]*p.aft)
   }
   memo.set(ck,hm);return hm
 }
 let dv=[[],[]],np=slots.length,base=range(np)
 let tuples=[]
 for(let i of base)for(let j of base)if(i<j)for(let k of base)for(let l of base)if(k!==l){
   tuples.push([i,j,k,l])
   let a=sides[0][i],b=sides[0][j],c=sides[1][k],d=sides[1][l]
   let x=pair(a,b),y=pair(c,d)
   let first=0n,long=0n
   if(!x&&!y){
     let e=marg[i][k],f=marg[j][l]
     assert((e[0]*f[0])%total===0n&&(e[2]*f[2])%total===0n)
     first=e[0]*f[0]/total;long=e[2]*f[2]/total
   }else{
     let swap=(!x||(y&&x.size>y.size))
     let [u,other,one,two]=swap?[y,x,a.cnt,b.cnt]:[x,y,c.cnt,d.cnt]
     for(let [key,p]of u){
       let I=Math.floor(key/scale),J=key%scale
       let q=other?other.get(key):(one.get(I)||0n)*(two.get(J)||0n)
       if(!q)continue
       first+=p*q
       if(lens[I]>=3&&lens[J]>=3)long+=p*q
     }
     let mul=prod(g.filter((_,i)=>![a.z,b.z,c.z,d.z].includes(i)))
     first*=mul;long*=mul
   }
   assert(long<=first)
   for(let [z,u]of [first,long].entries()){
     assert(u<=marg[i][k][2*z]&&u<=marg[j][l][2*z]);dv[z].push(u)
   }
 }
 return {total,dv,tuples,matrices,np}
}
function rank(pool,tuples,v){
 let a=pool.length,res=[],idx=[],m=new Map(),U=0n
 let ix=(i,j,k,l)=>((i*8+j)*8+k)*8+l
 for(let p=0;p<v.length;p++){
   let t=tuples[p]
   if(t.some(x=>!pool.includes(x)))continue
   m.set(ix(...t),v[p]);U+=v[p]
 }
 function rec(z,s,ok){
   if(z===a){res.push(s);idx.push(ok);return}
   for(let k of pool)if(!seq.includes(k)){
     let p=s
     for(let i=0;i<z;i++)p+=m.get(ix(pool[i],pool[z],seq[i],k))
     seq.push(k);rec(z+1,p,ok+ +(pool[z]===k));seq.pop()
   }
 }
 let seq=[];rec(0,0n,0)
 let R=res[0],min=R,max=R,up=0,tie=0,w=0,lo=a,hi=0
 for(let [i,x]of res.entries()){
   if(x>R)up++;if(x===R)tie++
   if(x<min)min=x
   if(x>max){max=x;w=0;lo=a;hi=0}
   if(x===max){w++;lo=Math.min(lo,idx[i]);hi=Math.max(hi,idx[i])}
 }
 const f=prod(range(a).map(i=>BigInt(i+1)))
 assert(f===BigInt(res.length)&&sum(res)*BigInt(a*(a-1))===U*f)
 assert(w>=1&&tie>=1)
 return [String(R),String(sum(res)),String(min),String(max),up,tie,res.length-up-tie,w,lo,hi,fp(res.map(String)),+(R>0n&&20*(up+tie)<=res.length)]
}
function run(u){
 const {total,dv,tuples,matrices,np}=table(u,12),oldrow=old.score(u)[0]
 assert(np===8&&tuples.length===1568&&String(total)===oldrow[2])
 for(let i=0;i<3;i++)assert(fp(matrices[i].map(r=>r.map(String)))===oldrow[3][i][8])
 let base=range(np)
 return dv.map((v,i)=>{
   let R=rank(base,tuples,v)
   let rs=base.map(z=>rank(base.filter(x=>x!==z),tuples,v)),tails=rs.map(q=>q[4]+q[5])
   return [i*2+1,String(total),fp(v.map(String)),v.filter(x=>x).length,
      v.filter((x,j)=>x&&tuples[j][0]===tuples[j][2]&&tuples[j][1]===tuples[j][3]).length,
      R,fp(rs),rs.filter(r=>r[11]).length,Math.min(...tails),Math.max(...tails)]
 })
}
function toys(){
 let tests=0,cuts=0,truth=0
 function check(I,v,na,W){
   let slots=range(3),u={I,v,slots,na},ans=table(u,W),chosen=[[],[]],count=0n
   let exact=ans.dv.map(x=>x.map(()=>0n))
   function walk(g,i,p){
     if(g===I.length){
       ++count
       for(let [z,[k,l,x,y]] of ans.tuples.entries()){
         let [a,b]=chosen
         if(a[k]===b[x]&&a[l]===b[y]){
           exact[0][z]++
           if(a[k].length>=3&&a[l].length>=3)exact[1][z]++
         }
       }
       return
     }
     if(i===I[g].length){if(p===v[g].length)walk(g+1,0,0);return}
     for(let q=p+1;q<=Math.min(v[g].length,p+W);q++){
       chosen[+(g>=na)][I[g][i]]=v[g].slice(p,q)
       walk(g,i+1,q)
     }
   }
   walk(0,0,0)
   assert(count===ans.total&&exact.every((p,z)=>p.every((x,i)=>x===ans.dv[z][i])))
   for(let v of exact)rank(slots,ans.tuples,v)
   tests++;cuts+=Number(count);truth+=exact[1].filter(x=>x>0n).length
 }
 for(let w of [3,4,5]){
   for(let l of ['abc','aaaa','aaaaab','abcabca','abcabcabc'])for(let r of ['aaa','aaba','abca','aaaaaaaaa','abcabcc']){
    check([[0,1,2],[2,0,1]],[l,r],1,w)
   }
   for(let x of ['ab','abc','aaaaaa','aabaab'])for(let y of ['aab','baac','abcabc']){
     check([[0,1],[2],[0],[1,2]],[x,'abc','abc',y],2,w)
     check([[0,3,2],[1],[1,2,0]],[x+'a','abc',y],2,w)
   }
 }
 let eq=rank([0,1,2],[[0,1,0,1],[0,1,0,2],[0,1,1,0],[0,1,1,2],[0,1,2,0],[0,1,2,1],
  [0,2,0,1],[0,2,0,2],[0,2,1,0],[0,2,1,2],[0,2,2,0],[0,2,2,1],
  [1,2,0,1],[1,2,0,2],[1,2,1,0],[1,2,1,2],[1,2,2,0],[1,2,2,1]],Array(18).fill(1n))
 assert(eq[5]===6&&eq[7]===6&&eq[8]===0&&eq[9]===3)
 assert(truth>0)
 return [tests,cuts,truth]
}
return {run,toys,old}
})(hash)
const {fp,assert,equal,ser}=base.core
function audit(z,prior){
 let [pre,S]=prior
 for(let [ix,[t,N,hd,nonzero,diagonal,R,hs,passes,lo,hi]] of z.entries()){
   assert(t===ix*2+1&&N===S[0][2]&&diagonal>=0&&diagonal<=Math.min(28,nonzero)&&nonzero<=1568)
   const [x,tot,m,w,gt,eq,lt,num,s,u,hashcol,gate]=R
   let a=BigInt(x),b=BigInt(tot),c=BigInt(m),d=BigInt(w)
   assert(0n<=c&&c<=a&&a<=d&&d<=28n*BigInt(N)&&40320n*c<=b&&b<=40320n*d)
   assert(b%720n===0n&&gt+eq+lt===40320&&eq>=1&&num>=1)
   assert((gt===0)===(d===a)&&(lt===0)===(c===a)&&0<=s&&s<=u&&u<=8)
   assert((u===8)===(a===d)&&gate===+(20*(gt+eq)<=40320&&a>0n))
   assert((a===0n)===(diagonal===0)&&2n*a<=7n*BigInt(S[0][3][t-1][1]))
   assert(0<=passes&&passes<=8&&1<=lo&&lo<=hi&&hi<=5040)
   assert([hd,hs,hashcol].every(x=>/^[0-9a-f]{64}$/.test(x)))
 }
 for(let i=0;i<4;i++)assert(BigInt(z[0][5][i])>=BigInt(z[1][5][i]))
}
function pinned(){
 let q=read(join(__dirname,'expected.jsonl'),'utf8')
 assert(hash(q)==='dd02b7b7932e83754e7c3bc66b7df5dfcad1f7e78454b303c0b9377df3d2bed2')
 const [p,z]=q.trimEnd().split('\n').map(s=>JSON.parse(s)),b=base.pinned()
 assert(q===ser(p)+ser(z)&&equal(p,[fp(b[0]),fp(b[1][0])]))
 audit(z,b);return [p,z]
}
module.exports={joint,pinned}
if(require.main===module){
 const [x,y]=process.argv.slice(2)
 if(x==='--toys'){assert(equal(joint.toys(),[147,4540,24]));console.log('Passed 147 small cases, 4540 full cuts.')}
 else{
   let [p,z]=pinned()
   if(x!=='--aggregates'){
    assert(x&&y,'provide two authorized local displays, 834 then 1033')
    let prepare=()=>base.core.setup(base.core.parse(read(x,'utf8'),read(y,'utf8')))
    let u=prepare()
    assert(equal([fp(u.pre),fp(base.core.score(u)[0])],p)&&equal(u,prepare()))
    assert(equal(z,joint.run(u)))
   }
   console.log('Tie-inclusive ranks out of 40320 and removal passes out of eight:',z.map(r=>[r[5][4]+r[5][5],r[7]]))
 }
}
