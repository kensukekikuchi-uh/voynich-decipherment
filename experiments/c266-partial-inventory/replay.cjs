#!/usr/bin/env node
'use strict';
// Do not fetch or output the printed table or an original manuscript word.
const fs=require('node:fs'),crypto=require('node:crypto');
const sha=t=>crypto.createHash('sha256').update(t).digest('hex');
const units=[...new Set(fs.readFileSync(process.argv[2],'utf8').trim().split(/\s+/))].sort();
if(sha(units.join('\n')+'\n')!=='b405d02806d77395d37f991ba26198148472a6813084ec04f3f3fcbf80d62b1c')
  throw Error('Unexpected unit inventory: check the printed EVA headers.');
const file=fs.readFileSync(process.argv[3]), pins={
  bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc:[411671,'ZL'],
  '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5':[342104,'IT'],
  eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2:[343891,'RF']};
const pin=pins[sha(file)];
if(!pin||pin[0]!==file.length) throw Error('Unexpected IVTFF input');
const faces=new Map(),first=new Map();
for(const line of file.toString('utf8').split(/\r?\n/)){
  const h=line.match(/^<(f\d+[rv]\d*)>\s(.*)$/);
  if(h){
    if(/\$I=H(?=[ >]|$)/.test(h[2])) faces.set(h[1],h[2].match(/\$Q=([A-Z])(?=[ >]|$)/)?.[1]);
    continue;
  }
  const m=line.match(/^<(f\d+[rv]\d*)\.(\d+),.P0>\s*(.*)$/);
  if(!m || !faces.has(m[1]) || first.has(m[1])) continue;
  const tokens=m[3].replace(/<![^>]*>|<%>|<\$>/g,'').replace(/<[-~]>/g,'.').split(/[\s.]+/).filter(Boolean);
  first.set(m[1],tokens[0]||null);
}
function ways(word){
  const dp=Array(word.length+1).fill(0);dp[0]=1;
  for(let i=0;i<word.length;i++) if(dp[i])
    for(const u of units) if(word.startsWith(u,i))
      dp[i+u.length]=Math.min(2,dp[i+u.length]+dp[i]);
  return dp.at(-1);
}
const result=[null,1,0].map(p=>{
  const counts=[0,0,0,0,0,0];
  for(const [face,Q] of faces){
    if(p!==null && (!Q || Q.charCodeAt(0)%2!==p)) continue;
    counts[0]++;const word=first.get(face);
    if(!word) counts[1]++;
    else if(!/^[a-z]+$/.test(word)) counts[2]++;
    else counts[3+ways(word)]++;
  } return counts;
});
process.stdout.write(JSON.stringify([pin[1], result])+'\n');
