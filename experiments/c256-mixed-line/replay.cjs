#!/usr/bin/env node
'use strict';
// Offline. Usage: node replay.cjs path/to/ZL3b-n.txt
const fs = require('node:fs'), {createHash} = require('node:crypto');
const file = fs.readFileSync(process.argv[2]);
const pins = {
  'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc': [411671,'ZL'],
  '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5': [342104,'IT'],
  'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2': [343891,'RF']
};
const pin=pins[createHash('sha256').update(file).digest('hex')];
if (!pin || file.length !== pin[0]) throw Error('Unexpected input; stopped.');
const rows=[];
for(const line of file.toString('utf8').split(/\r?\n/)){
  const m=line.match(/^<(f\d+[rv]\d*)\.(\d+),.(P0|Lx)>\s*(.*)$/);
  if(m) rows.push({face:m[1],type:m[3],raw:m[4]});
}
const clean=raw=>raw.replace(/<![^>]*>|<%>|<\$>/g,'').trim();
const words=s=>s.split(/[\s.]+/).filter(Boolean);
const loci=rows.filter(r=>r.face==='f116v' && r.type==='Lx');
let out=[pin[1],loci.length,null];
if(loci.length===1){
  const query=words(clean(loci[0].raw));
  if(query.length===2 && query.every(w=>/^[a-z]+$/.test(w))){
    const total=[0,0,0,0], pages=Array.from({length:4},()=>new Set());
    for(const row of rows){
      if(row.type!=='P0'||row.face==='f116v') continue;
      for(const section of clean(row.raw).split(/<[-~]>/)){
        const tokens=words(section);
        for(const [i,w] of tokens.entries()){
          const checks=[w===query[0], w===query[1], w===query[0]&&tokens[i+1]===query[1],
            w===query[1]&&tokens[i+1]===query[0]];
          checks.forEach((hit,k)=>{if(hit){total[k]++;pages[k].add(row.face);}});
        }
      }
    }
    out[2]=total.map((n,k)=>[n,pages[k].size]);
  }
}
process.stdout.write(JSON.stringify(out)+'\n');
