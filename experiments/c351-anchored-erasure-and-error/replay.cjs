'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==3)throw Error('Use pinned MACER_JSON');
const src=fs.readFileSync(process.argv[2]);if(src.length!==127299||crypto.createHash('sha256').update(src).digest('hex')!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong pinned edition');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const names=JSON.parse(src.toString('utf8')).chapters.map(c=>{const n=words(c.name);if(n[0]==='de')n.shift();if(n.length!==1)throw Error('Need one title word');return n[0]});if(names.length!==77)throw Error('Need exact 77 chapters');
const c351=(function masked(names){const abc='abcdefghijklmnopqrstuvwxyz',enc=w=>[...w].map(c=>abc[(5*abc.indexOf(c)+7)%26]).reverse().join(''),code=names.map(enc);
 function gv(ws){const m=new Map();for(const c of new Set(ws.join(''))){const j=ws.map(w=>[...w].filter(ch=>ch===c).length).join(',');(m.get(j)||m.set(j,[]).get(j)).push(c)}return m}
 function sig(ws){return [...gv(ws)].flatMap(([k,a])=>a.map(()=>k)).sort().join('|')}
 const jx=new Map();for(let i=0;i+4<names.length;i++){let k=sig(names.slice(i,i+4));(jx.get(k)||jx.set(k,[]).get(k)).push(i)}
 function across(entries,plain){let common=null;for(const phrase of entries){const A=gv(phrase),B=gv(plain),opts=new Map();for(const [k,aa]of A){const bb=B.get(k);if(!bb||bb.length!==aa.length)throw Error('vector mismatch');if(aa.length===1)opts.set(aa[0],bb[0])}
 if(common===null)common=opts;else for(const [k,v]of common)if(opts.get(k)!==v)common.delete(k)}return common??new Map()}
 function score(map,exp,got,b){const known=[...got].filter(k=>map.has(k)).map(k=>map.get(k)),counts=new Map();for(const c of exp)counts.set(c,(counts.get(c)||0)+1);let overlap=0;for(let c of known)if((counts.get(c)||0)>0){overlap++;counts.set(c,counts.get(c)-1)}if(overlap!==known.length)throw Error('forced mapping erroneous');let full=known.length===got.length;b[0]++;b[1]+=+full;b[2]+=+(known.length>0&&!full);b[3]+=+(known.length===0);b[4]+=+full;b[5]+=known.length;b[6]+=overlap;b[7]+=got.length-known.length}
 const out={queries:45,unique:0,ambiguous:0,none:0,truthMissing:0,totalStartFill:0,uniqueFillHistogram:{},uniqueScore:Array(8).fill(0),oracleScore:Array(8).fill(0)};
 for(let t=32;t<names.length;t++){const i=t-4,p=code.slice(i,t);p[1]='!'+p[1].slice(1);const set=new Map();for(const l of abc){const q=p.slice();q[1]=q[1].replace('!',l);for(const j of jx.get(sig(q))||[]){(set.get(j)||set.set(j,[]).get(j)).push(q);out.totalStartFill++}}
 if(!set.size)out.none++;if(!set.has(i))out.truthMissing++;else score(across(set.get(i),names.slice(i,t)),names[t],code[t],out.oracleScore);
 if(set.size===1){out.unique++;const [j,q]=[...set][0];out.uniqueFillHistogram[q.length]=(out.uniqueFillHistogram[q.length]||0)+1;score(across(q,names.slice(j,j+4)),names[t],code[t],out.uniqueScore)}else if(set.size>1)out.ambiguous++;
 }
 return out}),c352=(function switched(names){const abc='abcdefghijklmnopqrstuvwxyz',enc=w=>[...w].map(c=>abc[(5*abc.indexOf(c)+7)%26]).reverse().join(''),code=names.map(enc);
 function gv(ws){const m=new Map();for(const c of new Set(ws.join(''))){const j=ws.map(w=>[...w].filter(ch=>ch===c).length).join(',');(m.get(j)||m.set(j,[]).get(j)).push(c)}return m}
 function sig(ws){return [...gv(ws)].flatMap(([k,a])=>a.map(()=>k)).sort().join('|')}
 const jx=new Map();for(let i=0;i+4<names.length;i++){let k=sig(names.slice(i,i+4));(jx.get(k)||jx.set(k,[]).get(k)).push(i)}
 function across(entries,plain){let common=null;for(const phrase of entries){const A=gv(phrase),B=gv(plain),opts=new Map();for(const [k,aa]of A){const bb=B.get(k);if(!bb||bb.length!==aa.length)throw Error('vector mismatch');if(aa.length===1)opts.set(aa[0],bb[0])}
 if(common===null)common=opts;else for(const [k,v]of common)if(opts.get(k)!==v)common.delete(k)}return common??new Map()}
 function score(map,exp,got,b){const known=[...got].filter(k=>map.has(k)).map(k=>map.get(k)),counts=new Map();for(const c of exp)counts.set(c,(counts.get(c)||0)+1);let overlap=0;for(let c of known)if((counts.get(c)||0)>0){overlap++;counts.set(c,counts.get(c)-1)}if(overlap!==known.length)throw Error('forced mapping erroneous');let full=known.length===got.length;b[0]++;b[1]+=+full;b[2]+=+(known.length>0&&!full);b[3]+=+(known.length===0);b[4]+=+full;b[5]+=known.length;b[6]+=overlap;b[7]+=got.length-known.length}
 const out={queries:45,strict:[0,0,0,0],inclusive:[0,0,0,0],totalStartRepair:0,uniqueRepairHistogram:{},uniqueScore:Array(8).fill(0),oracleScore:Array(8).fill(0)};const update=(starts,truth,a)=>{a[starts.length===0?2:starts.length===1?0:1]++;a[3]+=+!starts.includes(truth)};
 for(let t=32;t<names.length;t++){const i=t-4,p=code.slice(i,t);p[1]=abc[(abc.indexOf(p[1][0])+1)%26]+p[1].slice(1);const set=new Map(),repairs=new Map();
 const remember=q=>repairs.set(q.map(w=>[...w].sort().join('')).join('|'),q);
 remember(p);for(let k=0;k<4;k++)for(let idx=0;idx<p[k].length;idx++)for(const l of abc)if(l!==p[k][idx]){const q=p.slice();q[k]=p[k].slice(0,idx)+l+p[k].slice(idx+1);remember(q)}
 update(jx.get(sig(p))||[],i,out.strict);for(const q of repairs.values())for(const j of jx.get(sig(q))||[]){(set.get(j)||set.set(j,[]).get(j)).push(q);out.totalStartRepair++}
 update([...set.keys()],i,out.inclusive);if(set.has(i))score(across(set.get(i),names.slice(i,t)),names[t],code[t],out.oracleScore);if(set.size===1){const [j,q]=[...set][0];out.uniqueRepairHistogram[q.length]=(out.uniqueRepairHistogram[q.length]||0)+1;score(across(q,names.slice(j,j+4)),names[t],code[t],out.uniqueScore)}
 }
 return out});console.log(JSON.stringify({c351:c351(names),c352:c352(names)}));
