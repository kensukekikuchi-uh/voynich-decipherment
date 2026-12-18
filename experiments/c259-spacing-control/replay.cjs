#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pure=w=>/^[a-z]+$/.test(w);
const strip=s=>s.replace(/<![^>]*>|<%>|<\$>/g,'');
const tokens=s=>s.split(/[\s.]+/).filter(Boolean);
function runs(s){
  const out=[]; let row=[];
  for(const w of tokens(strip(s).replace(/<[-~]>/g,'.!.'))){
    if(pure(w)) row.push(w);
    else if(row.length){out.push(row);row=[];}
  }
  if(row.length) out.push(row); return out;
}
function hits(row, pair){
  const whole=row.join(''), q=pair.join(''), boundary=new Set([0]); let x=0;
  for(const w of row){x+=w.length;boundary.add(x);}
  const result=[]; let i=-1;
  while((i=whole.indexOf(q,i+1))>=0){
    const mid=i+pair[0].length,end=i+q.length;
    result.push([Number(boundary.has(i)),Number(boundary.has(mid)),Number(boundary.has(end)),
      [...boundary].filter(n=>n>i && n<mid).length,[...boundary].filter(n=>n>mid && n<end).length]);
  } return result;
}
if(process.argv[2]==='--toys'){
  const eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b)) throw Error('toy');};
  eq(hits(['a','b','cd'],['ab','cd']),[[1,1,1,1,0]]);
  eq(hits(['xxabcdyy'],['ab','cd']),[[0,0,0,0,0]]);
  eq(runs('ab.<->cd.x?y.ef'),[['ab'],['cd'],['ef']]);
  eq(hits(['a','a','a'],['a','a']).length,2);
  process.stdout.write('four toys passed\n');return;
}
const file=fs.readFileSync(process.argv[2]), pins={
  bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc:[411671,'ZL'],
  '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5':[342104,'IT'],
  eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2:[343891,'RF']};
const pin=pins[crypto.createHash('sha256').update(file).digest('hex')];
if(!pin||file.length!==pin[0]) throw Error('Unexpected input');
const all=file.toString('utf8').split(/\r?\n/)
  .map(s=>s.match(/^<(f\d+[rv]\d*)\.(\d+),.(Lx|P0)>\s*(.*)$/)).filter(Boolean);
const source=all.filter(r=>r[1]==='f116v'&&r[3]==='Lx');
const pair=source.length===1?tokens(strip(source[0][4])):[];
if(pair.length!==2||!pair.every(pure)){process.stdout.write(JSON.stringify([pin[1],null])+'\n');return;}
const [a,b]=pair, vocab=new Map(), followsB=new Set(), decomposed=new Map();
const byOrder=[pair,[b,a]].map(words=>({words,shapes:new Map(),faces:new Set()}));
for(const r of all){
  if(r[1]==='f116v'||r[3]!=='P0') continue;
  for(const run of runs(r[4])){
    for(const order of byOrder){
      for(const shape of hits(run,order.words)){
        const k=shape.join(',');order.shapes.set(k,(order.shapes.get(k)||0)+1);order.faces.add(r[1]);
      }
    }
    for(let j=0;j<run.length;j++){
      const w=run[j];vocab.set(w,(vocab.get(w)||0)+1);
      if(j+1===run.length) continue;
      if(w===b) followsB.add(run[j+1]);
      const joined=w+run[j+1], d=decomposed.get(joined)||[0,0,0];
      d[0]++;d[1]+=Number(j>0);d[2]+=Number(j>0 && run[j-1]===b);
      decomposed.set(joined,d);
    }
  }
}
const shapes=byOrder.map(o=>[[...o.shapes].sort(([k],[j])=>k.localeCompare(j)),o.faces.size]);
const actual=decomposed.get(a)||[0,0,0], cmp=[...vocab]
  .filter(([w,n])=>w!==a&&w!==b&&w.length===a.length&&n===vocab.get(a)&&!followsB.has(w))
  .map(([w])=>decomposed.get(w)||[0,0,0]);
const H=actual[2], atLeast=xs=>xs.filter(d=>d[2]>=H).length;
const primary=[vocab.get(a),followsB.has(a),cmp.length,cmp.filter(d=>d[2]>0).length,
  cmp.reduce((t,d)=>t+d[2],0),atLeast(cmp),1+atLeast(cmp),1+cmp.length];
const adjusted=[d=>d[0]>=1,d=>d[0]===actual[0],d=>d[0]===actual[0]&&d[1]===actual[1]]
  .map(f=>{const xs=cmp.filter(f);return [xs.length,atLeast(xs)];});
process.stdout.write(JSON.stringify([pin[1],shapes,actual,primary,adjusted])+'\n');
