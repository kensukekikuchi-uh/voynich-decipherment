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
const parse = text => {
  const meta = new Map(), seen = new Set(), clean = new Map(), marked = [];
  for (const line of text.split(/\r?\n/)) {
    const header = line.match(/^<(f\d+[rv]\d*)>\s/);
    if (header) {
      const q = line.match(/\$Q=([A-Z])(?=[ >])/);
      if (q) meta.set(header[1],q[1]);
      continue;
    }
    const row = line.match(/^<(f\d+[rv]\d*)\.(\d+),\+P0>\s*(.*)$/);
    if (!row || !meta.has(row[1])) continue;
    const f=row[1], k=Number(row[2]), q=meta.get(f), key=f+':'+k;
    if(seen.has(key)) throw Error('Duplicate locus'); seen.add(key);
    const seg=row[3].replace(/<![^>]*>/g,'').trim().split('<->');
    if(seg.some(t=>!/^[a-z]+(?:\.[a-z]+)*$/.test(t))) continue;
    const words=seg.flatMap(t=>t.split('.')), n=words.length;
    const r={f,k,q,p:q.charCodeAt(0)%2,words,n,L:seg[0].split('.').length};
    if(seg.length===1) clean.set(key,r);
    if(seg.length===2 && r.L>=2 && n-r.L>=3) marked.push(r);
  }
  return {clean,marked};
};
const audit = (text) => {
  const {clean,marked}=parse(text), plain=[...clean.values()];
  const sum=xs=>xs.reduce((a,b)=>a+b,0);
  const signs=xs=>[1,-1,0].map(s=>xs.filter(x=>Math.sign(x)===s).length);
  const avg=xs=>xs.length?sum(xs)/xs.length:null;
  const round=x=>x===null?null:Number(x.toFixed(9));
  const ordinal=[];
  for(const g of [1,2,3]){
    const counts=[0,1,2].map(()=>({N:0,W:0,R:0,P:0,F:new Set(),Q:new Set()}));
    for(const d of plain){
      const u=clean.get(d.f+':'+(d.k-g));
      if(!u || Array.from({length:g-1},(_,j)=>d.k-j-1).some(k=>!clean.has(d.f+':'+k))) continue;
      const delta=u.n-d.n;
      if(Math.min(d.n,u.n)<5 || !delta || Math.abs(delta)>3) continue;
      const hits=[];
      for(let i=1;i<d.n-1;i++){
        const j=i+delta;
        if(i>=u.n-1 || j<1 || j>=u.n-1 || u.words[i]===u.words[j]) continue;
        hits.push([u.words[i]===d.words[i],u.words[j]===d.words[i]]);
      }
      if(!hits.length) continue;
      for(const a of [counts[0],counts[d.p?1:2]]){
        a.N+=hits.length; a.P++; a.F.add(d.f); a.Q.add(d.q);
        for(const [h1,h2] of hits){a.W+=Number(h1);a.R+=Number(h2);}
      }
    }
    ordinal.push(counts.map(a=>[a.N,a.W,a.R,a.P,a.F.size,a.Q.size]));
  }
  const ordinary=plain.filter(r=>r.n>=4), onset=[];
  for(const trainParity of [1,0]){
    const S=Array(26).fill(1), I=Array(26).fill(1), ix=w=>w.charCodeAt(0)-97;
    const train=ordinary.filter(r=>r.p===trainParity);
    for(const {words} of train){
      S[ix(words[0])]++; for(const w of words.slice(1,-1)) I[ix(w)]++;
    }
    const w=S.map((s,k)=>Math.log2((s/sum(S))/(I[k]/sum(I))));
    const contrast=(r,L)=>w[ix(r.words[L])]-w[ix(r.words[L+1])];
    const test=marked.filter(r=>r.p!==trainParity);
    const aggregate=(recs,field)=>{
      const byQ=new Map();
      for(const r of recs) byQ.set(r.q,(byQ.get(r.q)||0)+r[field]);
      return signs([...byQ.values()]);
    };
    const measured=test.map(r=>({...r,d:contrast(r,r.L)}));
    const ds=measured.map(r=>r.d),raw=[train.length,sum(I)-26,ds.length,new Set(test.map(r=>r.f)).size,
      round(avg(ds)),signs(ds),aggregate(measured,'d')];
    const placebos=['q','f'].map(key=>{
      const records=[],used=new Set(); let pairs=0;
      for(const r of measured){
        const candidates=ordinary.filter(b=>b[key]===r[key] && b.n===r.n);
        if(!candidates.length) continue;
        const baseline=avg(candidates.map(b=>contrast(b,r.L)));
        candidates.forEach(b=>used.add(b)); pairs+=candidates.length;
        records.push({q:r.q,d:r.d,b:baseline,e:r.d-baseline});
      }
      const means=['d','b','e'].map(k=>round(avg(records.map(r=>r[k]))));
      return [records.length,pairs,used.size,...means,aggregate(records,'e')];
    });
    onset.push({raw,placebos});
  }
  return {cleanRows:clean.size,ordinal,onset};
};
process.stdout.write(JSON.stringify([pin[1],audit(file.toString('utf8'))])+'\n');
