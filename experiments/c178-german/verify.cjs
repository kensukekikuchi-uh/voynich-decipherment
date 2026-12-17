'use strict'
const {readFileSync:read}=require('node:fs'),{join}=require('node:path')
const s=read(join(__dirname,'evidence.json'),'utf8')
const check=x=>{if(!x)throw Error('check')}
check(require('node:crypto').createHash('sha256').update(s,'utf8').digest('hex')==='2385dbb0441466fe27de249f07bce431698f3bb312afb48a5f81870f7ce47a12')
const records=JSON.parse(s),early=records.filter(x=>x.early)
const only=(a,flag)=>a.filter(x=>x.selected.includes(flag))
const unique=a=>new Set(a).size
check(records.length===9&&unique(records.map(x=>x.url))===6)
for(let r of records)check(r.url.startsWith('https://fwb-online.de/lemma/')&&r.place&&r.edition&&r.date&&r.region)
const short=only(early,'instruction'),milk=only(early,'milk-with-l')
check(short.length===3&&only(short,'medical').length===2&&only(short,'culinary').length===1)
check(milk.length===3&&only(early,'liver-separate').length===0&&only(early,'liver-compound').length===0)
let shared=short.flatMap(x=>milk.filter(y=>y.edition===x.edition).map(y=>[x,y]))
check(shared.length===2&&unique(shared.map(([x])=>x.edition))===1)
check(shared.every(([x,y])=>x.place!==y.place))
check(only(short,'milk-with-l').length===0)
console.log('PASS: 9 notes; 3 early instruction citations, 3 early milk citations; one overlapping title, no shared locus.')
