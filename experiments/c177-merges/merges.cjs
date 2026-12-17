'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const core=(hash=>{
 const ser=x=>JSON.stringify(x)+'\n',eq=(a,b)=>ser(a)===ser(b),fp=x=>hash(ser(x))
 const check=x=>{if(!x)throw Error('check')}
 const r=n=>Array.from({length:n},(_,i)=>i)
 const byJSON=(a,b)=>JSON.stringify(a)<JSON.stringify(b)?-1:JSON.stringify(a)>JSON.stringify(b)?1:0
 function inputs(){
   let A=[[[0,1,2,1],[3,4,5,5,6]],[[0,1,0,1],[2,3,4,4,5]]]
   let same=[0,6,8],w=[5,10],B=[0,1,2,3,4,5,0,6,7,4,5]
   const G=f=>r(11).map(i=>r(11).map(j=>+!!f(i,j)))
   return [A,G((i,j)=>i===j||w.includes(i)||w.includes(j)||(same.includes(i)&&same.includes(j))),G((i,j)=>B[i]===B[j])]
 }
 function sub(seg,source){
   let names=source.map((x,i)=>{
     let d=0,out=seg[i].map(t=>{let q=x.slice(d,d+t);d+=t;return JSON.stringify(q)})
     check(d===x.length)
     return out
   })
   check(names[0].every(v=>!names[1].includes(v)))
   let all=names.flat()
   for(let v of all)check(all.filter(k=>k===v).length<=2)
   return names
 }
 function segments(A){
   // Generate partitions first. Forced and forbidden dictionary
   // entries must agree, including repeated/overlapping bigrams.
   const edge=(x,j)=>JSON.stringify(x.slice(j,j+2))
   const keys=new Set(A.flatMap(x=>x.slice(1).map((_,j)=>edge(x,j))))
   const sizes=new Map(),p=A.map(()=>[])
   let out=[],weight=0
   function iter(i,j){
    if(i===A.length){
     weight+=2**(keys.size-sizes.size)
     out.push(p.map(x=>x.slice()));return
    }
    const x=A[i]
    if(j===x.length)return iter(i+1,0)
    const a=p[i]
    if(j+1===x.length){
     a.push(1);iter(i+1,0);a.pop();return
    }
    const e=edge(x,j),old=sizes.get(e)
    for(let size of (old?[old]:[1,2])){
     sizes.set(e,size);a.push(size);iter(i,j+size);a.pop()
    }
    if(!old)sizes.delete(e)
   }
   iter(0,0)
   check(weight===2**keys.size)
   out.sort(byJSON)
   check(new Set(out.map(ser)).size===out.length)
   return {types:keys.size,weight,out}
 }
 function pre(){
   let [A,g,b]=inputs()
   return [fp(A),fp(g),fp(b),A.map(a=>{
    let {types,weight,out}=segments(a)
    return [types,weight,out.length,r(5).map(k=>out.filter(p=>9-p.flat().length===k).length),fp(out)]
   })]
 }
 function audit(names,G,indices,cut,W,wild){
   let [left,right]=names,n=indices.length
   let types=[...new Set(names.flat())]
   let word=names.flat().map(x=>types.indexOf(x))
   let mul=types.map(x=>names.flat().filter(t=>x===t).length)
   let m=types.length,widths=r(m),remaining=mul.map((_,k)=>mul.slice(k+1).reduce((x,y)=>x+y,0))
   let count=0,pass=0,rep=0,hard=0,max=null
   const trivial=types.length===word.length
   function accept(){
    let leftEdge=0,start=new Map(),ok=true,d=0,h=0
    for(let [j,x]of word.entries()){
      if(W&&j===left.length&&leftEdge!==cut)return
      if(start.has(x)){
       let former=start.get(x)
       for(let z=0;z<widths[x];z++){
        let i=indices[former+z],k=indices[leftEdge+z]
        d++;if(!wild.includes(i)&&!wild.includes(k))h++
        if(!G[i][k])ok=false
       }
      }else start.set(x,leftEdge)
      leftEdge+=widths[x]
    }
    check(leftEdge===n&&(trivial===(d===0)))
    count++
    if(ok){
     pass++;rep+=+(d>0);hard+=+(h>0)
     max=Math.max(max||0,d)
    }
   }
   function place(k,t){
     if(k===m){if(t===0)accept();return}
     for(let a=1;t-mul[k]*a>=remaining[k];a++){
       widths[k]=a;place(k+1,t-mul[k]*a)
     }
   }
   place(0,n)
   if(trivial)check(count===pass)
   return [count,pass,rep,hard,max]
 }
 function solve(p){
   check(eq(p,pre()))
   const [A,...graphs]=inputs(),seq=[r(6),r(5).map(i=>i+6)]
   const out=[]
   for(let [a,src]of A.entries()){
    let parts=segments(src).out
    for(let [g,G]of graphs.entries())for(let k=0;k<2;k++)for(let l=0;l<2;l++)for(let m=0;m<5;m++){
     let row=[a,g,k,l,m,0,0,0,0,0,0,0,0,0,null]
     for(let u of parts){
      if(9-u.flat().length!==m)continue
      let vals=audit(sub(u,src),G,[...seq[k],...seq[1-k]],seq[k].length,!l,g===0?[5,10]:[])
      row[5]++
      for(let i=0;i<4;i++){row[6+i]+=+(vals[i]>0);row[10+i]+=vals[i]}
      if(vals[4]!==null)row[14]=Math.max(row[14]||0,vals[4])
     }
     out.push(row)
    }
   }
   return out
 }
 function toys(){
   let q=0,path=0,run=0,hits=0,skips=0,repeat=0
   for(let src of [[[0,1,0,1],[2,3]],[[0,1,2],[4,5,5]],[[1,1],[2,2]],[[0,0,1,1],[2,2]],[[0,1,0],[3,4,3]],[[1,2,3],[4,5]]]){
    let z=segments(src),seen=new Map()
    let pairs=new Set()
    for(let x of src)for(let j=0;j+1<x.length;j++)pairs.add(x[j]*16+x[j+1])
    for(let mask=0;mask<2**pairs.size;mask++){
     q++
     let p=src.map(x=>{
      let w=[]
      for(let d=0;d<x.length;){
        let i=d+1===x.length?-1:[...pairs].indexOf(x[d]*16+x[d+1])
        let b=i===-1?1:1+((mask>>i)&1)
        w.push(b);d+=b
      }
      return w
     })
     let key=ser(p)
     if(seen.has(key))skips++
     seen.set(key,p)
    }
    check(eq(z.out,[...seen.values()].sort(byJSON)))
    path+=z.out.length
    for(let s of z.out){
     let names=sub(s,src),all=names.flat()
     if(new Set(all).size<all.length)repeat++
     for(let n of [6,7,8])for(let wild of [[],[1],[3,n-1]])for(let W of [true,false]){
      let G=r(n).map(i=>r(n).map(j=>+!!(i%3===j%3||wild.includes(i)||wild.includes(j))))
      let a=audit(names,G,r(n),4,W,wild),b=[0,0,0,0,null]
      for(let mask=0;mask<2**(n-1);mask++){
       let cut=[0,...r(n-1).filter(i=>(mask>>i)&1).map(i=>i+1),n]
       if(cut.length!==all.length+1||W&&cut[names[0].length]!==4)continue
       let pass=true,ok=true,d=0,f=0
       for(let [j,t]of all.entries()){
        let i=all.indexOf(t)
        if(i===j)continue
        if(cut[i+1]-cut[i]!==cut[j+1]-cut[j]){pass=false;break}
        for(let l=cut[i];l<cut[i+1];l++){
         let k=l+cut[j]-cut[i]
         if(!G[l][k])ok=false
         d++;f+=+(!wild.includes(l)&&!wild.includes(k))
        }
       }
       if(!pass)continue
       b[0]++
       if(ok){hits++;b[1]++;b[2]+=+(d>0);b[3]+=+(f>0);b[4]=Math.max(b[4]||0,d)}
      }
      check(eq(a,b));run++
     }
    }
   }
   check(skips&&repeat&&hits)
   return [q,path,skips,repeat,run,hits]
 }
 return {pre,solve,toys,ser}
})(hash)
function check(q){if(!q)throw Error('mismatch')}
function replay(){
 const record=read(join(__dirname,'expected.jsonl'),'utf8')
 check(hash(record)==='f0b552461ed0a04a5f43a94f78b2838b8d1f935112b3b77f28581c8215bb165d')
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
 check(core.ser(t)==="[68,44,24,23,792,5009]\n")
 console.log('PASS: toys', ...t)
 if(x==='--full'){
  const output=replay()
  console.log('PASS: exact record match')
  console.log(core.ser(output).trim())
 }
}
