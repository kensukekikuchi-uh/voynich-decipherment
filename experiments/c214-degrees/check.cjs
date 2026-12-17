'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const ok=x=>{if(!x)throw Error('C214 record mismatch')}
const records=raw(['expected.jsonl']),base=raw(['..','c202-labels','expected.jsonl'])
ok(hash(records)==='9a78438d33531009d6c1e16d24a9abbdc06210946c6ca947a90364ee2682a779')
ok(hash(base)==='88978dbf11584c6971ca18176a1c787d0172d348758a0e6d5d81403de3681f9d')
const [a,f,z]=records.trim().split('\n').map(JSON.parse)
const s=JSON.parse(base.trim().split('\n')[2])
ok(a[2]===a[3]*a[4]&&f[1]===f[3]+f[4]&&a[4]===10*f[2])
ok(z[2]===s[0]&&z[3]===s[6]&&z[4]===z[1]*a[4]&&z[5]===z[4]-z[2])
ok([a,f,z].every(row=>row.at(-1)===null))
console.log('C214 slot arithmetic only; no proper-name counts')
