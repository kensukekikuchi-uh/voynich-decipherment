'use strict'
const {join}=require('node:path')
const text=require('node:fs').readFileSync(join(__dirname,'expected.jsonl'),'utf8')
const ok=x=>{if(!x)throw Error('comparison audit failed')}
ok(require('node:crypto').createHash('sha256').update(text).digest('hex')==='fad4bc3f8d6c32ceb3decc40041fb751cace58dcab875268a245eacc98f7334e')
const [dates,quantities,target]=text.trimEnd().split('\n').map(JSON.parse)
const [nameDate,artRange,copyDate]=dates.map(row=>row[3])
ok(dates[0][2]!==dates[1][2]&&nameDate<artRange[0]&&copyDate>artRange[1])
ok(target.length===2&&target[0][0]===4&&target[1][0]===4)
ok(target[0][1]===17&&target[1][1]===18)
let comparable=0,matches=0
for(const [source,role,value,repeats,length] of quantities){
  ok(source&&role&&value)
  if(repeats===null||length===null)continue
  comparable++
  if(target.some(([r,l])=>r===repeats&&l===length))matches++
}
ok(quantities.length===7&&comparable===0)
console.log('Selected quantities lack a directly comparable repeat specification; not evidence for a mismatch.')
