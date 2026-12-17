'use strict'
const {join}=require('node:path')
const s=require('node:fs').readFileSync(join(__dirname,'expected.jsonl'),'utf8')
const ok=x=>{if(!x)throw Error('label summary mismatch')}
ok(require('node:crypto').createHash('sha256').update(s).digest('hex')==='88978dbf11584c6971ca18176a1c787d0172d348758a0e6d5d81403de3681f9d')
const [reports,[pages,N,expect],[z,p,p0,T,types,shared,Z1,P1,both,only,U1]]=s.trimEnd().split('\n').map(JSON.parse)
ok(pages===45&&N===849)
const rounding=y=>Array.from({length:N+1},(_,k)=>k).filter(k=>
  (2*y-1)*N<=2*k*1000&&2*k*1000<(2*y+1)*N)
let candidates=[]
for(const [label,a,b,p100,diff] of reports){
 ok(label&&a-b===diff&&p100>0&&p100<100)
 candidates.push(rounding(a),rounding(b))
}
ok(JSON.stringify(candidates)===JSON.stringify(expect))
ok(z+p0===T&&z+p!==T)
ok(both+only<=shared&&U1===Z1+P1-2*both-only&&U1<=types)
console.log('Reported gaps in tenths of a percentage point:',reports.map(r=>r[4]))
console.log('Conditional integer counts only:',candidates)
console.log('Unresolved discrepancy in token totals:',z+p-T)
