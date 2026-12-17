'use strict'
const raw=require('node:fs').readFileSync(require('node:path').join(__dirname,'expected.jsonl'),'utf8')
const ok=x=>{if(!x)throw Error('C207 record mismatch')}
ok(require('node:crypto').createHash('sha256').update(raw).digest('hex')==='b0d36fe89223b8adca6bfde07d1d5a7586aafcb4d9112c2d2e33243141e74415')
const [a,b,h,blind]=raw.trim().split('\n').map(JSON.parse)
ok(a[1].startsWith('f'+b[1])&&a[2]===b[2])
ok(a[3].reduce((x,y)=>x+y,0)===12&&a[4].includes(b[4]))
ok(b[4]!==b[5]&&a[5]===b[5]&&a[6]&&b[6])
ok(h[1]==='19.68.1'&&h[3]<h[4]&&blind[1]===null)
console.log('C207 counts and referent distinctions checked; no blind score')
