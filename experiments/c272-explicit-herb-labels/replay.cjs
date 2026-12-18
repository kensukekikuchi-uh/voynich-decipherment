#!/usr/bin/env node
'use strict';
// Read only an already-held, fixed input. No manuscript strings are written.
const fs=require('node:fs'),crypto=require('node:crypto');
const sha=t=>crypto.createHash('sha256').update(t).digest('hex');
const file=fs.readFileSync(process.argv[2]), pins={
  bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc:[411671,'ZL'],
  '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5':[342104,'IT'],
  eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2:[343891,'RF']};
const pin=pins[sha(file)];
if(!pin||pin[0]!==file.length) throw Error('Unexpected IVTFF input');
function c272(raw){
const excluded=new Set('f16r f41v f2r f3v f29v f31r f27r f68r f15v f116v'.split(' ')),h=new Map();
function tokenize(line){return line.replace(/<![^>]*>|<%>|<\$>/g,'').replace(/<[-~]>/g,'.').split(/[\s.]+/).filter(Boolean)}
for(const line of raw.split(/\r?\n/)){
 const header=line.match(/^<(f\d+[rv]\d*)>\s+(.*)$/);
 if(header){if(!/^f49[rv]/.test(header[1]) && /\$I=H(?=[ >]|$)/.test(header[2]))h.set(header[1],{first:undefined,nLp:0,labels:[]});continue}
 const id=line.match(/^<(f\d+[rv]\d*)\.(\d+),.(P0|Lp)>\s*/);
 if(!id||!h.has(id[1]))continue;const a=h.get(id[1]);
 if(id[3]==='P0' && a.first===undefined)a.first=tokenize(line.slice(id[0].length))[0]||null;
 if(id[3]==='Lp'){a.nLp++;for(let w of tokenize(line.slice(id[0].length)))if(/^[a-z]+$/.test(w))a.labels.push(w)}
}
return [false,true].map(outside=>{
 let whole=0,hasLp=0,tokens=0,eligible=0,match=0;
 for(let [f,a]of h){if(outside&&excluded.has(f.replace(/([rv])\d+$/,'$1')))continue;
 whole++;if(a.nLp)hasLp++;tokens+=a.labels.length;
 if(a.labels.length && a.first && /^[a-z]+$/.test(a.first)){
 eligible++;if(a.labels.includes(a.first))match++;
 }}
 return [whole,hasLp,tokens,eligible,match];
});
}
process.stdout.write(JSON.stringify([pin[1],c272(file.toString('utf8'))])+'\n');
