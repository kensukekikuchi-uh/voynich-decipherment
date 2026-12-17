'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const p=raw(['expected.jsonl']),q=raw(['..','c202-labels','expected.jsonl'])
const ok=x=>{if(!x)throw Error('C210 B record mismatch')}
ok(hash(p)==='6f410c5fc6c73388c76efa6bd6779bdd4a43e99e609c5bd06529e7c3fd9ef9ba')
ok(hash(q)==='88978dbf11584c6971ca18176a1c787d0172d348758a0e6d5d81403de3681f9d')
const [a,now,then]=JSON.parse(q.trim().split('\n')[2])
const [z,fish,ram,...other]=p.trim().split('\n').map(JSON.parse)
ok(z[1]===a&&z[2]===then&&z[3]===now)
ok(fish[1]===ram[1]&&fish[3]===fish[4]+fish[5])
ok(other.pop()[1]===null&&other.pop()[3]==='absent')
ok(other.every(f=>f[1]!==fish[1]&&f[3]==='present'))
console.log('C210 catalogue examples checked; no individual hand assigned')
