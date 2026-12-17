'use strict'
const raw=require('node:fs').readFileSync(require('node:path').join(__dirname,'expected.jsonl'),'utf8')
const sha=require('node:crypto').createHash('sha256').update(raw).digest('hex')
if(sha!=='ca603ddfdd45db9cb73adb1657e4deccf2ab1b7d3456f7ac485e09abe80937c8')throw Error('input')
let cells=JSON.parse(raw),s=new Set(),hits=0,best=0,trials=0
for(let [h,t,a,b] of cells){
 if(a===b||s.has(h+':'+t))throw Error('not distinct')
 s.add(h+':'+t)
}
let y=[...new Set(cells.flatMap(x=>x.slice(2)))]
for(let a of y)for(let b of y)for(let c of y){
 let k=0
 for(let [j,row] of cells.entries())for(let r of row.slice(2))k+=Number([a,b,c][j]===r)
 if(k>best){best=k;hits=0}
 if(k===best)hits++
 trials++
}
if(s.size!==3||trials!==64||best!==3||hits!==8)throw Error('check')
console.log('C218: distinct classes in each of three cells; at most 3 of 6 listed relations')
