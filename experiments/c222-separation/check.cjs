'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const core=(hash=>{
'use strict'
const assert=x=>{if(!x)throw Error('C222 check')}
const ser=a=>JSON.stringify(a)+'\n',same=(a,b)=>ser(a)===ser(b)
const sum=a=>a.reduce((a,b)=>a+b,0),range=n=>Array.from({length:n},(_,i)=>i)
function cmp(a,b){for(let i=0;i<a.length;i++)if(a[i]!==b[i])return a[i]-b[i];return 0}
const asc=(x,y)=>x-y
const parts=n=>{
 const out=[],p=[]
 function rec(r,low){
  if(!r){out.push(p.slice());return}
  for(let i=low;i<=r;i++){p.push(i);rec(r-i,i);p.pop()}
 }
 rec(n,1);return out
}
const counts=f=>f.map((_,j)=>sum(f.slice(j)))
const profile=p=>range(5).map(t=>p.filter(k=>k===t+1).length)
const display=a=>a.flatMap((k,i)=>Array(k).fill(i))
// Enumerate all physical column support sizes, exploiting symmetries
// on rows using unique codes, not on repeated row codes.
function inventory(n,m,repeatedBudget){
 const out=range(n+1).map(()=>new Map()),cols=parts(m)
 for(let a of parts(n))for(let b of cols){
  let R=a.filter(k=>k===1).length
  if(n*m-R*b.filter(k=>k===1).length>repeatedBudget+2*n)continue
  let A=a.slice(R),chain=display(A),codes=display(b)
  let mult=a.flatMap(x=>b.map(y=>x*y)),width=mult.reduce((u,v)=>Math.max(u,v),5)
  let slots=A.map(r=>b.map(s=>r*s)),hits=Array(m).fill(0)
  let L=range(width).map(j=>mult.filter(k=>k>j).length)
  function emit(v,lo,hi){
   if(v===0||L.slice(5).some(k=>k))return
   let z=L.slice(0,5)
   assert(sum(z)===n*m-v&&1<=lo&&lo<=hi&&hi<=Math.min(v,m))
   let key=String([a.length,b.length,...z]),rec=out[v].get(key)
   if(!rec){rec=[a.length,b.length,z,new Set()];out[v].set(key,rec)}
   for(let d=lo;d<=hi;d++)rec[3].add(d)
  }
  function dfs(i,v){
   if(i<chain.length){
    dfs(i+1,v)
    let r=chain[i]
    for(let c=0;c<m;c++){
     let j=codes[c],l=--slots[r][j]
     assert(l>=0)
     L[l]--;hits[c]++
     dfs(i+1,v+1)
     L[l]++;hits[c]--;slots[r][j]++
    }
    return
   }
   let groups=Array.from(new Set(b),k=>{
    let all=0,used=0
    for(let j=0;j<m;j++)if(b[codes[j]]===k){all++;if(hits[j])used++}
    return [k,all,used]
   })
   function alloc(g,free,lo,hi){
    if(g===groups.length){emit(v+R-free,lo,hi);return}
    let [k,all,used]=groups[g]
    for(let j=0;j<=free;j++){
     L[k-1]-=j
     alloc(g+1,free-j,lo+Math.max(used,+(j>0)),hi+Math.min(all,used+j))
     L[k-1]+=j
    }
   }
   alloc(0,R,0,0)
  }
  dfs(0,0)
  assert(sum(L)===n*m)
 }
 return out.map(x=>Array.from(x.values()))
}
// Let g_j be the number of final types of size >= j not assigned to grid
// types. The remaining targets must accommodate grid types injectively.
function additions(P,T,f,e){
 let gap=T.map((t,i)=>t-P[i]),h=new Set()
 if(gap.some(k=>k<0))return [h,false]
 assert(sum(gap)===e)
 function visit(i,g,left){
  if(left<g||g>gap[i])return
  left-=g
  if(i===4){if(g<=f[i])h.add(left);return}
  for(let j=Math.max(0,g-f[i]);j<=Math.min(g,gap[i+1]);j++)visit(i+1,j,left)
 }
 visit(0,gap[0],e)
 assert(h.size)
 let X=gap[0]===e&&e<=f[0]
 if(X)assert(h.has(0))
 return [h,X]
}
function fits(inventory,f){
 let T=counts(f)
 return inventory.map((objs,v)=>{
  let rec=new Set(),X=false
  for(let [r,c,P,D] of objs){
   let [H,x]=additions(P,T,f,v-1);X||=x
   for(let d of D)for(let h of H)rec.add(ser([r,c,d,h]))
  }
  return [Array.from(rec,JSON.parse).sort(cmp),X]
 })
}
// Tiny direct checker: every row gets an optional deletion choice;
// every surviving spelling is named by a different observed type.
function direct(n,m,F,counter){
 let out=range(n+1).map(()=>[new Set(),false]),q=F.flatMap((k,i)=>Array(k).fill(i+1))
 for(let a of parts(n))for(let b of parts(m)){
  let A=display(a),B=display(b),col=Array(n).fill(-1)
  function walk(i){
   if(i<n){
    for(let c=-1;c<m;c++){col[i]=c;walk(i+1)}
    return
   }
   let C=col.filter(x=>x>=0),v=C.length,d=new Set(C).size
   if(!v)return
   counter[0]++
   let p=new Map()
   for(let j=0;j<n;j++)for(let k=0;k<m;k++)if(col[j]!==k){
    let t=A[j]*m+B[k];p.set(t,(p.get(t)||0)+1)
   }
   let s=Array.from(p.values()),avail=Array(q.length).fill(true)
   function assign(u,h){
    if(u===s.length){
     counter[1]++
     out[v][0].add(ser([a.length,b.length,d,h]))
     out[v][1]||=h===0&&q.every((x,j)=>!avail[j]||x===1)
     return
    }
    for(let j=0;j<q.length;j++)if(avail[j]&&s[u]<=q[j]){
     avail[j]=false;assign(u+1,h+q[j]-s[u]);avail[j]=true
    }
   }
   assign(0,0)
  }
  walk(0)
 }
 return out.map(([o,b])=>[Array.from(o,JSON.parse).sort(cmp),b])
}
function tests(){
 let tally=[0,0],shapes=0,checks=0,records=0,touch=0
 for(let n=1;n<=4;n++)for(let m=1;m<=5&&n*m<=8;m++){
  shapes++
  for(let p of parts(n*m-1))if(!p.some(x=>x>5)){
   let f=profile(p),u=inventory(n,m,n*m-1-f[0])
   let T=fits(u,f),b=direct(n,m,f,tally);checks++
   assert(same(T,b));records+=sum(T.map(y=>y[0].length))
   touch+=T.filter(([t,x])=>!x&&t.some(v=>!v[3])).length
  }
 }
 assert(touch>0)
 return [shapes,checks,records,touch,...tally]
}
function prep(a,b){
 assert(hash(a)==='a48e94184d3f2920af2635baa91bc88348c228160503ffcaac0b738631c6c5b5')
 assert(hash(b)==='2972061ea54dbe3787808b871b60ff80b9eecf8641056e3e200cc8ab61f33394')
 let [B,,,C]=JSON.parse(a),A=[]
 for(let n5=1;n5*5<=61;n5++)for(let n4=0;n4*4<=61-n5*5;n4++)for(let n3=0;n3*3<=61-n5*5-n4*4;n3++){
  let n2=(61-5*n5-4*n4-3*n3)/2
  if(Number.isInteger(n2))A.push([238,n2,n3,n4,n5])
 }
 let families=[A,B,C.map(z=>z[0])].map(x=>x.sort(cmp))
 assert(same(families.map(z=>z.length),[348,52,2]))
 for(let i=1;i<=2;i++){let w=new Set(families[i-1].map(ser));assert(families[i].every(f=>w.delete(ser(f))))}
 let old=JSON.parse(b).filter(([r,k])=>r==='S'||r!=='F'&&k==='U')
 assert(old.length===12)
 return [families,old]
}
function run([fams,old]){
 let obs=inventory(10,30,61)
 let index=new Map(fams[0].map(p=>[ser(p),fits(obs,p)]))
 for(let [r,k,f,n,tot,count,digest] of old){
  let targets=fams[['A','B','C'].indexOf(f)]
  let vals=targets.map(p=>{
   let mask=0,fit=index.get(ser(p))
   for(let v=1;v<=10;v++){
    let [t,X]=fit[v]
    if(k==='X'?X:t.some(x=>r==='S'||x[2]===(r==='R'?1:v)))mask|=1<<(v-1)
   }
   return [...p,mask]
  })
  assert(vals.length===n&&hash(ser(vals))===digest&&vals.filter(z=>z[5]).length===count)
  assert(same(tot,range(10).map(i=>sum(vals.map(q=>q[5]>>i&1)))))
 }
 let out=[],detail=[]
 for(let [j,fam] of fams.entries())for(let v=1;v<=10;v++){
  let rows=fam.map(f=>[...f,index.get(ser(f))[v][0]])
  let pool=rows.flatMap(q=>q[5])
  let non=rows.filter(z=>z[5].length),Y=non.filter(z=>z[5].some(t=>!t[3]))
  let axes=range(4).map(i=>Array.from(new Set(pool.map(t=>t[i]))).sort(asc))
  let DH=Array.from(new Set(pool.map(t=>ser(t.slice(2)))),JSON.parse).sort(cmp)
  out.push(['ABC'[j],v,non.length,Y.length,...axes,DH,hash(ser(rows))])
  if(j===2)for(let row of non)detail.push([v,...row])
 }
 return ser([out,detail])
}
return {tests,prep,run}
})(hash)
const check=x=>{if(!x)throw Error('C222 mismatch')}
const mode=process.argv[2]
check(['--toys','--full'].includes(mode))
check(JSON.stringify(core.tests())==='[13,61,750,16,15869,593120]')
if(mode==='--full'){
 const catalog=raw(['scope.json'])
 check(hash(catalog)==='72587c2e4488654e5d3dbf9c340f8febe9951eff76deaac4081b3f3e1c4d08df')
 const [pisces,aries]=JSON.parse(catalog)
 check(pisces[2]+pisces[3]===31&&pisces[4]+pisces[5]===pisces[6]&&pisces[6]===30&&aries[4]===aries[6])
 const first=raw(['..','c212-ranks','expected.jsonl'])
 const second=raw(['..','c220-vacancies','expected.jsonl'])
 const input=core.prep(first,second)
 check(hash(JSON.stringify(input)+'\n')==='e1c26f314f24c617b2fd1d5b77d02e1c4c250daa528ea96e423498c114c3e857')
 const out=core.run(input)
 check(hash(out)==='b146afc134f8b2e67069feb2276edb7f29e7d4cc89b96bd6465a55fb0375254a'&&raw(['expected.jsonl'])===out)
}
console.log('C222: checks passed',mode)
