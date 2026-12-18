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
// Each target list is the catalogue's own reported visual proposal, not a botanical identification.
const targets = {
  f102r1: ['f37v','f1v'], f102r2: ['f47v','f32v','f53r','f18v','f23r'],
  f102v2: ['f36r'], f102v1: ['f19r']
};
// Catalogue association is textual provenance; this guard rechecks only the ZL editor's annotations.
if(pin[1]==='ZL'){
  const lines=file.toString('utf8').split(/\r?\n/);
  for(const [id,note] of [
    ['f99r.45,@Lc','94a'],['f99r.46,@Lf','94b'],['f100r.2,@Lf','116'],
    ['f102r1.2,@Lf','201b'],['f102r1.12,@Lc','203a']
  ]){
    const rows=lines.filter(l=>l.startsWith('<'+id+'>'));
    if(rows.length!==1 || !rows[0].includes('<!'+note+'>')) throw Error('Annotation guard');
  }
}
const targetFaces = new Set(Object.values(targets).flat());
const individual=new Map();
const meta=new Map(), paragraphs=new Map(), labels=new Map(), seen=new Set();
for (const line of file.toString('utf8').split(/\r?\n/)) {
  const h=line.match(/^<(f\d+[rv]\d*)>\s(.*)$/);
  if(h) {
    const section=h[2].match(/\$I=([A-Za-z])(?=[ >]|$)/), language=h[2].match(/\$L=([A-Za-z])(?=[ >]|$)/);
    meta.set(h[1],[section?.[1],language?.[1]]); continue;
  }
  const m=line.match(/^<(f\d+[rv]\d*)\.(\d+),.(P0|Lf)>\s*(.*)$/);
  if(!m) continue;
  const named=(m[1]==='f99r' && Number(m[2])===46) || (m[1]==='f100r' && Number(m[2])===2);
  if(m[3]==='Lf' && !(m[1] in targets) && !named) continue;
  const f=m[1], key=f+':'+Number(m[2]);
  if(seen.has(key)) throw Error('Duplicate site'); seen.add(key);
  const group=m[3]==='P0'?paragraphs:labels;
  const text=m[4].replace(/<![^>]*>|<%>|<\$>/g,'').replace(/<->|<~>/g,'.');
  const words=text.split(/[\s.]+/).filter(w=>/^[a-z]+$/.test(w));
  if(named && m[3]==='Lf') {
    const tokens=text.trim().split(/[\s.]+/).filter(Boolean);
    if(tokens.length===1 && /^[a-z]+$/.test(tokens[0])) individual.set(f,tokens[0]);
  }
  if(!group.has(f)) group.set(f,{words:[],rows:0});
  group.get(f).rows++; group.get(f).words.push(...words);
}
const result=[];
for(const [source,faces] of Object.entries(targets)) {
  const {words,rows}=labels.get(source), inventory=new Set(words);
  for(const face of faces){
    const target=paragraphs.get(face).words, vocab=new Set(target), n=target.length;
    const hits=words.filter(w=>vocab.has(w)), [section,language]=meta.get(face)||[];
    let background=null;
    if(section==='H' && language){
      let total=0, overlap=0;
      for(const [other,[s,l]] of meta){
        if(targetFaces.has(other) || s!=='H' || l!==language || !paragraphs.has(other)) continue;
        const candidate=paragraphs.get(other).words, k=candidate.length;
        if(4*k<3*n || 4*k>5*n) continue;
        total++; overlap+=Number(candidate.some(w=>inventory.has(w)));
      }
      background=[total,overlap];
    }
    result.push([source,face,rows,words.length,n,new Set(hits).size,hits.length,background]);
  }
}
const body=paragraphs.get('f96v').words;
const direct=['f99r','f100r'].map(f=>[individual.has(f),body.length,individual.has(f)?body.filter(w=>w===individual.get(f)).length:null]);
process.stdout.write(JSON.stringify([pin[1],result,direct])+'\n');
