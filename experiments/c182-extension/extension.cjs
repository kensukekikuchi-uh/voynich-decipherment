'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const core=(hash=>{
 const check=v=>{if(!v)throw Error("C182")},row=a=>JSON.stringify(a)+'\n',eq=(a,b)=>row(a)===row(b)
 const sum=a=>a.reduce((u,v)=>u+v,0),seq=n=>Array.from({length:n},(_,j)=>j),width=[16,32,64]
 const total=(rows,k)=>seq(4).map(j=>sum(rows.map(r=>r[5][k][j])))
 function canonical(R){
  const expected=[]
  for(let v of ['ZL','IT','RF'])for(let k of [11,16])for(let c of ['M','A'])for(let o of ['+','-'])expected.push([v,k,c,o])
  check(eq(expected,R.map(t=>t.slice(0,4))))
  for(let [v,k,c,o,N,T] of R){
    let b=N
    check(T.length===3&&Number.isSafeInteger(N))
    for(let a of T){
      check(a.length===4&&a.every((n,i)=>Number.isSafeInteger(n)&&n>=0&&n<=(i?a[i-1]:b)))
      b=a[0]
    }
  }
  return [R,seq(3).map(i=>total(R,i))]
 }
 function pre(J,S){
   check(eq(J.h,width)&&eq(J.bounds,['min','max'])&&eq(J.gate_fields,['both_possible','one_correct_each','total_correct_ge6','errors_le2']))
   let R=J.rows.map(d=>[...d.slice(0,5),d[6].map(t=>t[0])])
   let out=canonical(R)
   check(eq(width.map(h=>S.all_cumulative_gates[h].min),out[1]))
   check(S.H_rows===sum(R.map(y=>y[4])))
   return out
 }
 function solve(u){
   check(eq(canonical(u[0]),u))
   let result=[]
   for(let k of [11,16])for(let v of ['ZL','IT','RF','*']){
     let y=u[0].filter(q=>q[1]===k&&(q[0]===v||v==='*'))
     let N=sum(y.map(q=>q[4]))
     let a=width.map((h,j)=>{
       let [b,e,c,p]=total(y,j)
       let cases=[N-b,b-e,e-c,c-p,p]
       check(sum(cases)===N&&cases.every(x=>x>=0))
       return [h,...cases,b-c+p]
     })
     let U=sum(y.map(q=>Math.min(...q[5].map(x=>x[3]))))
     check(a.every(g=>g[5]>=U))
     result.push([k,v,N,a,U])
   }
   return result
 }
 // Only for hand-made toy examples. Word IDs -1: unknown, 0: [0], 1: [1,2].
 function step(a,b,left){
   let m=new Map([[0,0]]),n=0,out=[]
   for(let j of a){
    let w=new Map()
    if(j!==-1)n++
    for(let [p,t]of m)for(let l of (j<0?[1,2]:[j+1])){
      if(p+l>b.length)continue
      const start=left?b.length-p-l:p
      let f=j<0||b[start]===j&&(j===0||b[start+1]===2)?0:1
      w.set(p+l,Math.min(w.get(p+l)??Infinity,t+f))
    }
    m=w;let f=Math.min(...m.values())
    out.push([f,n])
   }
   return out
 }
 function enumerate(a,b,left){
   let out=[]
   for(let size=1;size<=a.length;++size){
     let row=a.slice(0,size),best=Infinity,m=row.filter(j=>j<0).length
     for(let q of seq(1<<m)){
       let x=q,pattern=[]
       for(let j of row){
         if(j<0){pattern.push([null]);if(x&1)pattern.push([null]);x>>=1}
         else if(j===0)pattern.push([0])
         else pattern.push([1,2])
       }
       let length=sum(pattern.map(t=>t.length))
       if(length>b.length)continue
       if(left)pattern.reverse()
       let i=left?b.length-length:0,f=0
       for(let g of pattern){
         if(g[0]!==null&&!eq(b.slice(i,i+g.length),g))f++
         i+=g.length
       }
       best=Math.min(best,f)
     }
     out.push([best,size-m])
   }
   return out
 }
 function flags(L,R){
    let [a,p]=L,[b,q]=R
    if(!Number.isFinite(a+b))return 0
    if(p<=a||q<=b)return 1
    if(p+q-a-b<6)return 2
    return a+b>2?3:4
 }
 function toys(){
   let seed=8173,draw=p=>{seed=(16807*seed)%2147483647;return seed%p}
   let m=0,z=0
   for(let k of seq(320)){
     let q=[true,false].map(left=>{
       const a=seq(8).map(()=>draw(3)-1),b=seq(draw(16)).map(()=>draw(3))
       let x=step(a,b,left),y=enumerate(a,b,left)
       check(x.every(([e,c],i)=>e===y[i][0]&&c===y[i][1]))
       for(let j=1;j<x.length;j++)check(x[j][0]>=x[j-1][0])
       m+=x.length
       return x
     })
     for(let j of seq(8))for(let i of seq(8)){
       let d=q[0][i][0]+q[1][j][0]
       if(d<=2)continue
       for(let a=i;a<8;a++)for(let b=j;b<8;b++){check(q[0][a][0]+q[1][b][0]>2);z++}
     }
   }
   check(step([1],[1,2],true)[0][0]===0&&step([1],[2,1],true)[0][0]===1)
   const make=(a,b)=>[...seq(a).map(()=>0),...seq(b).map(()=>1),...seq(64-a-b).map(()=>-1),0]
   let checks=0
   for(let correct=0;correct<3;correct++)for(let bad of [0,3]){
     let P=step(make(correct,bad),seq(150).fill(0),true),Q=step(make(correct===1?4:5,0),seq(150).fill(0),false)
     for(let n of width)check(flags(P[n-1],Q[n-1])===(correct===0?1:correct===1?2:bad?3:4))
     check(flags(P[64],Q[64])===(bad?3:4));checks++
   }
   return [m,z,checks]
 }
 return {pre,canonical,solve,toys,ser:row}
})(hash)
function check(x){if(!x)throw Error('C182 source or result mismatch')}
function replay(){
 const prior=read(join(__dirname,'../c27h-both-flanks/expected.json'),'utf8')
 const record=read(join(__dirname,'expected.jsonl'),'utf8')
 check(hash(prior)==='b0f2a842e78b194ec141808251db342c1c70a70e88e1491f451c2da244cbdfca'&&hash(record)==='9209cd2912a4b23bd4ee51b8eb662e8c2d79a0eec453ad4afde8c0e6d1fe9cb8')
 const old=JSON.parse(prior), p=JSON.parse(record.split('\n')[0])
 const same=(x,y)=>core.ser(x)===core.ser(y)
 check(Object.keys(old.branches).length===24)
 for(let [v,k,c,o,n,t] of p[0]){
   const a=old.branches[[v,k,c,o].join('/')].counts
   check(same(t,[16,32,64].map(i=>a[i].min)))
 }
 check(same(p[1],[16,32,64].map(i=>old.total[i].min)))
 check(p[0].reduce((x,y)=>x+y[4],0)===301041)
 check(same(core.canonical(p[0]),p))
 const r=core.solve(p)
 check(record===core.ser(p)+core.ser(r))
 return r
}
module.exports={core,replay}
if(require.main===module){
 const x=process.argv[2]
 check(['--toys','--full'].includes(x))
 const t=core.toys()
 check(core.ser(t)==='[5120,303496,6]\n')
 console.log('PASS: toys', ...t)
 if(x==='--full'){
  const output=replay()
  console.log('PASS: totals, all branch gates, derived bounds and record')
  console.log(core.ser(output).trim())
 }
}
