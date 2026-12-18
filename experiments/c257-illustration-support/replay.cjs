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
const meta=new Map(), seen=new Set();
for(const line of file.toString('utf8').split(/\r?\n/)){
  const h=line.match(/^<(f\d+[rv]\d*)>\s(.*)$/);
  if(h){
    const fields=[['Q','[A-Z]'],['I','[A-Z]'],['H','[0-9]'],['L','[AB]']].map(
      ([key,pattern])=>h[2].match(new RegExp('\\$'+key+'=('+pattern+')(?=[ >]|$)'))?.[1]);
    if(fields.every(Boolean)) meta.set(h[1],{face:h[1],Q:fields[0],I:fields[1],H:fields[2],L:fields[3],n:0});
    continue;
  }
  const r=line.match(/^<(f\d+[rv]\d*)\.(\d+),.P0>\s*(.*)$/);
  if(!r || !meta.has(r[1])) continue;
  const key=r[1]+':'+Number(r[2]);
  if(seen.has(key)) throw Error('Duplicate locus'); seen.add(key);
  meta.get(r[1]).n+=r[3].replace(/<![^>]*>|<%>|<\$>/g,'').replace(/<[-~]>/g,'.')
    .split(/[\s.]+/).filter(x=>/^[a-z]+$/.test(x)).length;
}
const pages=[...meta.values()].filter(p=>p.n>=20);
const distinct=xs=>[...new Set(xs)].sort();
let initial=0, retained=0;
const retainedFaces=new Set(), retainedQ=new Set();
for(let i=0;i<pages.length;i++) for(let j=0;j<i;j++){
  const a=pages[i],b=pages[j];
  if(a.Q!==b.Q||a.H!==b.H||a.L!==b.L||a.I===b.I||4*Math.max(a.n,b.n)>5*Math.min(a.n,b.n)) continue;
  initial++;
  const enough=[a.I,b.I].every(I=>pages.filter(p=>p.Q!==a.Q&&p.H===a.H&&p.L===a.L&&p.I===I).length>=2);
  if(enough){retained++;retainedFaces.add(a.face);retainedFaces.add(b.face);retainedQ.add(a.Q);}
}
// Build clique edges for classes sharing a Q/H/L cell. These have exactly the
// same type-to-type connectivity as the bipartite class/cell incidence graph.
function design(omit){
  const cells=new Map();
  for(const p of pages){
    if(p.Q===omit) continue;
    const key=[p.Q,p.H,p.L].join('/');
    if(!cells.has(key)) cells.set(key,new Set()); cells.get(key).add(p.I);
  }
  const adj=new Map(), direct=new Map(); let occupied=0;
  for(const [key,is] of cells){
    const types=[...is].sort(); occupied+=types.length;
    for(const x of types){
      if(!adj.has(x)) adj.set(x,new Set());
      for(const y of types) adj.get(x).add(y);
    }
    for(let j=0;j<types.length;j++) for(let k=j+1;k<types.length;k++){
      const pair=types[j]+types[k];
      if(!direct.has(pair)) direct.set(pair,new Set());
      direct.get(pair).add(key.split('/')[0]);
    }
  }
  const seen=new Set(), components=[];
  for(const start of adj.keys()){
    if(seen.has(start)) continue;
    const stack=[start],part=[];
    while(stack.length){
      const x=stack.pop(); if(seen.has(x)) continue;
      seen.add(x);part.push(x);for(const y of adj.get(x)) stack.push(y);
    }
    components.push(part.sort().join(''));
  }
  return [cells.size,adj.size,occupied,components.sort(),
    [...direct.keys()].sort().map(k=>[k,distinct(direct.get(k)).join('')])];
}
const full=design(null), types=distinct(pages.map(p=>p.I));
const after=distinct(pages.map(p=>p.Q)).map(Q=>design(Q)[3]), stable=[];
for(let j=0;j<types.length;j++) for(let k=j+1;k<types.length;k++)
  if(after.every(cc=>cc.some(c=>c.includes(types[j])&&c.includes(types[k])))) stable.push(types[j]+types[k]);
process.stdout.write(JSON.stringify([pin[1],[pages.length,initial,retained,retainedFaces.size,retainedQ.size],full,stable])+'\n');
