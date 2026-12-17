'use strict'
const {join}=require('node:path')
const s=require('node:fs').readFileSync(join(__dirname,'expected.jsonl'),'utf8')
const ok=x=>{if(!x)throw Error('catalogue summary mismatch')}
ok(require('node:crypto').createHash('sha256').update(s).digest('hex')==='51c687396f3510d4cf5eec9eab77f564a569d9891ea2f2c346dbf246a63512f1')
const [rows,example,[small,large,n,classCounts,confirmed]]=s.trimEnd().split('\n').map(JSON.parse)
const choices=new Map()
for(const [h,p,i,kind] of rows){
 if(!choices.has(h))choices.set(h,new Set())
 choices.get(h).add(p+':'+i)
 ok(kind===(h==='f96v'?'resemblance':'common subject proposed'))
}
ok(choices.get('f96v').size===2&&choices.get('f37v').size===1)
ok(example[1].includes('f96v')&&example[1].includes('f99r'))
ok(small===12&&large===130&&n===classCounts.reduce((a,b)=>a+b,0))
ok(confirmed===null)
console.log('Two references to f96v; '+n+' reported visual candidates in the other study; independent textual success count unverified.')
