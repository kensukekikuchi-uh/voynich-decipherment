'use strict'
const fs=require('node:fs'), path=require('node:path')
const eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('comparison failed')}
const s=fs.readFileSync(path.join(__dirname,'expected.jsonl'),'utf8')
eq(require('node:crypto').createHash('sha256').update(s).digest('hex'),'d80b5e9c64c8578ba1920185e0bd4017c14613cb90e99c459b78a024bc659712')
const [rows,ref,unions]=s.trimEnd().split('\n').map(line=>JSON.parse(line))
eq(rows.length,10)
const out=[]
for (const [id,,,k] of rows) {
 eq(/^[0-3]{10}$/.test(k),true)
 const s=[],o=[],u=[],b=[]
 for (let i=0;i<10;i++) {
  if (k[i]==='1') s.push(3+i)
  if (k[i]==='0') u.push(3+i)
  else if (k[i]==='3') b.push(3+i)
  else o.push(3+i)
 }
 eq(u.length+o.length+b.length,10)
 out.push([id,s,o,u,b])
 console.log(id,'strict',s.length,'optional',o.length,'unknown',u.length,'optional upper',o.length+u.length)
}
eq(out,ref)
const unique=(n,i)=>{
 const v=new Set()
 for(let j=0;j<n;j++)for(const m of out[j][i])v.add(m)
 return [...v].sort((a,b)=>a-b)
}
for(const [n,i,...m] of unions)eq(unique(n,i),m)
eq(out.filter(r=>!r[3].length).map(r=>r[0]),['M1','Thott534'])
eq(Math.max(...out.map(r=>r[1].length)),2)
eq(Math.max(...out.map(r=>r[2].length)),4)
eq(out.filter(r=>!r[4].length).map(r=>r[0]),['M4'])
console.log('PASS: published table and calendar match counts')
