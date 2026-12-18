#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const sha=s=>crypto.createHash('sha256').update(s,'utf8').digest('hex');
const args=process.argv.slice(2);if(args.length!==4)throw Error('Use TARGET_PUA R1 R2 R3');
const privateText=fs.readFileSync(args[0],'utf8').trim();
if(!/^[\uE061-\uE07A]{5}$/u.test(privateText))throw Error('Copy only the five private-use code points in the cited catalogue word');
const target=Array.from(privateText,c=>String.fromCharCode(c.charCodeAt(0)-0xe000)).join('');
if(sha(target+'\n')!=='28c8a586212cc5aa14dee009fa4133cd8b137d95f2b725c9931393e81e4a22a8')throw Error('Unexpected candidate rendering');
function records(face,lines){let rows=[];for(const line of lines){let m=line.match(/^<(f68r[123])\.([SX])\.(\d+);([A-Za-z0-9])>\s*(.*)$/);if(!m||m[1]!==face||(face==='f68r3'?m[2]!=='X':m[2]!=='S'))continue;
let n=+m[3],w=m[4],v=m[5].replace(/\{[^{}]*\}/g,'').trim();if(!/^[a-z]+(?:\.[a-z]+)*=$/.test(v))v='?';else v=v.slice(0,-1);
rows.push([n,w,v]);}rows.sort((a,b)=>a[0]-b[0]|| (a[1]<b[1]?-1:a[1]>b[1]?1:0));
if(new Set(rows.map(([n,w])=>n+';'+w)).size!==rows.length)throw Error('Duplicate locus/witness');return rows;}
const pins={"f68r3":"4db934ff185bdc1b2adca1403a7273c505410d34f28d4c1e5e62f5123abc9700","f68r1":"49926fb66058980cd133447d31bd7da863856f41c9ac24c91fe2dcadaf728e82","f68r2":"9b7c584be9f390483236b563b8618f55b0c188b369b1a9ec053f6a85a6d901f5"},panels={},located={},words=[],vWords=[],vControls=[];
for(const [i,face] of ['f68r1','f68r2','f68r3'].entries()){
 const rows=records(face,fs.readFileSync(args[i+1],'utf8').replace(/^\uFEFF/,'').split(/\r?\n/));
 if(sha(JSON.stringify(rows)+'\n')!==pins[face])throw Error('Unexpected canonical label records: '+face);
 const by={};panels[face]=by;
 for(const [n,w,v] of rows){
  if(face==='f68r3'&&n===2)continue;
  const usable=v!=='?',hit=usable&&v===target;
  if(w==='V'&&usable){vWords.push(v);if(!(face==='f68r3'&&n===1))vControls.push(v);}
  if(face==='f68r3'&&n===1){located[w]=[+usable,+hit];if(usable)words.push(v);continue}
  const a=by[w]||(by[w]=[0,0,0]);a[0]++;a[1]+=+usable;a[2]+=+hit;
 }}
const differentByOneAtEnd=words.filter(v=>v.length===target.length&&v.slice(0,-1)===target.slice(0,-1)&&v.at(-1)!==target.at(-1)).length;
const vf=new Map();for(const v of vWords)vf.set(v,(vf.get(v)||0)+1);
const tally=a=>[a.length,a.filter(v=>vf.get(v)===1).length];
const vBaseRate={allOther:tally(vControls),fiveLetterOther:tally(vControls.filter(v=>/^[a-z]{5}$/.test(v))),distinctAmongAll:vf.size};
process.stdout.write(JSON.stringify({panels,located,targetVariantForms:new Set(words).size,differentByOneAtEnd,vBaseRate})+'\n');
