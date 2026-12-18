#!/usr/bin/env node
'use strict';
// This is a fixed printed-line check, not a decoder or a key search.
const fs=require('node:fs'),crypto=require('node:crypto');
const lines=fs.readFileSync(process.argv[2],'utf8').trim().split(/\r?\n/);
if(lines.length!==2)throw Error('Supply exactly two input lines from the specified example');
const source=lines[0].trim().split(/\s+/), target=lines[1].trim().replace(/[.]$/,'').split(/\s+/);
if(!source.every(w=>/^[A-Z0-9]+$/.test(w))||!target.every(w=>/^[\u05d0-\u05eaN]+$/.test(w)))throw Error('Unexpected extraction: do not infer the missing letter');
const sorted=words=>words.map(w=>[...w].sort().join('')).sort().join('\n')+'\n';
const hash=words=>crypto.createHash('sha256').update(sorted(words),'utf8').digest('hex');
if(hash(source)!=='39f2a15761354eb75bfce8f28831007385b3b90cd002172ded01a42bca6f61d1'||hash(target)!=='b2c9b10a2ed1ea1d847a36510f57b3297a4870a200dce4c7897fe3dfa90d8be7')throw Error('The printed example does not match the reported text-layer inputs');
function freq(list){const f=new Map();for(const x of list)f.set(x,(f.get(x)||0)+1);return f}
function wordsSummary(ws){const l=ws.map(w=>w.length);return {words:ws.length,chars:l.reduce((a,b)=>a+b,0),lengths:[1,2,3,4,5].map(i=>l.filter(n=>n===i).length),types:new Set(ws.join('')).size}}
function signatures(ws){const global=freq(ws.join(''));return ws.map(w=>
 [...freq(w)].map(([c,n])=>[n,global.get(c)]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]).map(v=>v.join(':')).join(','))}
const observed=target.map(w=>w.replace('N',''));
const symbols=[...new Set(observed.join(''))];
if(target.join('').split('N').length!==2||symbols.length!==14||/[ךםןףץ]/u.test(observed.join('')))throw Error('Unexpected glyph count');
const ref=freq(signatures(source)), overlaps=[];
for(const repl of [...symbols,'?']){
 const candidate=target.map(w=>w.replace('N',repl)), sample=freq(signatures(candidate));
 let n=0;for(const [key,k] of ref)n+=Math.min(k,sample.get(key)||0);overlaps.push(n);
}
const histogram=Object.fromEntries([...freq(overlaps)].sort(([a],[b])=>a-b));
const result={source:wordsSummary(source),targetHebrewOnly:wordsSummary(observed),targetWithUnknown:wordsSummary(target),
  substitutionCases:overlaps.length,maximumSignatureOverlap:Math.max(...overlaps),histogram};
process.stdout.write(JSON.stringify(result)+'\n');
