'use strict'
const {join}=require('node:path')
const s=require('node:fs').readFileSync(join(__dirname,'expected.jsonl'),'utf8')
const verify=c=>{if(!c)throw Error('ledger mismatch')}
verify(require('node:crypto').createHash('sha256').update(s).digest('hex')==='1b69898fed3e59e3ad0323db71803b04f033107a63e0214d6449da119fc0c4f6')
const [observations,claims]=s.trimEnd().split('\n').map(x=>JSON.parse(x))
const folios=new Map(observations.map(([f,...row])=>[f,row]))
verify(folios.size===2&&observations.length===2)
for (const [id,[layout,n,first,cites,limit,mapping,transfer]] of folios) {
  verify(first!==cites&&limit&&mapping===null&&transfer===null)
  verify(id==='f1r'?layout==='columns'&&n===3:layout==='one-line'&&n===1)
}
const distinct=(match,key,col)=>new Set(claims.filter(row=>row[match]===key).map(row=>row[col]))
verify(distinct(1,'Brumbaugh',2).size===2)
verify(distinct(2,'Mattioli',1).size===2)
verify(distinct(1,'Brumbaugh',0).size===2&&distinct(2,'Mattioli',0).size===2)
console.log('PASS: two layouts; unresolved mapping and transfer; conflicting attributions')
