'use strict'
const {join}=require('node:path')
const text=require('node:fs').readFileSync(join(__dirname,'expected.jsonl'),'utf8')
const check=x=>{if(!x)throw Error('citation audit failed')}
check(require('node:crypto').createHash('sha256').update(text).digest('hex')==='e4b1466d8896be93e25f670b9c21ba786c281827f241f6237418bc3e7c0390ea')
const rows=JSON.parse(text)
check(rows.length===5&&new Set(rows.map(r=>r[0]+':'+r[1])).size===5)
let medieval=0,partial=0,direct=0
for(const [work,place,first,last,verb,so,milk,gap] of rows){
  check(first<=last&&work&&place)
  if(milk)check(milk.includes('l'))
  if(!verb||!milk)check(gap===null)
  if(last>1500) continue
  medieval++
  if(verb&&milk)partial++
  if(so&&verb&&milk&&!milk.includes(' ')&&gap===0)direct++
}
check(medieval===3&&partial===1&&direct===0)
const separated=rows.filter(row=>row[0]==='Brunschwig')
check(separated.length===2&&separated.some(r=>r[4]==='nim'&&r[5])&&separated.some(r=>r[6]))
check(separated.every(row=>!(row[4]&&row[6])))
check(rows.some(row=>row[2]>1500&&row[7]===0&&row[5]===false&&row[6].includes(' ')))
console.log('PASS: citation, date and adjacency checks on the selected records')
