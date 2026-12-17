'use strict'
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto')
const hash=x=>crypto.createHash('sha256').update(x).digest('hex'),read=(...p)=>fs.readFileSync(path.join(__dirname,...p),'utf8')
const engine=(hash=>{
'use strict'
const check=x=>{if(!x)throw Error('C204 invariant failed')},sum=a=>a.reduce((x,y)=>x+y,0),json=o=>JSON.stringify(o)+'\n'
function validate(input){
 check(hash(input)==='1a19ade936a9714cae28ca1d2b202dfe769cbb5b39efbc960ba45ec4f82033cd')
 let a=input.trimEnd().split('\n').map(JSON.parse),[pre,main,second,diag]=a, keys=['W1ITU18','W1ITV18','W1RFU18','W1RFV18','W1ZLU18','W1ZLV18']
 check(a.length===4&&json(pre[1])==='[283,283,276]\n')
 for(let [i,r] of a.slice(1).entries()){
  check(json(Object.keys(r))===json(keys))
  for(let k of keys){
   let f=pre[2][k.slice(2,4)];check(json(f.slice(0,4))==='[283,283,276,23]\n')
   let x=r[k],[H,M,D,L,P,t,Z,B,U,S,lo,hi,exact,strict,...dig]=x
   check(x.length===18&&x.slice(0,12).every(Number.isSafeInteger))
   check(H===(k==='W1ITV18'?329:330)&&M===276&&D>0&&L>=0&&P>=0&&P<=359*L)
   check(B===P+330*t+Z-H*L&&U===Math.min(M,Math.floor(B/D)))
   check(U>=0&&S>=-1&&S<=U&&lo===M-U&&hi===(S===-1?-1:M-S)&&exact===(S===U)&&strict===(U<M))
   check((dig[3]===null)===(S===-1)&&dig.every(d=>d===null||/^[a-f0-9]{64}$/.test(d)))
   check(i===2?U>=main[k][8]:exact&&U===main[k][8])
   if(i<2)check(L>0&&t+L>=0&&[L,P,t,Z,B].every(w=>w%D===0))
  }
 }
 return keys.map(k=>[k,[main[k],second[k]]])
}
function bounds(ledgers,n,f,c,k,b){
 let bb=ledgers.map(([,,D,L,P,t,Z])=>{
  const m=P+n*t+Z+(k+b)*(L+t)-D*f
  check([m,m-D*c,m-L*n].every(Number.isSafeInteger)&&D>0&&L>0&&L+t>=0)
  return [D,L,m]
 })
 const top=(x,rev=false)=>Math.max(-1,Math.min(rev?c:n,...bb.map(([D,L,m])=>rev?Math.floor((m-L*x)/D):Math.floor((m-D*x)/L))))
 return [top(c),h=>top(h,true)]
}
function run(input){
 let rows={}
 for(let [name,ledgers]of validate(input)){
  let [H,,,,,,,,J]=ledgers[0],grid=[]
  for(let [k,b] of [[0,0],[22,0],[0,7],[22,7]]){
   let [h,q]=bounds(ledgers,330,23,253,k,b)
   if(!k&&!b)check(q(H)===J-23)
   grid.push([k,b,h,330-h,[330,329,301,297,H].map(v=>[v,q(v)])])
  }
  rows[name]=[H,J,grid]
 }
 return json(rows)
}
// Generate arbitrary eligibility relation on each face. First rows always marked.
// Crossings and long original segments may match ANY unused index. On the small
// arrays enumerate all face orders, all partitions, all partial injections.
function tests(){
 let seed=6201109,roll=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return (seed>>>5)%n}
 let counts=Array(10).fill(0)
 for(let v=0;v<30;++v){
  let lengths=[[3,2,2],[2,1,3],[3,3],[1,4,2],[1,1,3]][v%5]
  let f=lengths.length,m=2+(v%2),slots=2+(v%2),all=(1<<slots)-1
  let data=lengths.map((n,i)=>Array.from({length:n},(_,j)=>({i,j,mark:!j||roll(2),mask:Array.from({length:m},()=>roll(all+1))})))
  let c=sum(data.flat().map(e=>+e.mark))-f
  let duals=Array.from({length:2},(_,a)=>{
   let D=roll(7)+1,L=roll(8)+1,t=roll(L+8)-L
   let prices=Array.from({length:slots},()=>roll(L+1))
   let Z=sum(data.map(face=>{
    let path=[0]
    for(let end=1;end<=face.length;end++){
     let best=-Infinity
     for(let start=Math.max(0,end-m);start<end;start++){
      let e=face[start],mask=e.mask[end-start-1],credit=Math.max(0,...prices.map((p,j)=>mask>>j&1?L-p:0))
      best=Math.max(best,path[start]+D*(+e.mark)+credit-t)
     }
     path.push(best)
    }
    return path.at(-1)
   }))
   return [null,null,D,L,sum(prices),t,Z]
  })
  const visit=(parts,rem)=>{
   if(rem.length){for(let id of rem)visit([...parts,data[id]],rem.filter(j=>id!==j));return}
   let rows=parts.flat()
   for(let mask=1;mask<1<<rows.length;mask+=2){
    let s=rows.map((e,j)=>mask>>j&1?j:-1).filter(j=>j>=0),n=s.length
    let q=sum(s.map(j=>+(rows[j].mark&&!!rows[j].j))),j0=sum(s.map(j=>+rows[j].mark))
    let k=0,b=0,j1=0,np=0,valid=[]
    let segments=s.map((lo,i)=>{
     let end=s[i+1]??rows.length,l=0,nfrag=0
     for(let j=lo;j<end;j++){
      if(j>lo&&!rows[j].j){l=0;k++}
      if(l===m){b++;l=0}
      if(!l){j1+=+rows[j].mark;np++;nfrag++}
      l++
     }
     valid.push(nfrag===1)
     return nfrag===1?rows[lo].mask[end-lo-1]:all
    })
    check(np===n+k+b&&j0===q+f-k&&j1>=j0+k)
    const [upper,at]=bounds(duals,n,f,c,k,b)
    counts[0]++;if(k)counts[1]++;if(b)counts[2]++;if(j1>f+q)counts[3]++
    function assign(i,used,h,h1){
     if(i<n){
      assign(i+1,used,h,h1)
      for(let o=segments[i]&~used;o;o&=o-1)assign(i+1,used|(o&-o),h+1,h1+(+valid[i]))
      return
     }
     counts[4]++;if(k&&b)counts[5]++
     check(h1>=h-k-b&&h<=n&&q<=at(h)&&(q!==c||h<=upper))
     for(let [,,D,L,P,t,Z]of duals){
      check(D*j1+L*h1<=P+np*t+Z)
      if(t<0)counts[6]++
      if(L+t===0)counts[7]++
     }
    }
    assign(0,0,0,0)
   }
  }
  visit([],lengths.map((_,i)=>i))
 }
 for(let i=0;i<500;i++){
  let n=roll(15)+1,f=roll(10)+1,c=roll(19),k=roll(f),b=roll(10)
  let ext=Array.from({length:2},()=>{let L=1+roll(13);return [null,null,roll(5)+1,L,roll(20),roll(6+L)-L,roll(95)]})
  let [hmax,at]=bounds(ext,n,f,c,k,b),h0=-1
  for(let h=0;h<=n;h++){
   let best=-1
   for(let q=0;q<=c;q++){
    let ok=ext.every(([,,D,L,P,t,Z])=>D*(f+q)+L*(h-k-b)<=P+(n+k+b)*t+Z)
    if(ok)best=q
    counts[8]++
   }
   if(best===c)h0=h
   check(best===at(h))
  }
  check(hmax===h0)
  counts[9]++
 }
 check(counts.every(x=>x>0))
 return counts
}
return {run,validate,tests}
})(hash)
const mode=process.argv[2]
if(!['--toys','--full'].includes(mode))throw Error('use --toys or --full')
const a=engine.tests()
if(JSON.stringify(a)!=='[6720,4944,1164,744,116167,6949,95376,40280,45608,500]')throw Error('toy mismatch')
if(mode==='--toys')console.log('C204 synthetic checks OK')
else {
 const s=engine.run(read('..','c115-editorial','expected.jsonl'))
 if(hash(s)!=='35d1c464f8bd2569feb5694a6c7ea689d9027a0dc42b794e235dcf072c2ad842'||read('expected.jsonl')!==s)throw Error('C204 mismatch')
 console.log('C204 aggregate replay OK')
}
