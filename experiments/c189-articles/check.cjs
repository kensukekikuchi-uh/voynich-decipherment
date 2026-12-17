'use strict'
const {join}=require('node:path')
const s=require('node:fs').readFileSync(join(__dirname,'expected.jsonl'),'utf8')
const check=ok=>{if(!ok)throw Error('record mismatch')}
check(require('node:crypto').createHash('sha256').update(s).digest('hex')==='ba81310bff253f018cabca43b730b7842e07004cf351bffb1fc7f1124b933655')
const [examples,forms]=s.trimEnd().split('\n').map(x=>JSON.parse(x))
for (const [code,target] of [['D','musdel'],['G','musmel']]) {
  const rows=examples.filter(x=>x[0]===code)
  const exact=rows.filter(x=>x[3].toLowerCase()===target)
  const articles=rows.filter(x=>x[2]==='der')
  check(exact.length===(code==='D'?1:0))
  check(articles.length===(code==='D'?2:0))
  check(exact.every(x=>!articles.includes(x)))
}
const der=row=>row[4].includes('der')
const mlg=forms.filter(row=>row[0]==='MLG')
check(mlg.length===2&&mlg.every(row=>der(row)===(row[3]==='dat')))
const neuter=forms.filter(row=>row[0]==='MHG'&&row[1]==='n')
check(new Set(neuter.filter(row=>row[2]==='sg').map(row=>row[3])).size===4)
check(neuter.filter(der).length===1)
check(neuter.filter(der).every(row=>row[2]==='pl'&&row[3]==='gen'))
console.log('PASS: no literal pair in selected citations; singular and plural distinguished')
