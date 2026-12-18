#!/usr/bin/env node
'use strict';
// Usage: node replay.cjs /path/to/macer_complete.json
const fs=require('node:fs'), crypto=require('node:crypto');
const file=fs.readFileSync(process.argv[2]);
if(file.length!==127299 || crypto.createHash('sha256').update(file).digest('hex')!==
  '652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6') throw Error('Wrong input');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u')
  .replace(/j/g,'i').match(/[a-z]+/g)||[];
const rows=JSON.parse(file.toString('utf8')).chapters.map(ch=>{
  const h=words(ch.name);
  if(h[0]==='de') h.shift();
  return {name:h,body:words(ch.text.split('About this digital edition')[0])};
});
if(rows.length!==77 || rows.some(r=>r.name.length!==1) ||
   rows.reduce((n,r)=>n+r.body.length,0)!==13978) throw Error('Unexpected edition schema');
const calibration=[0,0,0,0];
for(const [i,r] of rows.entries()){
  const n=r.name[0];
  calibration[0]+=Number(r.body.includes(n));
  calibration[1]+=Number(rows[(i+1)%rows.length].body.includes(n));
  calibration[2]+=Number(r.body[0]===n);
  calibration[3]+=Number(r.body.slice(1).includes(n));
}
// Bound both suffixes independently, not just their edit distance or their length difference.
const relaxed=(a,b)=>{
  if(a===b) return true;
  let j=0;
  while(j<Math.min(a.length,b.length) && a[j]===b[j]) j++;
  return j>=4 && Math.max(a.length-j,b.length-j)<=2;
};
const matches=rows.map((r,i)=>[false,true].map(loose=>{
  const hits=rows.map(({body})=>body.slice(1).some(w=>loose?relaxed(r.name[0],w):r.name[0]===w));
  return [hits.filter(Boolean).length,hits[i]];
}));
const querySummaries=[null,1,0].map(parity=>{
  const subset=matches.filter((_,i)=>parity===null||(i+1)%2===parity);
  const byMethod=[0,1].map(k=>{
    const out=[0,0,0,0,0];
    for(const row of subset){
      const [n,yes]=row[k];
      out[yes?(n===1?0:1):(n===0?3:2)]++;
      out[4]+=n-Number(yes);
    }
    return out;
  });
  const gained=subset.filter(([a,b])=>b[1]&&!a[1]).length;
  const lostUnique=subset.filter(([a,b])=>a[1]&&a[0]===1&&b[0]!==1).length;
  return [byMethod,gained,lostUnique];
});
process.stdout.write(JSON.stringify([calibration,querySummaries])+'\n');
