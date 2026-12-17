'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const core=(hash=>{
'use strict'
const ok=x=>{if(!x)throw Error('C220 test failed')}
const seq=n=>Array.from({length:n},(_,i)=>i)
const ser=x=>JSON.stringify(x)+'\n', same=(a,b)=>ser(a)===ser(b)
const sum=v=>v.reduce((x,y)=>x+y,0)
const order=(a,b)=>{for(let i=0;i<a.length;i++)if(a[i]!==b[i])return a[i]-b[i];return 0}
const laws=['F','S','R','D'],modes=['U','X'],family=['A','B','C']
function parts(n){
 let a=[],p=[],v=[1,...Array(n).fill(0)]
 function visit(left,lo){
  if(!left){a.push(p.slice());return}
  for(let d=lo;d<=left;d++){p.push(d);visit(left-d,d);p.pop()}
 }
 visit(n,1)
 for(let j=1;j<=n;j++)for(let t=j;t<=n;t++)v[t]+=v[t-j]
 ok(a.length===v[n])
 return a
}
// A layer array at j-1 counts whole spellings of multiplicity at least j.
// For actual trial targets all multiplicities are <=5; keep deeper
// predicted layers for the unconstrained deletion check as well.
function layers(p){
 let v=Array(Math.max(5,...p)).fill(0)
 for(let d of p)for(let t=0;t<d;t++)v[t]++
 return v
}
function profile(p){
 let v=Array(5).fill(0)
 for(let d of p){ok(d>=1&&d<=5);v[d-1]++}
 return v
}
const unfold=f=>f.flatMap((c,i)=>Array(c).fill(i+1))
const box=L=>seq(4).map(()=>seq(L+1).map(()=>new Map()))
// A repeated occurrence is one whose type occurs at least twice.
// Removing a token can reduce that count by at most two, adding one
// never reduces it. Thus all configurations relevant to v<=L have
// full-grid singleton count >= (n*m-1)-postRepeat+1-2L.
function catalogue(n,m,L,postRepeat){
 let led=box(L),full=new Map(),seen=0
 let cols=parts(m)
 for(let a of parts(n))for(let b of cols){
  let single=a.filter(z=>z===1).length
  if(n*m-single*b.filter(z=>z===1).length>postRepeat+2*L)continue
  let alpha=a.slice(single),bc=b.flatMap((k,i)=>Array(k).fill(i))
  let types=a.flatMap(y=>b.map(z=>y*z)),u=layers(types)
  full.set(String(u),u);seen++
  let repeated=alpha.flatMap((t,i)=>Array(t).fill(i))
  let splits=alpha.map(r=>b.map(s=>r*s)),used=Array(m).fill(0)
  function emit(law,hist,count){
   let z=hist.slice(0,5)
   if(count===0||count>L||hist.slice(5).some(y=>y))return
   ok(sum(z)===n*m-count&&z.every((k,i)=>k>=0&&(!i||k<=z[i-1])))
   led[law][count].set(String(z),z)
  }
  for(let law=1;law<=3;law++){
   function dfs(row,total,chosen){
    if(total>L)return
    if(row<repeated.length){
     dfs(row+1,total,chosen)
     let r=repeated[row]
     for(let c=0;c<m;c++){
      if(law===2&&chosen>=0&&chosen!==c||law===3&&used[c])continue
      let j=bc[c],h=--splits[r][j];ok(h>=0)
      u[h]--;used[c]++
      dfs(row+1,total+1,c)
      used[c]--;u[h]++;splits[r][j]++
     }
     return
    }
    // At most one deletion from each singleton row. The deleted
    // column contributes exactly one loss at layer b[column class].
    let bins=new Map()
    for(let c=0;c<m;c++){
     if(law===3&&used[c]||law===2&&chosen>=0&&chosen!==c)continue
     let k=b[bc[c]]
     bins.set(k,(bins.get(k)||0)+1)
    }
    let keys=Array.from(bins)
    if(law===2){
     emit(law,u,total)
     for(let [d] of keys)for(let h=1;h<=Math.min(single,L-total);h++){
      u[d-1]-=h;emit(law,u,total+h);u[d-1]+=h
     }
    }else{
     function walk(j,left,t){
      if(j===keys.length){emit(law,u,t);return}
      let [d,avail]=keys[j],end=Math.min(left,L-t,law===3?avail:single)
      for(let h=0;h<=end;h++){
       u[d-1]-=h;walk(j+1,left-h,t+h);u[d-1]+=h
      }
     }
     walk(0,single,total)
    }
   }
   dfs(0,0,-1)
   ok(same(u,layers(types)))
  }
 }
 return {full:Array.from(full.values()),led:led.map(l=>l.map(x=>Array.from(x.values()))),L,seen}
}
function fit({led,full,L},target){
 let T=layers(unfold(target)),s=target[0],flags=Array(8).fill(0)
 for(let v=1;v<=L;v++){
  let bit=1<<(v-1)
  for(let p of full){
   let surplus=0,fitX=s>=v-1
   for(let j=0;j<p.length;j++){
    let a=T[j]||0
    surplus+=Math.max(0,p[j]-a)
    if(p[j]<a-(j===0?v-1:0))fitX=false
   }
   if(surplus<=v)flags[0]|=bit
   if(fitX)flags[1]|=bit
  }
  for(let law=1;law<4;law++){
   if(!(flags[0]&bit))continue
   for(let p of led[law][v]){
    if(p.some((x,i)=>x>T[i]))continue
    flags[2*law]|=bit
    if(s>=v-1&&p[0]===T[0]-(v-1)){
     flags[2*law+1]|=bit;break
    }
   }
  }
 }
 for(let j of seq(8)){
  if(j%2)ok(!(flags[j]&~flags[j-1]))
  if(j>=2)ok(!(flags[j]&~flags[j<4?j-2:2+j%2]))
  ok((flags[j]&1)===(flags[0]&1))
 }
 return flags
}
function brute(n,m,L){
 let f=seq(4).map(()=>seq(L+1).map(()=>new Set())),ops=0
 for(let p of parts(n))for(let q of parts(m)){
  let A=p.flatMap((k,i)=>Array(k).fill(i)),B=q.flatMap((k,i)=>Array(k).fill(i))
  for(let mask=1;mask<2**(n*m);mask++){
   let v=0,rows=new Set(),cols=new Set(),P=new Map()
   for(let t=0;t<n*m;t++){
    let i=Math.floor(t/m),j=t%m,k=A[i]*m+B[j]
    if(mask>>t&1){v++;rows.add(i);cols.add(j)}
    else P.set(k,(P.get(k)||0)+1)
   }
   if(v>L)continue
   ops++
   let list=ser(Array.from(P.values()).sort((a,b)=>b-a))
   for(let [i,b] of [true,rows.size===v,rows.size===v&&cols.size===1,rows.size===v&&cols.size===v].entries())
    if(b)f[i][v].add(list)
  }
 }
 return [f.map(a=>a.map(r=>Array.from(r).map(JSON.parse))),ops]
}
function tests(){
 let shapes=0,ops=0,pairs=0,checks=0,filtered=0
 for(let n=1;n<=4;n++)for(let m=1;m<=5&&n*m<=10;m++){
  shapes++
  let L=n,[objects,ct]=brute(n,m,L),full=catalogue(n,m,L,n*m);ops+=ct
  for(let p of parts(n*m-1)){
   if(p.some(d=>d>5))continue
   let f=profile(p),a=p.slice().reverse(),flags=Array(8).fill(0)
   for(let i=0;i<4;i++)for(let v=1;v<=L;v++){
    let bit=1<<(v-1),bag=objects[i][v]
    if(bag.some(y=>y.every((t,j)=>t<=a[j])))flags[i*2]|=bit
    if(bag.some(y=>same(y.concat(Array(v-1).fill(1)),a)))flags[i*2+1]|=bit
   }
   let x=fit(full,f),small=catalogue(n,m,L,n*m-1-f[0])
   ok(same(x,flags)&&same(fit(small,f),flags));pairs++;checks+=8*L
   if(small.seen<full.seen)filtered++
  }
 }
 ok(filtered>0)
 return [shapes,ops,pairs,checks,filtered]
}
function prep(first,second,third){
 ok(hash(first)==='6f410c5fc6c73388c76efa6bd6779bdd4a43e99e609c5bd06529e7c3fd9ef9ba')
 ok(hash(second)==='a48e94184d3f2920af2635baa91bc88348c228160503ffcaac0b738631c6c5b5')
 ok(hash(third)==='b6d207967ab8b5a835298df1f3cdd29a4abe9a29a6198cc6f8df25fae3b255e5')
 let v=first.trim().split('\n').map(JSON.parse),[B,,,C]=JSON.parse(second),P=JSON.parse(third)[0]
 ok(same(v[1],['f70v2',4,null,30,29,1]))
 let A=[]
 for(let d=1;d*5<=61;d++)for(let c=0;c*4<=61-5*d;c++)for(let b=0;b*3<=61-5*d-4*c;b++){
  let a=(61-5*d-4*c-3*b)/2
  if(Number.isInteger(a))A.push([238,a,b,c,d])
 }
 let fam=[A,B,C.map(z=>z[0])].map(x=>x.sort(order))
 ok(same(fam.map(x=>x.length),[348,52,2]))
 ok(same(P.slice(0,5),[10,30,'free',235368,1]))
 for(let j=1;j<=2;j++){let seen=new Set(fam[j-1].map(ser));ok(fam[j].every(x=>seen.delete(ser(x))))}
 return [P[5],fam]
}
function run([old,fams]){
 // Include v=11 only to replay the old C219 control with max cost 10.
 let W=catalogue(10,30,11,61),results=new Map(),out=[]
 for(let target of fams[0]){
  let f=fit(W,target)
  ok(f[0]&&!(f[0]&1))
  results.set(ser(target),f)
 }
 for(let [j,rows] of fams.entries()){
  let rec=rows.map(v=>{
   let bits=results.get(ser(v))[0],u=seq(11).find(j=>bits>>j&1)
   ok(bits===(2048-(1<<u)))
   return [...v,u]
  })
  ok(hash(ser(rec))===old[j][3])
 }
 for(let i=0;i<8;i++)for(let [j,rows] of fams.entries()){
  let rec=rows.map(v=>[...v,results.get(ser(v))[i]&1023])
  let c=seq(10).map(k=>sum(rec.map(a=>a[5]>>k&1)))
  ok(c[0]===0)
  out.push([laws[i>>1],modes[i%2],family[j],rows.length,c,rec.filter(a=>a[5]).length,hash(ser(rec))])
 }
 return ser(out)
}
return {prep,tests,run}
})(hash)
const check=x=>{if(!x)throw Error('C220 mismatch')}
const mode=process.argv[2]
check(['--toys','--full'].includes(mode))
check(JSON.stringify(core.tests())==='[15,4494,102,2008,17]')
if(mode==='--full'){
 const first=raw(['..','c210-hands','expected.jsonl'])
 const second=raw(['..','c212-ranks','expected.jsonl'])
 const third=raw(['..','c219-coordinates','expected.jsonl'])
 const input=core.prep(first,second,third)
 check(hash(JSON.stringify(input)+'\n')==='0ceaefb1c5d0b8447c626a182ef884a8f6a07678a048577ac8b595ba0f0d3925')
 const out=core.run(input)
 check(hash(out)==='2972061ea54dbe3787808b871b60ff80b9eecf8641056e3e200cc8ab61f33394'&&raw(['expected.jsonl'])===out)
}
console.log('C220: checks passed',mode)
