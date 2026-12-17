'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const hash=s=>require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')
const util=(hash=>{
 const assert=(x,tag='invalid')=>{if(!x)throw Error(tag)}
 const ser=o=>JSON.stringify(o).replace(/[\u0080-\uffff]/g,c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0'))+'\n'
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
return {ser,row801}})(hash)
const core=((h,{ser,row801})=>{
 const hash=x=>h(ser(x)),sum=v=>v.reduce((a,b)=>a+b,0),ok=(x,t)=>{if(!x)throw Error(t||'invalid')}
 function rows(lines){
  const table=[]
  for(let line of lines){
   const cells=Array.from(line.matchAll(/\bb\d+\.\d+\.\d+/g))
   for(let i=0;i<cells.length;i++){
    let raw=line.slice(cells[i].index,cells[i+1]?.index)
    let z=raw.split('|').map(s=>s.trim())
    ok(z.length===7,'columns')
    let [id,,flag,page,tab,zh,clip]=z
    let han=(zh.match(/\p{Script=Han}/gu)||[]).join('')
    let eva=clip.replace(/[^a-z?]/g,'')
    ok(/^[~+]$/.test(flag),'class');ok(/^f\d+[rv]\.\d+$/.test(page),'page');ok(/^[A-Z]+$/.test(tab),'tag')
    ok(han.includes('血')&&eva.length>0,'texts')
    table.push([id,flag,page,tab,han,eva])
   }
  }
  return table
 }
 function l(src,id){return src.split('\n').find(l=>l.startsWith('L'+id+':'))?.replace(/^L\d+:\s*/,'')||''}
 function collect(a,b,c){
   let table=[]
   for(let k=60;k<=62;k++){let x=rows([l(a,k)]);ok(x.length===5,'five');table.push(...x)}
   ok(l(b,48).includes('/aii?(in|r)q?o?[ktpf]/'),'expression')
   let H=[],E=[]
   for(let i=0;i<11;i++){H.push(row801(l(c,41+i),'h',i));E.push(row801(l(c,55+i),'e',i))}
   ok(hash(H)==='7f3e7d6144870117513f22373cd355c62f7e15954684d08d91c052adddb4697c'&&hash(E)==='d7ad5ca165923281d16414ab648fd02df0a643384a042b53b3d27900918a5c4c','old')
   return [table,H,E]
 }
 function pre([table,H,E]){return [hash(table),1,hash(H),hash(E)]}
 function det(noO){
   let result=[]
   for(let start of ['ai','aii'])for(let end of ['in','r'])for(let mid of noO?['','q','qo']:['','q','qo','o'])for(let last of 'ktpf')result.push(start+end+mid+last)
   return result
 }
 function scan(word,patterns,unknown){
  let out=[]
  for(let i=0;i<word.length;i++)
   for(let t of patterns){
    if(t.length+i>word.length)continue
    let match=true
    for(let j=0;j<t.length;j++)if(t[j]!==word[i+j]&&!(unknown&&word[i+j]==='?')){match=false;break}
    if(match)out.push([i,i+t.length])
   }
  // A single wildcard position may admit several literal fillings for the same physical span.
  return out
 }
 function relation(xs,[p,q]){
  return [xs.filter(([a,b])=>a===p&&b===q).length,xs.filter(([a,b])=>(a<=p&&b>=q)||(p<=a&&q>=b)).length,xs.filter(([a,b])=>a<q&&b>p).length]
 }
 function score([table,H,E]){
  let s='',uv=Array(2).fill(null)
  for(let i=0;i<H.length;i++){
   let token=H[i][2],t=E[i][0]
   if(i&&token!=='主'){let k=token.length-1;ok(uv[k]===null);uv[k]=[s.length,s.length+t.length,t]}
   s+=t+E[i][3]
  }
  ok(s.length===371&&uv.every(Boolean))
  let pats=[det(false),det(true),...[uv[0][2],uv[1][2]].map(t=>[t])]
  let group=[table,table.filter(z=>z[2]==='f105v.32'),table.filter(z=>z[2]!=='f105v.32'),table.filter(z=>z[1]==='+'),table.filter(z=>z[4]==='血'),table.filter(z=>/血[闭閉]/.test(z[4]))]
  let types=x=>new Set(x.map(t=>t[0])).size
  let J=[0,1].map(w=>group.map(g=>[
   g.length,types(g),sum(g.map(z=>z[5].split('?').length-1)),sum(g.map(z=>z[5].length)),
   pats.map(p=>{
    let m=g.map(z=>scan(z[5],p,w).length),found=g.filter((a,i)=>m[i])
    return [sum(m),found.length,types(found)]})
  ]))
  let A=pats.map(p=>{let u=scan(s,p,false);return [u.length,...uv.map(z=>relation(u,z))]})
  return [J,A]
 }
 function toys(){
  let t=rows(['b1.2.034 | abc_def | ~ | f09r.03 | CXT | ... 血 ... | ... x.b?z... b1.2.034 | ac | + | f1v.8 | QR | 血闭 | ~~~a?..'])
  ok(t[0][5]==='xb?z'&&t[1][4]==='血闭'&&t.length===2)
  for(let j=0;j<2;j++){
   const f=j?/^aii?(in|r)(qo?)?[ktpf]$/:/^aii?(in|r)q?o?[ktpf]$/,D=det(j)
   ok(D.every(t=>f.test(t))&&new Set(D).size===(j?48:64))
   for(let x of ['','x','airqkairqofo','aiiirokaiiinqtp','aiinkairp']) {
    let n=0
    for(let i=0;i<x.length;i++)for(let k=i+1;k<=x.length;k++)if(f.test(x.slice(i,k)))n++
    ok(n===scan(x,D,0).length)
   }
  }
  ok(scan('a?a',['aa','ab'],1).length===3&&scan('a?a',['aa','ab'],0).length===0)
  ok(ser(relation([[0,2],[2,3],[2,4],[3,5],[4,6],[1,6]],[2,4]))===ser([1,3,4]))
  return true
 }
 return {collect,pre,score,toys}
})(hash,util)
const {ser}=util
function check(x,at){if(!x)throw Error(at||'check failed')}
function pinned(){
  const src=read(join(__dirname,'expected.jsonl'),'utf8')
  const [p,r]=src.trimEnd().split('\n').map(t=>JSON.parse(t))
  check(src===ser(p)+ser(r),'wire format')
  check(hash(ser(p))==='9ff00919c2bd0493fd15274796c78c9d54ea2c3cd69a6806eb193d7896dae345','input')
  check(hash(ser(r))==='a9d858d6c19d1f0a75f6cfb3e85677091829055aad0f2b88c02520ae10f132ab','score')
  const [s,t]=r
  check(ser(s[0])===ser(s[1]),'wildcard sensitivity')
  for(const groups of s) {
    const [all,c,o]=groups
    for(let k=0;k<=3;k++)check(all[k]===c[k]+o[k])
    for(let j=0;j<4;j++)
      for(let k=0;k<3;k++)check(all[4][j][k]===c[4][j][k]+o[4][j][k])
    for(const [n,b,q,len,det] of groups) {
      check(n>=b&&n<=len&&q<=len)
      for(const [d,l,i] of det)check(d>=l&&l>=i&&i<=b&&l<=n)
      for(let k=0;k<3;k++)check(det[1][k]<=det[0][k])
    }
  }
  for(const [n,u,v] of t)
    for(const [a,b,c] of [u,v])check(a<=b&&b<=c&&c<=n)
  return [p,r]
}
module.exports={core,pinned}
if(require.main===module){
  check(core.toys())
  const [p,r]=pinned(),paths=process.argv.slice(2)
  if(paths.length===0)console.log('Checksums, aggregate invariants and synthetic probes OK. No source replay.')
  else {
    check(paths.length===3,'three input paths needed')
    const src=paths.map(f=>read(f,'utf8').replace(/\r\n?/g,'\n'))
    const prep=()=>{const z=core.collect(...src);check(ser(core.pre(z))===ser(p),'input mismatch');return z}
    prep()
    check(ser(core.score(prep()))===ser(r),'score mismatch')
    console.log('Input, replay and score verified.')
  }
}
