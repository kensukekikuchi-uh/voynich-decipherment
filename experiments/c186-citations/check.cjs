'use strict'
const {join}=require('node:path'), fs=require('node:fs')
const digest=x=>require('node:crypto').createHash('sha256').update(x).digest('hex')
const same=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('check failed')}
const s=fs.readFileSync(join(__dirname,'expected.jsonl'),'utf8')
same(digest(s),'c8d915cc0f2a8ec45e49f419788abfe91daf1c0cfbb026ce0d7258c53c388295')
const [bib,rows,[first,a,second,b]]=s.trimEnd().split('\n').map(x=>JSON.parse(x))
// April through August, as given in the referenced modern comparison.
const months=["f3a5dada926b6f2fb6806483c124b02a54a3713ba2644024acf1a930778b78e6","ee4d988c65de860fabbfbcd27f73d50bbebe3fba37fe419284f4811389c30bdc","520be1a970ab91c5375e7895faa41d718fb07a5e11ad406f8ca7a465cf873343","73e9542cf9ad79a4a086daabe2ceeb8068a58f2bd847a13ed0a0a69b3d08912e","8696223da2ae2810a2995577202dbf88f445019c333063821ea1ba220b155da3"]
const hits=set=>set.filter(m=>rows.some(([k,,q,,,x])=>k==='R'&&m===q&&x===1))
for(const [k,locator,m,w,role,flag] of rows){
 const [,sig,work,,edition]=bib.find(r=>r[0]===k)
 same(!!locator&&!!sig&&work<1500&&edition>1900,true)
 if(role==='month') {
  same(m>=4&&m<=8,true)
  same(+(digest(w.toLowerCase())===months[m-4]),flag)
 } else {
  same([m,flag],[null,null])
 }
}
for(const set of [first,second]){
 for(const m of set)same(rows.some(([k,,q])=>k==='R'&&m===q),true)
}
same(hits(first),a); same(hits(second),b)
same(rows.filter(r=>r[0]==='L'&&r[5]===1).map(r=>r[2]),[8])
same(new Set(rows.filter(r=>r[0]==='R'&&r[2]===5).map(r=>r[5])).size,2)
same(rows.filter(r=>r[4]!=='month').length,2)
console.log('PASS: two bibliographic groups, month and sense distinctions',a,b)
