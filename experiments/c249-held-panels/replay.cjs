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
// Validate the frozen ZL mask; use the corresponding addresses (not the ZL annotation) in IT/RF.
if(pin[1]==='ZL'){
  const lines=file.toString('utf8').split(/\r?\n/);
  for(const [id,num] of [['f99v.1,@Lc','95a'],['f99v.2,@Lf','95b'],['f99v.27,@Lf','110'],
    ['f99v.28,@Lf','110b'],['f100v.3,@Lf','133'],['f100v.6,@Lf','136']]){
    const rows=lines.filter(r=>r.startsWith('<'+id+'>'));
    if(rows.length!==1 || !rows[0].includes('<!'+num+'>')) throw Error('Annotation guard');
  }
}
const clean=s=>s.replace(/<![^>]*>|<%>|<\$>/g,'').replace(/<->|<~>/g,'.')
  .trim().split(/[\s.]+/).filter(Boolean);
const links=[['f99v.2','f44r'],['f100v.3','f13v'],['f100v.6','f90v2']];
const accepted=new Set(links.map(([id])=>id)), headers=new Map(), paragraphs=new Map(), labels=new Map();
for(const line of file.toString('utf8').split(/\r?\n/)){
  const h=line.match(/^<(f\d+[rv]\d*)>\s(.*)$/);
  if(h){
    const section=h[2].match(/\$I=([A-Za-z])(?=[ >]|$)/)?.[1];
    const lang=h[2].match(/\$L=([A-Za-z])(?=[ >]|$)/)?.[1];
    headers.set(h[1],[section,lang]); continue;
  }
  const m=line.match(/^<(f\d+[rv]\d*)\.(\d+),.(P0|Lf)>\s*(.*)$/);
  if(!m) continue;
  const [,face,number,type,raw]=m, id=face+'.'+Number(number);
  if(type==='P0'){
    if(!paragraphs.has(face)) paragraphs.set(face,[]);
    paragraphs.get(face).push(...clean(raw).filter(w=>/^[a-z]+$/.test(w)));
  } else if(accepted.has(id)){
    if(labels.has(id)) throw Error('Duplicate selected locus');
    const tokens=clean(raw);
    labels.set(id,tokens.length===1 && /^[a-z]+$/.test(tokens[0]) ? tokens[0] : null);
  }
}
const similar=(a,b)=>{
  if(a===b) return true;
  const required=Math.max(4,a.length-2,b.length-2);
  return Math.min(a.length,b.length)>=required && a.slice(0,required)===b.slice(0,required);
};
const out=links.map(([id,target])=>{
  const query=labels.get(id), [section,lang]=headers.get(target)||[], n=paragraphs.get(target)?.length;
  if(!query || section!=='H' || !lang || !n) return null;
  let eligible=0, targetE=null, otherE=0, targetS=null, otherS=0;
  for(const [face,ws] of paragraphs){
    const [sec,lev]=headers.get(face)||[];
    if(sec!=='H' || lev!==lang || 4*ws.length<3*n || 4*ws.length>5*n) continue;
    eligible++;
    const exact=ws.includes(query), relaxed=ws.some(w=>similar(query,w));
    if(face===target){targetE=exact;targetS=relaxed;}
    else {otherE+=Number(exact);otherS+=Number(relaxed);}
  }
  return [eligible,targetE,otherE,targetS,otherS];
});
process.stdout.write(JSON.stringify([pin[1],out])+'\n');
