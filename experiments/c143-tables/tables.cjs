// C143-R. Offline only. Reads two user-supplied public table extracts, never prints text.
'use strict'
const {readFileSync: read}=require('node:fs'), {join}=require('node:path'), {createHash}=require('node:crypto')
const hash=s=>createHash('sha256').update(s,'utf8').digest('hex')
const core=(hash=>{
 const assert=(x,tag='invalid')=>{if(!x)throw Error(tag)}
 const hs='232abae355785b2af5f722c48160ab1db0f21da637061f5fb6ccf825baf3c290',es='5806279960c90fd28cda076f4989deef32a967cff0fa40c036eac4a360bf2b68'
 const ser=o=>JSON.stringify(o).replace(/[\u0080-\uffff]/g,c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0'))+'\n'
 const sum=a=>a.reduce((x,y)=>x+y,0),join=a=>a.map(r=>r[2]+r[3]).join('')
 function lev(s,t){let p=Array.from({length:t.length+1},(_,k)=>k)
  for(let i=0;i<s.length;i++){let q=[i+1];for(let j=0;j<t.length;j++)q.push(Math.min(q[j]+1,p[j+1]+1,p[j]+ +(s[i]!==t[j])));p=q}
  return p[t.length]}
 function row801(l,lang,num) {
  let rgb=l.trim().replace(/[\s\u3000]+/gu,' '),m
  if(lang==='h'){
   m=num===0?rgb.match(/^(\d+) ([\p{Script=Han} ]+)$/u):rgb.match(/^(\d+) (\d+) ([\p{Script=Han}]+) ([\p{Script=Han} ]+)$/u)
   assert(m,'H parse '+num)
   return num===0 ? [0,+m[1],'',m[2].replaceAll(' ','')]:[+m[1],+m[2],m[3],m[4].replaceAll(' ','')]
  }
  m=rgb.match(/^(?:([a-z]+) )?(\d+) *\( *([+-]?\d+) *\) +([a-z ]+)$/)
  assert(m&&!!m[1]===!!num,'E parse '+num)
  return [m[1]||'',+m[2],+m[3],m[4].replaceAll(' ','')]
 }
 function parse(a,b) {
  let indexed=new Map();for(let l of a.split('\n')){
    let m=l.match(/^L(\d+):\s*(.+)$/);if(m&&+m[1]>=40&&+m[1]<=65&&!indexed.has(+m[1]))indexed.set(+m[1],m[2])
  }
  let get=k=>indexed.get(k)||''
  assert(get(40).includes('72')&&get(54).includes('371'),'801 header')
  let H=Array.from({length:11},(_,n)=>row801(get(41+n),'h',n)),E=Array.from({length:11},(_,n)=>row801(get(55+n),'e',n))
  let h='',e='',raw=''
  for(let l of b.split('\n')){
    let c=(l.match(/\p{Script=Han}/gu)||[]).join('')
    if(c.length===72&&hash(c)===hs)h=c
    let lower=l.replace(/^L\d+:\s*/,'').replace(/<f105v\.32>/g,'').replace(/\s+/g,'')
    for(let m of lower.match(/[a-z\[\]]{391,}/g)||[]){
      let n=m.replace(/[\[\]]/g,'')
      if(n.length===361&&hash(n)===es){e=n;raw=m}
    }
  }
  assert(h,'834 Han');assert(raw,'834 EVA')
  let marks=Array.from(raw.matchAll(/\[([a-z]+)\]/g),(m,k)=>[m.index-k*2,m.index-k*2+m[1].length,m[1]])
  assert(raw.length===391&&marks.length===15,'brackets')
  return {H,E,h,e,marks}
 }
 function pre({H,E,h,e}){return [hash(ser(H)),hash(ser(E)),hash(join(H)),hash(E.map(r=>r[0]+r[3]).join('')),hash(h),hash(e)]}
 function costs(ds){const a=ds.map(Math.abs);return [sum(a.map(v=>v*v)),sum(a),Math.max(...a)]}
 function rank(marks,idx,n,gaps){
  function measure(p){let last=0,count=0,ds=[];for(let k of p){let [a,b,t]=marks[k];assert(a>=last);ds.push(a-last-5*gaps[ds.length]);last=b;count+= +(t==='daiin')}
   ds.push(n-last-5*gaps[ds.length]);return [count,ds,costs(ds)]}
  let [c,d,s]=measure(idx),acc=[[],[]].map(()=>s.map(()=>[0,0])),totals=[0,0]
  function rec(p,start){if(p.length<idx.length){for(let k=start;k<=marks.length-(idx.length-p.length);k++)rec([...p,k],k+1);return}
   let [cc,dd,cost]=measure(p)
   for(let r of cc===4?[0,1]:[0]){
    totals[r]++;for(let j=0;j<3;j++){if(cost[j]<=s[j])acc[r][j][+(cost[j]===s[j])]++}
   }
  }
  rec([],0);return [[1,1,c,+(d[0]===-7),d.filter(x=>Math.abs(x)>=5).length,...s,...acc],totals]
 }
 function score({H,E,h,e,marks}){
  let han=join(H),eng=E.map(x=>x[0]+x[3]).join(''),target=H.map(r=>r[2]+r[3].slice(0,r[1])).join(''),extra=H.filter(x=>x[3].length>x[1])
  const A=[72,sum(H.map(r=>r[0]+r[1])),han.length,H.filter(r=>r[0]!==r[2].length).length,H.filter(r=>r[1]!==r[3].length).length,+extra.every(x=>x[3].slice(x[1])===H[0][3]),lev(han,h),+(target===h)]
  let a=sum(E.map(x=>x[0].length)),b=sum(E.map(x=>x[1]))
  const B=[371,a,b,a+b,eng.length,E.filter(r=>r[1]!==r[3].length).length,lev(eng,e),+(eng===e)]
  const T=[];for(let i=0;i<2;i++)for(let j=0;j<2;j++){
   const ds=H.map((r,k)=>Math.abs((j?E[k][3].length:E[k][1])-5*(i?r[3].length:r[1])-E[k][2]))
   T.push([ds.filter(x=>!x).length,sum(ds),Math.max(...ds)])}
  if(!A[7]||!B[7])return [A,B,T,[0]]
  let idx=[],offset=0
  for(let k=0;k<H.length;k++){let token=E[k][0]
   if(H[k][2]==='主')idx.push(marks.findIndex(([a,b,t])=>a===offset&&b===a+token.length&&t===token))
   offset+=token.length+E[k][3].length}
  assert(idx.length===8&&offset===e.length)
  if(idx.includes(-1))return [A,B,T,[1,0]]
  let [R,t]=rank(marks,idx,e.length,h.split('主').map(x=>x.length))
  assert(t[0]===6435&&t[1]>0);return [A,B,T,R]
 }
 function toys(){
  assert(ser('水')==='"\\u6c34"\n')
  assert(lev('abc','abd')===1&&lev('aa','a')===1&&lev('ba','abc')===2)
  assert(ser(row801('  3   水 火 水','h',0))===ser([0,3,'','水火水']))
  assert(ser(row801('2 4 水皮 火水水水 火','h',1))===ser([2,4,'水皮','火水水水火']))
  assert(ser(row801('3 (-3) abc','e',0))===ser(['',3,-3,'abc']))
  assert(ser(row801('xyz 22(+2) abc','e',1))===ser(['xyz',22,2,'abc']))
  let [out,n]=rank([[1,2,'x'],[5,6,'y'],[8,9,'z']],[0,1],12,[0,1,1])
  assert(n[0]===3&&n[1]===0&&ser(out.slice(5,8))===ser([6,4,2]))
  assert(ser(out[8])===ser([[0,2],[0,2],[0,2]]))
  return true
 }
 return {parse,pre,score,toys,ser}
})(hash)
function verify(v,msg='invalid'){if (!v) throw Error(msg)}
function pinned(){
 const text=read(join(__dirname,'expected.jsonl'),'utf8'),[a,b,c]=text.split('\n')
 verify(!c&&hash(a+'\n')==='2eae3a06789377d896394fdd82620120bd0ac983afb53be962e29b49e75c15f8'&&hash(b+'\n')==='73ab3148467666637d26c434667cfe2740ca38bbdef62305dcf274ad7f8ee08c')
 let [pre,score]=[a,b].map(JSON.parse)
 verify(pre.length===6&&pre[2]!==pre[4]&&pre[3]!==pre[5])
 let [A,B,T,R]=score
 verify(A[2]-A[1]===A[6]&&A[4]===A[5]&&A[5]===A[7])
 verify(B[1]+B[2]===B[3]&&B[3]===B[4]&&B[4]===B[0]&&B[6]>=Math.abs(B[4]-361))
 verify(B[7]===0&&R.length===1&&R[0]===0&&T.every(([n,d,m])=>11-n<=d&&d<=(11-n)*m))
 verify(text===core.ser(pre)+core.ser(score))
 return text
}
function replay(a,b) {
 const wanted=pinned(), u=core.parse(a,b), v=core.parse(a,b)
 verify(core.ser(core.pre(u))===core.ser(core.pre(v)))
 verify(core.ser(core.pre(v))+core.ser(core.score(v))===wanted)
 return v
}
module.exports={core,hash,verify,replay,pinned}
if(require.main===module){
 const args=process.argv.slice(2);verify(core.toys())
 if(args.length===1&&args[0]==='--toys')console.log('Synthetic checks passed.')
 else if(args.length===1&&args[0]==='--aggregates'){pinned();console.log('Both frozen commitments and arithmetic verified.')}
 else {verify(args.length===2,'supply table files in chronological order');replay(...args.map(n=>read(n,'utf8')));console.log('Both public inputs reproduced.')}
}
