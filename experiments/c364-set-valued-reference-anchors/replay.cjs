'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==3)throw Error('Use original pinned Macer JSON');
const data=fs.readFileSync(process.argv[2]);if(data.length!==127299||crypto.createHash('sha256').update(data).digest('hex')!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong pinned source bytes');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const names=JSON.parse(data.toString('utf8')).chapters.map(c=>{let n=words(c.name);if(n[0]==='de')n.shift();if(n.length!==1)throw Error('Expected single named headings');return n[0]});if(names.length!==77)throw Error('Expected 77 chapter names');
const c354=(function bags(names){
 const abc='abcdefghijklmnopqrstuvwxyz', encode=w=>[...w].map(c=>abc[(5*abc.indexOf(c)+7)%26]).reverse().join(''),cipher=names.map(encode);
 function vectors(ws){let a=new Map();for(const c of abc){const v=ws.map(w=>[...w].filter(x=>x===c).length).join(',');(a.get(v)||a.set(v,[]).get(v)).push(c)}return a}
 const sig=ws=>[...vectors(ws)].map(([v,l])=>v+':'+l.length).sort().join('|');
 function decode(q,ref,encoded,actual){const a=vectors(q),b=vectors(ref),known=new Map(),counts={};for(const c of encoded)counts[c]=(counts[c]||0)+1;let previous=0,forced=0;
 for(const [s,cs]of a){const bs=b.get(s);if(bs?.length!==cs.length)throw Error('inconsistent prefix');let f=Math.min(...cs.map(c=>counts[c]||0));for(const c of bs)known.set(c,f);forced+=f*bs.length;
 if(cs.length===1&&!s.split(',').every(k=>+k===0))previous+=counts[cs[0]]||0
 }for(const [c,n]of known)if(n>[...actual].filter(x=>x===c).length)throw Error('guaranteed count exceeds actual');
 return [+(previous===encoded.length),+(forced===encoded.length),forced,+(previous<encoded.length&&forced===encoded.length)]}
 const out={};const hist=new Map();let mono=true;
 for(const k of [1,2,4,8,16,32]){const ix=new Map();for(let i=0;i+k<names.length;i++){const s=sig(names.slice(i,i+k));(ix.get(s)||ix.set(s,[]).get(s)).push(i)}
 const z={queries:0,unique:[0,0,0,0,0],oracle:[0,0,0,0,0]};
 const add=(a,b)=>{a[0]++;for(let i=0;i<4;i++)a[i+1]+=b[i]};
 for(let t=32;t<names.length;t++){const i=t-k,p=cipher.slice(i,t);const rows=ix.get(sig(p))||[];if(!rows.includes(i))throw Error('intended index absent');z.queries++;const o=decode(p,names.slice(i,t),cipher[t],names[t]);if(hist.has(t)&&hist.get(t)>o[2])mono=false;hist.set(t,o[2]);add(z.oracle,o);if(rows.length===1)add(z.unique,decode(p,names.slice(rows[0],rows[0]+k),cipher[t],names[t]))}
 out[k]=z}
 return {out,oracleMonotonic:mono}});const masked=(function masked(names){const abc='abcdefghijklmnopqrstuvwxyz',enc=w=>[...w].map(c=>abc[(5*abc.indexOf(c)+7)%26]).reverse().join(''),code=names.map(enc);
 function gv(ws){const m=new Map();for(const c of new Set(ws.join(''))){const j=ws.map(w=>[...w].filter(ch=>ch===c).length).join(',');(m.get(j)||m.set(j,[]).get(j)).push(c)}return m}
 function sig(ws){return [...gv(ws)].flatMap(([k,a])=>a.map(()=>k)).sort().join('|')}
 const jx=new Map();for(let i=0;i+4<names.length;i++){let k=sig(names.slice(i,i+4));(jx.get(k)||jx.set(k,[]).get(k)).push(i)}
 function across(entries,plain){let common=null;for(const phrase of entries){const A=gv(phrase),B=gv(plain),opts=new Map();for(const [k,aa]of A){const bb=B.get(k);if(!bb||bb.length!==aa.length)throw Error('vector mismatch');if(aa.length===1)opts.set(aa[0],bb[0])}
 if(common===null)common=opts;else for(const [k,v]of common)if(opts.get(k)!==v)common.delete(k)}return common??new Map()}
 function score(repairs,plain,exp,got,b){const map=across(repairs,plain);const count=new Map();for(const c of got)count.set(c,(count.get(c)||0)+1);const rs=repairs.map(r=>{const R=gv(r),P=gv(plain);const seenR=new Set(r.join('')),seenP=new Set(plain.join(''));R.set('zero',[...abc].filter(x=>!seenR.has(x)));P.set('zero',[...abc].filter(x=>!seenP.has(x)));const v=new Map();for(const[k,a]of R){if(a.length===0)continue;const z=Math.min(...a.map(x=>count.get(x)||0));for(const y of P.get(k)||[])v.set(y,z)}return v});const guaranteed=[...abc].reduce((a,c)=>{const z=Math.min(...rs.map(r=>r.get(c)||0));if(z>[...exp].filter(x=>x===c).length)throw Error('overreported guaranteed bag');return a+z},0);b[8]=(b[8]||0)+guaranteed;b[9]=(b[9]||0)+Number(guaranteed===got.length);const known=[...got].filter(k=>map.has(k)).map(k=>map.get(k)),counts=new Map();for(const c of exp)counts.set(c,(counts.get(c)||0)+1);let overlap=0;for(let c of known)if((counts.get(c)||0)>0){overlap++;counts.set(c,counts.get(c)-1)}if(overlap!==known.length)throw Error('forced mapping erroneous');let full=known.length===got.length;b[0]++;b[1]+=+full;b[2]+=+(known.length>0&&!full);b[3]+=+(known.length===0);b[4]+=+full;b[5]+=known.length;b[6]+=overlap;b[7]+=got.length-known.length}
 const out={queries:45,unique:0,ambiguous:0,none:0,truthMissing:0,totalStartFill:0,uniqueFillHistogram:{},uniqueScore:Array(8).fill(0),oracleScore:Array(8).fill(0)};
 for(let t=32;t<names.length;t++){const i=t-4,p=code.slice(i,t);p[1]='!'+p[1].slice(1);const set=new Map();for(const l of abc){const q=p.slice();q[1]=q[1].replace('!',l);for(const j of jx.get(sig(q))||[]){(set.get(j)||set.set(j,[]).get(j)).push(q);out.totalStartFill++}}
 if(!set.size)out.none++;if(!set.has(i))out.truthMissing++;else score(set.get(i),names.slice(i,t),names[t],code[t],out.oracleScore);
 if(set.size===1){out.unique++;const [j,q]=[...set][0];out.uniqueFillHistogram[q.length]=(out.uniqueFillHistogram[q.length]||0)+1;score(q,names.slice(j,j+4),names[t],code[t],out.uniqueScore)}else if(set.size>1)out.ambiguous++;
 }
 return out});const unmarked=(function switched(names){const abc='abcdefghijklmnopqrstuvwxyz',enc=w=>[...w].map(c=>abc[(5*abc.indexOf(c)+7)%26]).reverse().join(''),code=names.map(enc);
 function gv(ws){const m=new Map();for(const c of new Set(ws.join(''))){const j=ws.map(w=>[...w].filter(ch=>ch===c).length).join(',');(m.get(j)||m.set(j,[]).get(j)).push(c)}return m}
 function sig(ws){return [...gv(ws)].flatMap(([k,a])=>a.map(()=>k)).sort().join('|')}
 const jx=new Map();for(let i=0;i+4<names.length;i++){let k=sig(names.slice(i,i+4));(jx.get(k)||jx.set(k,[]).get(k)).push(i)}
 function across(entries,plain){let common=null;for(const phrase of entries){const A=gv(phrase),B=gv(plain),opts=new Map();for(const [k,aa]of A){const bb=B.get(k);if(!bb||bb.length!==aa.length)throw Error('vector mismatch');if(aa.length===1)opts.set(aa[0],bb[0])}
 if(common===null)common=opts;else for(const [k,v]of common)if(opts.get(k)!==v)common.delete(k)}return common??new Map()}
 function score(repairs,plain,exp,got,b){const map=across(repairs,plain);const count=new Map();for(const c of got)count.set(c,(count.get(c)||0)+1);const rs=repairs.map(r=>{const R=gv(r),P=gv(plain);const seenR=new Set(r.join('')),seenP=new Set(plain.join(''));R.set('zero',[...abc].filter(x=>!seenR.has(x)));P.set('zero',[...abc].filter(x=>!seenP.has(x)));const v=new Map();for(const[k,a]of R){if(a.length===0)continue;const z=Math.min(...a.map(x=>count.get(x)||0));for(const y of P.get(k)||[])v.set(y,z)}return v});const guaranteed=[...abc].reduce((a,c)=>{const z=Math.min(...rs.map(r=>r.get(c)||0));if(z>[...exp].filter(x=>x===c).length)throw Error('overreported guaranteed bag');return a+z},0);b[8]=(b[8]||0)+guaranteed;b[9]=(b[9]||0)+Number(guaranteed===got.length);const known=[...got].filter(k=>map.has(k)).map(k=>map.get(k)),counts=new Map();for(const c of exp)counts.set(c,(counts.get(c)||0)+1);let overlap=0;for(let c of known)if((counts.get(c)||0)>0){overlap++;counts.set(c,counts.get(c)-1)}if(overlap!==known.length)throw Error('forced mapping erroneous');let full=known.length===got.length;b[0]++;b[1]+=+full;b[2]+=+(known.length>0&&!full);b[3]+=+(known.length===0);b[4]+=+full;b[5]+=known.length;b[6]+=overlap;b[7]+=got.length-known.length}
 const out={queries:45,strict:[0,0,0,0],inclusive:[0,0,0,0],totalStartRepair:0,uniqueRepairHistogram:{},uniqueScore:Array(8).fill(0),oracleScore:Array(8).fill(0)};const update=(starts,truth,a)=>{a[starts.length===0?2:starts.length===1?0:1]++;a[3]+=+!starts.includes(truth)};
 for(let t=32;t<names.length;t++){const i=t-4,p=code.slice(i,t);p[1]=abc[(abc.indexOf(p[1][0])+1)%26]+p[1].slice(1);const set=new Map(),repairs=new Map();
 const remember=q=>repairs.set(q.map(w=>[...w].sort().join('')).join('|'),q);
 remember(p);for(let k=0;k<4;k++)for(let idx=0;idx<p[k].length;idx++)for(const l of abc)if(l!==p[k][idx]){const q=p.slice();q[k]=p[k].slice(0,idx)+l+p[k].slice(idx+1);remember(q)}
 update(jx.get(sig(p))||[],i,out.strict);for(const q of repairs.values())for(const j of jx.get(sig(q))||[]){(set.get(j)||set.set(j,[]).get(j)).push(q);out.totalStartRepair++}
 update([...set.keys()],i,out.inclusive);if(set.has(i))score(set.get(i),names.slice(i,t),names[t],code[t],out.oracleScore);if(set.size===1){const [j,q]=[...set][0];out.uniqueRepairHistogram[q.length]=(out.uniqueRepairHistogram[q.length]||0)+1;score(q,names.slice(j,j+4),names[t],code[t],out.uniqueScore)}
 }
 return out});const c364=(function candidates(names){
 const abc='abcdefghijklmnopqrstuvwxyz',encode=w=>[...w].map(c=>abc[(5*abc.indexOf(c)+7)%26]).reverse().join(''),cipher=names.map(encode);
 function profile(w){const m={};for(const c of w)m[c]=(m[c]||0)+1;return Object.values(m).sort((x,y)=>x-y).join(',')}
 const pool=names.slice(0,32);function options(n){const seen=new Set([n]),sx=[n];for(const v of pool)if(!seen.has(v)&&profile(v)===profile(n)){seen.add(v);sx.push(v);if(sx.length===3)break;}return sx}
 function vectors(ws){let a=new Map();for(const c of abc){const v=ws.map(w=>[...w].filter(x=>x===c).length).join(',');(a.get(v)||a.set(v,[]).get(v)).push(c)}return a}
 const norm=m=>[...m].map(([v,cs])=>v+':'+cs.length).sort().join('|');
 function infer(qg,refs,w,plaintext){const count={};for(const c of w)count[c]=(count[c]||0)+1;let result=Object.fromEntries([...abc].map(c=>[c,Infinity]));for(const r of refs)for(const[k,cs]of qg){const h=Math.min(...cs.map(c=>count[c]||0)),p=r.get(k);if(p?.length!==cs.length)throw Error('ref mismatch');for(const c of p)result[c]=Math.min(result[c],h)}
 let total=0;for(const[c,n]of Object.entries(result)){if(n>[...plaintext].filter(x=>x===c).length)throw Error('incorrect lower bound');total+=n}return [Number(total===w.length),total]}
 const z={all:{clueOptions:[0,0,0],queries:0,cartesian:0,possible:0,unique:0,full:0,guaranteed:0,oracleFull:0,oracleGuaranteed:0},allAmbiguous:{clueOptions:[0,0,0],queries:0,cartesian:0,possible:0,unique:0,full:0,guaranteed:0,oracleFull:0,oracleGuaranteed:0}};
 for(let t=32;t<names.length;t++){const truep=names.slice(t-4,t),opts=truep.map(options),q=vectors(cipher.slice(t-4,t)),sig=norm(q),fit=[],cand=[0,0,0];for(const a of opts)cand[a.length-1]++;
 const refs=[];function pick(arr){const n=arr.length;if(n===4){const a=vectors(arr);if(norm(a)===sig)refs.push(a);return}for(const n of opts[arr.length])pick(arr.concat(n))}
 pick([]);if(norm(vectors(truep))!==sig||!refs.length)throw Error('true reference lost');
 const [full,guaranteed]=infer(q,refs,cipher[t],names[t]),[oracle,oGuarantee]=infer(q,[vectors(truep)],cipher[t],names[t]);const append=[z.all];if(cand[0]===0)append.push(z.allAmbiguous);
 for(const a of append){a.queries++;for(let i=0;i<3;i++)a.clueOptions[i]+=cand[i];a.cartesian+=opts.reduce((s,u)=>s*u.length,1);a.possible+=refs.length;a.unique+=+(refs.length===1);a.full+=full;a.guaranteed+=guaranteed;a.oracleFull+=oracle;a.oracleGuaranteed+=oGuarantee}
 }
 return z});const c365=(function candidates(names){
 const abc='abcdefghijklmnopqrstuvwxyz',encode=w=>[...w].map(c=>abc[(5*abc.indexOf(c)+7)%26]).reverse().join(''),cipher=names.map(encode);
 function profile(w){const m={};for(const c of w)m[c]=(m[c]||0)+1;return Object.values(m).sort((x,y)=>x-y).join(',')}
 const pool=names.slice(0,32);function options(n){const seen=new Set([n]),sx=[n];for(const v of pool)if(!seen.has(v)&&profile(v)===profile(n)){seen.add(v);sx.push(v);if(sx.length===3)break;}return sx}
 function vectors(ws){let a=new Map();for(const c of abc){const v=ws.map(w=>[...w].filter(x=>x===c).length).join(',');(a.get(v)||a.set(v,[]).get(v)).push(c)}return a}
 const norm=m=>[...m].map(([v,cs])=>v+':'+cs.length).sort().join('|');
 function infer(qg,refs,w,plaintext){const count={};for(const c of w)count[c]=(count[c]||0)+1;let result=Object.fromEntries([...abc].map(c=>[c,Infinity]));for(const r of refs)for(const[k,cs]of qg){const h=Math.min(...cs.map(c=>count[c]||0)),p=r.get(k);if(p?.length!==cs.length)throw Error('ref mismatch');for(const c of p)result[c]=Math.min(result[c],h)}
 let total=0;for(const[c,n]of Object.entries(result)){if(n>[...plaintext].filter(x=>x===c).length)throw Error('incorrect lower bound');total+=n}return [Number(total===w.length),total]}
 const s={all:{queries:0,tests:[0,0,0,0,0],anyAccepted:0},allAmbiguity:{queries:0,tests:[0,0,0,0,0],anyAccepted:0}};for(let t=32;t<names.length;t++){const p=names.slice(t-4,t),opts=p.map(options),q=vectors(cipher.slice(t-4,t)),sg=norm(q);let a=[s.all];if(opts.every(x=>x.length>1))a.push(s.allAmbiguity);let positives=0;for(const z of a)z.queries++;
 for(let j=0;j<4;j++){if(opts[j].length<=1)continue;const shapes=opts.map((o,k)=>j===k?o.slice(1):o);let valid=0;function walk(xs){if(xs.length===4){valid+=+(norm(vectors(xs))===sg);return}for(const w of shapes[xs.length])walk(xs.concat(w))}walk([]);for(const z of a){z.tests[0]++;z.tests[valid===0?1:valid===1?2:3]++;z.tests[4]+=valid}positives+=+(valid>0)}
 for(const z of a)z.anyAccepted+=+(positives>0);
 }return s});console.log(JSON.stringify({c354:c354(names),c363:{masked:masked(names),unmarked:unmarked(names)},c364:c364(names),c365:c365(names)}));
