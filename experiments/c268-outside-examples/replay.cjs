#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const units=[...new Set(fs.readFileSync(process.argv[2],'utf8').trim().split(/\s+/))].sort();
if(sha(units.join('\n')+'\n')!=='b405d02806d77395d37f991ba26198148472a6813084ec04f3f3fcbf80d62b1c')
  throw Error('Unexpected unit inventory: check the printed EVA headers.');

const pins={
  bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc:[411671,'ZL'],
  '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5':[342104,'IT'],
  eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2:[343891,'RF']};
const names=['ZL','IT','RF'];
if(process.argv.length!==6) throw Error('Use: node replay.cjs UNITS ZL IT RF');
const raws=names.map((name,i)=>{
 const b=fs.readFileSync(process.argv[i+3]),p=pins[sha(b)];
 if(!p||p[0]!==b.length||p[1]!==name)throw Error('Wrong input or wrong order: '+name);
 return b.toString('utf8');
});
function c268(files,units) {
const targets=new Set('f16r f41v f2r f3v f29v f31r f27r f68r f15v f116v'.split(' '));
function state(raw){
let map=new Map(),allH=0;
for(let line of raw.split(/\r?\n/)) {
let h=line.match(/^<(f\d+[rv]\d*)>\s+(.*)$/);if(h) {if(/\$I=H(?=[ >]|$)/.test(h[2])) {allH++;if(!targets.has(h[1].replace(/([rv])\d+$/,'$1')))map.set(h[1],undefined)}continue}
let m=line.match(/^<(f\d+[rv]\d*)\.(\d+),.P0>\s*(.*)$/);if(!m||!map.has(m[1])||map.get(m[1])!==undefined)continue;
let t=m[3].replace(/<![^>]*>|<%>|<\$>/g,'').replace(/<[-~]>/g,'.').split(/[\s.]+/).filter(Boolean)[0]||'';
map.set(m[1],t)}
function seg(w){if(!w||!/^[a-z]+$/.test(w))return -1;let memo=new Map([['',1]]);function go(w){if(!memo.has(w))memo.set(w,Math.min(2,units.reduce((n,u)=>n+(w.startsWith(u)?go(w.slice(u.length)):0),0)));return memo.get(w)}return go(w)}
let a={allH,excluded:allH-map.size,total:map.size,missing:0,impure:0,eligible:0,hist:[0,0,0]};let valid=new Map();
for(let [face,w] of map){if(!w){a.missing++;continue}let s=seg(w);if(s<0){a.impure++;continue}a.eligible++;a.hist[s]++;valid.set(face,[w,s])}return [a,valid]}
let tripleFaceIds=[];let read=files.map(state),hist=[0,0,0,0],spell=0,single=0,both=0,common=0;for(let [f] of read[0][1]){let obs=read.map(x=>x[1].get(f));if(obs.some(x=>!x))continue;common++;let pos=obs.filter(x=>x[1]>0).length;hist[pos]++;if(pos===3){tripleFaceIds.push(f);let e=new Set(obs.map(x=>x[0])).size===1,u=obs.every(x=>x[1]===1);spell+=e;single+=u;both+=e&&u}}
const leaf=f=>f.match(/^f(\d+)/)[1];
const usedLeaves=new Set([...targets].map(leaf));
const unexposed=tripleFaceIds.filter(f=>!usedLeaves.has(leaf(f)));
return {versions:read.map(x=>x[0]),common,hist,spell,single,both,
  posthocLeafDiagnostic:{distinctPositiveFolioNumbers:new Set(tripleFaceIds.map(leaf)).size,
  excludedDueToOppositeSide:tripleFaceIds.length-unexposed.length,
  remainingDistinctFolioNumbers:new Set(unexposed.map(leaf)).size}}}

process.stdout.write(JSON.stringify(c268(raws,units))+'\n');
