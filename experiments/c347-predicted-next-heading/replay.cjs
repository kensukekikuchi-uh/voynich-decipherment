'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==3)throw Error('Use pinned MACER_JSON');
const src=fs.readFileSync(process.argv[2]);if(src.length!==127299||crypto.createHash('sha256').update(src).digest('hex')!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong pinned edition');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const names=JSON.parse(src.toString('utf8')).chapters.map(ch=>{const a=words(ch.name);if(a[0]==='de')a.shift();if(a.length!==1)throw Error('chapter metadata has more than one word');return a[0]});if(names.length!==77)throw Error('not 77 indexed titles');
const transfer=(function transfers(names){const abc='abcdefghijklmnopqrstuvwxyz';const enc=w=>[...w].map(c=>abc[(5*abc.indexOf(c)+7)%26]).reverse().join('');const encrypted=names.map(enc);
 function groups(ws){const v={};for(const c of new Set(ws.join(''))){const s=ws.map(w=>[...w].filter(x=>x===c).length).join(',');(v[s]??=[]).push(c)}return v}
 const sig=ws=>Object.entries(groups(ws)).flatMap(([k,vals])=>vals.map(()=>k)).sort().join('|');
 const floor={};
 function measure(q,prefix,target,score){const qa=groups(q),ta=groups(prefix);if(sig(q)!==sig(prefix))throw Error('prefix mismatch');const known=new Map(),ambiguous=new Set();for(const[k,cs]of Object.entries(qa)){if(cs.length===1&&ta[k].length===1)known.set(cs[0],ta[k][0]);else for(const c of cs)ambiguous.add(c)}
 let c=0,a=0,u=0,o=0;const got=new Map(),expected=new Map();for(const x of target.plain)expected.set(x,(expected.get(x)||0)+1);
 for(const x of target.coded){if(known.has(x)){c++;const j=known.get(x);got.set(j,(got.get(j)||0)+1)}else if(ambiguous.has(x))a++;else u++}
 for(const [k,n]of got)o+=Math.min(n,expected.get(k)||0);
 score[0]++;score[1]+=+(a+u===0);score[2]+=+(a+u===0&&o===c);score[3]+=c;score[4]+=o;score[5]+=a;score[6]+=u;score[7]+=+(c>0&&a+u>0)
 }
 for(let k=1;k<=4;k++){const ix=new Map(),n=names.length-k;for(let i=0;i<n;i++){const s=sig(names.slice(i,i+k));let d=ix.get(s);if(!d)ix.set(s,d=[]);d.push(i)}
 const a={startCount:n,uniquePrefix:0,ambiguousPrefix:0,otherPrefixAlternatives:0,fromUnique:Array(8).fill(0),oracle:Array(8).fill(0)};
 for(let i=0;i<n;i++){const q=encrypted.slice(i,i+k),p=ix.get(sig(q));if(!p?.includes(i))throw Error('known prefix absent');a.otherPrefixAlternatives+=p.length-1;
 const held={coded:encrypted[i+k],plain:names[i+k]};measure(q,names.slice(i,i+k),held,a.oracle);if(p.length===1){a.uniquePrefix++;const j=p[0];measure(q,names.slice(j,j+k),held,a.fromUnique)}else a.ambiguousPrefix++}
 floor[k]=a}
 return floor});const lengths=(function sameHeld(names){const abc='abcdefghijklmnopqrstuvwxyz';const enc=w=>[...w].map(c=>abc[(5*abc.indexOf(c)+7)%26]).reverse().join('');const encrypted=names.map(enc);
 function groups(ws){const v={};for(const c of new Set(ws.join(''))){const s=ws.map(w=>[...w].filter(x=>x===c).length).join(',');(v[s]??=[]).push(c)}return v}
 const sig=ws=>Object.entries(groups(ws)).flatMap(([k,vals])=>vals.map(()=>k)).sort().join('|');
 const floor={};
 const hist=new Map();let monotonic=true;function measure(q,prefix,target,score,idx){const qa=groups(q),ta=groups(prefix);if(sig(q)!==sig(prefix))throw Error('prefix mismatch');const known=new Map(),ambiguous=new Set();for(const[k,cs]of Object.entries(qa)){if(cs.length===1&&ta[k].length===1)known.set(cs[0],ta[k][0]);else for(const c of cs)ambiguous.add(c)}
 let c=0,a=0,u=0,o=0;const got=new Map(),expected=new Map();for(const x of target.plain)expected.set(x,(expected.get(x)||0)+1);
 for(const x of target.coded){if(known.has(x)){c++;const j=known.get(x);got.set(j,(got.get(j)||0)+1)}else if(ambiguous.has(x))a++;else u++}
 for(const [k,n]of got)o+=Math.min(n,expected.get(k)||0);
 if(idx!==undefined){if(hist.has(idx)&&hist.get(idx)>c)monotonic=false;hist.set(idx,c);}score[0]++;score[1]+=+(a+u===0);score[2]+=+(a+u===0&&o===c);score[3]+=c;score[4]+=o;score[5]+=a;score[6]+=u;score[7]+=+(c>0&&a+u>0)
 }
 for(const k of [1,2,4,8,16,32]){const ix=new Map(),n=names.length-k;for(let i=0;i<n;i++){const s=sig(names.slice(i,i+k));let d=ix.get(s);if(!d)ix.set(s,d=[]);d.push(i)}
 const a={startCount:n,heldCount:names.length-32,uniquePrefix:0,ambiguousPrefix:0,otherPrefixAlternatives:0,fromUnique:Array(8).fill(0),oracle:Array(8).fill(0)};
 for(let i=32-k;i<n;i++){const q=encrypted.slice(i,i+k),p=ix.get(sig(q));if(!p?.includes(i))throw Error('known prefix absent');a.otherPrefixAlternatives+=p.length-1;
 const held={coded:encrypted[i+k],plain:names[i+k]};measure(q,names.slice(i,i+k),held,a.oracle,i+k);if(p.length===1){a.uniquePrefix++;const j=p[0];measure(q,names.slice(j,j+k),held,a.fromUnique)}else a.ambiguousPrefix++}
 floor[k]=a}
 return {floor,oracleMonotonic:monotonic}});const choose=(function active(names){const abc='abcdefghijklmnopqrstuvwxyz',enc=w=>[...w].map(c=>abc[(5*abc.indexOf(c)+7)%26]).reverse().join(''),cipher=names.map(enc);
 const group=(ws)=>{const m=new Map();for(const c of new Set(ws.join(''))){const s=ws.map(w=>[...w].filter(x=>x===c).length).join(',');const a=m.get(s)||[];a.push(c);m.set(s,a)}return m};
 function info(idx){const g=group(idx.map(i=>names[i]));return [[...g.values()].filter(x=>x.length===1).length,[...g.values()].reduce((s,x)=>s+x.length,0)]}
 function solve(sel,coded,answer){const S=group(sel.map(i=>cipher[i])),T=group(sel.map(i=>names[i])),forced=new Map(),observed=new Set();for(const [s,vals]of S){const tg=T.get(s);if(!tg||tg.length!==vals.length)throw Error('incompatibly paired anchors');for(const x of vals)observed.add(x);if(vals.length===1)forced.set(vals[0],tg[0])}
 let a=[0,0,0],guess='';for(const x of coded){if(forced.has(x)){a[0]++;guess+=forced.get(x)}else if(observed.has(x))a[1]++;else a[2]++}return [+(a[0]===coded.length),+(a[0]===coded.length&&[...guess].sort().join('')===[...answer].sort().join('')),...a]}
 const ans={held:names.length-32,nearest:[0,0,0,0,0],greedy:[0,0,0,0,0],comparison:[0,0,0]};for(let t=32;t<names.length;t++){
  const greedy=[];for(let j=0;j<4;j++){let best=-1,b1=-1,b2=-1;for(let k=t-32;k<t;k++)if(!greedy.includes(k)){const u=info([...greedy,k]);if(u[0]>b1||u[0]===b1&&u[1]>b2){best=k;b1=u[0];b2=u[1]}}greedy.push(best)}
  const b=solve([t-4,t-3,t-2,t-1],cipher[t],names[t]),a=solve(greedy,cipher[t],names[t]);for(let i=0;i<a.length;i++){ans.nearest[i]+=b[i];ans.greedy[i]+=a[i]}ans.comparison[a[2]>b[2]?0:a[2]===b[2]?1:2]++}
 return ans});console.log(JSON.stringify({c347:transfer(names),c348:lengths(names),c349:choose(names)}));
