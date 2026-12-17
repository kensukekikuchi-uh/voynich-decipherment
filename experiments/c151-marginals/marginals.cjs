'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path'); const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex');const core=(hash=>{
 const assert=(x,tag='invalid')=>{if(!x)throw Error(tag)}
 const hs='232abae355785b2af5f722c48160ab1db0f21da637061f5fb6ccf825baf3c290',es='5806279960c90fd28cda076f4989deef32a967cff0fa40c036eac4a360bf2b68'
 const ser=o=>JSON.stringify(o).replace(/[\u0080-\uffff]/g,c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0'))+'\n'
 const Hs='184790d2bd967be375c125c3044616343857b3acba4a2d486fe3398d8bc447bd',Es='99d0d1ea1656571bbba25c31f21015330d9cb3a65d1779866f45879859a4b1aa'
 const ms='5264a9487af6c36e297e6c17de41519ff19512d614d1fe668b27e8dd8db68c86',idsSHA='4db2e59bf30bb56dcef372c539796852e799ea149c2b14dc66bef7c7d7ac7324'
 const fp=x=>hash(ser(x)), equal=(x,y)=>ser(x)===ser(y),sum=v=>v.reduce((a,b)=>a+b,0n),prod=v=>v.reduce((a,b)=>a*b,1n)
 const widths=[[1,12],[1,8],[1,361],[2,12],[2,8],[2,361]],sizes=v=>v.map(a=>a.length)
 function parse(b,c){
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
  const bee=c.split(/\r?\n/).map(l=>l.replace(/^L\d+:\s*/,'').trim()).filter(Boolean)
  let H='',E=''
  const han=x=>(x.match(/\p{Script=Han}/gu)||[]).join('')
  const checkH=z=>{for(let k=0;k+44<=z.length;k++)if(hash(z.slice(k,k+44))===Hs) H=z.slice(k,k+44)}
  const t=bee.join('\n')
  for(const m of t.matchAll(/\(A\)([\s\S]{0,5000}?)\(C32\)([^\n]*)/g)){
    let a=m[1].split(/\(A1\)[\s\S]*?(?=\([ABC]\d*\))/).join('')+'\n'+m[2]
    checkH(han(a))
    let row=a.split(/\([ABC]\d*\)/)
    for(const f of [x=>han(x.split('\n')[0]),x=>(x.trim().match(/^[^\p{Script=Han}]*([\p{Script=Han}]+)/u)||[])[1]||'',x=>(x.match(/\p{Script=Han}+/gu)||[])[0]||''])checkH(row.map(f).join(''))
  }
  if(!H){
    let lines=bee.filter(x=>/\([ABC]\d*\)/.test(x)&&!/\(A1\)/.test(x))
    for(let a of [lines,lines.map(x=>x.replace(/\([^)]*\)/g,''))])for(let f of [x=>han(x),x=>(x.match(/\p{Script=Han}+/gu)||[])[0]||'',x=>han(x.split(/[："“|=]/)[0])])checkH(a.map(f).join(''))
  }
  for(let i=0;i<bee.length;i++)if(bee[i].includes('0.355')&&bee[i].includes('236')){
    let strip=bee.slice(i+1,i+15).map(l=>(l.match(/([a-z]+)\s*$/)||[])[1]).filter(Boolean)
    for(let k=0;k+4<=strip.length;k++){
      let a=strip.slice(k,k+4).join('daiin')
      if(a.length===236&&hash(a)===Es)E=a
    }
  }
  assert(H,'1033 Han');assert(E,'1033 EVA')
  return {h,e,H,E,marks}
 }
 function setup({h,e,H,E,marks}){
   const sources=[h,e,H,E].map(s=>hash(s))
   assert(equal(sources,[hs,es,Hs,Es]),'pinned source')
   let mark=marks.map(([i,j,w])=>[i,j,+(w==='daiin')])
   assert(fp(mark)===ms,'mark spans')
   let A=h.split('主'), B=H.split(/[主令气]/)
   const ca=[3,21,3,3,7,4,8,5,10]
   assert(equal(sizes(A),ca)&&equal(sizes(B),[2,12,12,8,3,2])&&H.match(/[主令气]/g).join('')==='主令主气主','counts')
   let best=Infinity,n=0,ties=0,C
   function choose(k,g,a){
     if(a.length===8){
       ++n
       let v=a.concat(e.slice(g)),s=v.reduce((m,w,i)=>m+(w.length-5*ca[i])**2,0)
       if(s<best){best=s;C=v;ties=1}
       else if(s===best)++ties
       return
     }
     for(let j=k;j<=marks.length-8+a.length;j++)choose(j+1,marks[j][1],a.concat(e.slice(g,marks[j][0])))
   }
   choose(0,0,[])
   assert(n===6435&&best===106&&ties===1,'assignment')
   let D=[],i=0
   for(let [j,width]of [13,64,63,40,17,15].entries()){
     D.push(E.slice(i,i+width));i+=width
     let w=['daiin','chdy','daiin','chedy','daiin',''][j]
     assert(E.slice(i,i+w.length)===w)
     i+=w.length
   }
   assert(i===E.length)
   let shared=[...h].filter(c=>!'主令气'.includes(c)&&h.split(c).length===2&&H.split(c).length===2)
   assert(shared.length===8)
   let assigned=new Map(),I=A.concat(B).map(x=>[...x].map(c=>{
     let r=shared.includes(c)?c:assigned.size
     if(!assigned.has(r))assigned.set(r,assigned.size)
     return assigned.get(r)
   })),v=C.concat(D)
   assert(fp(I)===idsSHA&&assigned.size===95,'ids')
   let slots=shared.map(c=>assigned.get(c))
   return {I,v,slots,na:9,pre:[sources,ms,fp(I),fp(v),[n,best,ties]]}
 }
 function assignments(mat){
   let n=mat.length,o=[],mask=(1<<n)-1
   function go(i,left,s){
     if(!left){o.push(s);return}
     for(let a=left;a;a&=a-1){
       let bit=a&-a
       go(i+1,left^bit,s+mat[i][31-Math.clz32(bit)])
     }
   }
   go(0,mask,0n)
   return o
 }
 function measure({I,v,slots,na},d,W){
   const cache=[]
   function ways(n,len){
     if(len<d*n||len>W*n)return 0n
     if(n<=1)return 1n
     let row=cache[n]??(cache[n]=[])
     if(row[len]!==undefined)return row[len]
     let z=0n
     for(let j=Math.max(d,len-(n-1)*W);j<=Math.min(W,len-(n-1)*d);j++)z+=ways(n-1,len-j)
     return row[len]=z
   }
   const g=I.map((u,k)=>ways(u.length,v[k].length)),l=prod(g.slice(0,na)),r=prod(g.slice(na)),total=l*r
   if(!total)return {total,mats:[]}
   const maps=[[],[]]
   I.forEach((u,k)=>{
     let side=+(k>=na),n=u.length,x=v[k],mult=(side?r:l)/g[k],other=side?l:r
     for(let [i,id] of u.entries()){
       let rank=slots.indexOf(id)
       if(rank<0)continue
       let q=new Map()
       for(let j=d*i;j<=Math.min(W*i,x.length-d*(n-i));j++){
         let f=mult*ways(i,j)
         if(!f)continue
         let m=n-i-1
         for(let b=Math.max(j+d,x.length-W*m);b<=Math.min(j+W,x.length-d*m);b++){
           let a=f*ways(m,x.length-b)
           if(!a)continue
           let text=x.slice(j,b)
           q.set(text,a+(q.get(text)||0n))
         }
       }
       assert(!maps[side][rank]&&sum([...q.values()])*other===total,'slot mass')
       maps[side][rank]=q
     }
   })
   for(let k of [0,1])assert(slots.every((z,i)=>maps[k][i]),'slot cover')
   let dots=maps[0].map(a=>maps[1].map(b=>{
     let z=[0n,0n,0n]
     for(let [word,f] of a){
       if(!b.has(word))continue
       let weight=f*b.get(word)
       for(let i=0;i<3&&i<word.length;i++)z[i]+=weight
     }
     return z
   }))
   return {total,mats:[0,1,2].map(t=>dots.map(row=>row.map(a=>a[t])))}
 }
 function summary(z,t){
   let ss=assignments(z)
   let x=ss[0],a=x,b=x,gt=0,eq=0,lt=0
   for(let y of ss){
     if(y>x)gt++;else if(y<x)lt++;else eq++
     if(y<a)a=y
     if(y>b)b=y
   }
   assert(ss.length===40320&&sum(ss)===5040n*sum(z.flat())&&eq>0,'permutations')
   return [t,String(x),String(sum(ss)),String(a),String(b),gt,eq,lt,fp(z.map(row=>row.map(String))),fp(ss.map(String)),+(gt+eq<=2016&&x>0n)]
 }
 function score(u){
   return widths.map(([d,w])=>{
     let {total,mats}=measure(u,d,w)
     if(total){
       assert(mats[0].flat().every(a=>a<=total&&a>=0n),'matrix')
       for(let t=1;t<3;t++)assert(mats[t].flat().every((a,i)=>a<=mats[t-1].flat()[i]&&a>=0n),'nested')
     }
     return [d,w,String(total),mats.map((m,i)=>summary(m,i+1))]
   })
 }
 function toys(){
   let n=0,total=0
   function check(I,v,slots,na,d,W){
     let real=measure({I,v,slots,na},d,W), exact=0n
     let M=Array.from({length:3},()=>slots.map(()=>slots.map(()=>0n))),m=[[],[]]
     function brute(k,i,b){
       if(k===I.length){
         ++exact
         for(let a=0;a<slots.length;a++)for(let j=0;j<slots.length;j++){
           let word=m[0][a]
           if(word===m[1][j])for(let t=0;t<3&&t<word.length;t++)M[t][a][j]++
         }
         return
       }
       if(i===I[k].length){if(b===v[k].length)brute(k+1,0,0);return}
       for(let len=d;len<=W&&b+len<=v[k].length;len++){
         let a=slots.indexOf(I[k][i])
         if(a>=0)m[+(k>=na)][a]=v[k].slice(b,b+len)
         brute(k,i+1,b+len)
       }
     }
     brute(0,0,0)
     assert(real.total===exact&&(!exact||equal(real.mats.map(x=>x.flat().map(String)),M.map(x=>x.flat().map(String)))),'exhaustive')
     total+=Number(exact);++n
   }
   for(let a of ['a','aa','ab','aaa','abc','accc','abcaba'])for(let b of ['ab','aaa','bbb','aaaa','abab','bcabba'])for(let [d,W] of [[1,1],[1,2],[1,6],[2,3]]){
     check([[0,1],[1,0]],[a,b],[0,1],1,d,W)
     check([[2,0,1],[3,4],[1,5],[0,6]],[a,'abc',b,'abcba'],[0,1],2,d,W)
   }
   let z=Array.from({length:8},(_,i)=>Array.from({length:8},(_,j)=>BigInt(+(i===j))))
   let a=summary(z,1),b=summary(z.map(u=>u.map(()=>2n)),2)
   assert(a[1]==='8'&&a[3]==='0'&&a[5]===0&&a[6]===1&&a[10]===1)
   assert(b[1]==='16'&&b[6]===40320&&b[10]===0)
   assert(equal(assignments([[1n,2n,3n],[4n,8n,5n],[10n,2n,7n]]).map(Number),[16,8,13,17,9,21]))
   return [n,total,a.slice(5,8),b.slice(5,8)]
 }
 return {parse,setup,score,toys,ser,fp,equal,assert,widths}
})(hash);

function audit(z){
 const {assert:a,equal:q,widths}=core
 a(z.length===6)
 for(let [j,[d,W,N,r]] of z.entries()){
   let n=BigInt(N)
   a(q(widths[j],[d,W])&&n>=0n&&r.length===(n?3:0))
   for(let [u,[t,c,s,mx,mz,x,b,y,h,g,test]] of r.entries()){
     let v=BigInt(c),tot=BigInt(s),L=BigInt(mx),U=BigInt(mz)
     a(u+1===t&&0n<=L&&L<=v&&v<=U&&U<=8n*n)
     a(x>=0&&b>0&&y>=0&&x+b+y===40320)
     a((x===0)===(v===U)&&(y===0)===(v===L))
     a(40320n*L<=tot&&tot<=40320n*U&&tot%5040n===0n)
     a(BigInt(x)*(v+1n)+BigInt(b)*v+BigInt(y)*L<=tot)
     a(BigInt(y)*(v-1n)+BigInt(b)*v+BigInt(x)*U>=tot)
     a([h,g].every(s=>/^[0-9a-f]{64}$/.test(s)))
     a(test===+(v>0n&&x+b<=2016))
     if(u)for(let k=1;k<5;k++)a(BigInt(r[u][k])<=BigInt(r[u-1][k]))
     if(t<=d)a(q(r[u].slice(1),r[0].slice(1)))
   }
 }
 for(let [d,w,n,r] of z)for(let [p,q,e,s] of z)if(d>=p&&w<=q){
   a(BigInt(n)<=BigInt(e))
   for(let i=0;i<r.length;i++)for(let j=1;j<5;j++)a(BigInt(r[i][j])<=BigInt(s[i][j]))
 }
}
function pinned(){
 const s=read(join(__dirname,'expected.jsonl'),'utf8')
 core.assert(hash(s)==='7c183230b4e8b8fd6414954779f18452a1bc7a91563c9e0fc9f96c7023ec0fb7')
 const [p,z]=s.trimEnd().split('\n').map(s=>JSON.parse(s))
 core.assert(s===core.ser(p)+core.ser(z)&&core.equal(p[4],[6435,106,1]))
 audit(z)
 return [p,z]
}
module.exports={core,pinned}
if(require.main===module){
 const [x,y]=process.argv.slice(2)
 if(x==='--toys'){console.log('Passed:',core.toys())}
 else {
   const [p,z]=pinned()
   if(x!=='--aggregates'){
     core.assert(x&&y,'provide two authorized local search/plain-text displays')
     const a=read(x,'utf8'),b=read(y,'utf8')
     const data=core.setup(core.parse(a,b))
     core.assert(core.equal(p,data.pre)&&core.equal(data,core.setup(core.parse(a,b))))
     core.assert(core.equal(core.score(data),z))
   }
   console.log('Verified. Top-5% gates (in registered order):',z.map(r=>r[3].map(v=>v[10])))
 }
}
