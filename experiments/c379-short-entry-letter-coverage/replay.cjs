'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==4)throw Error('Use fixed F75R MACER_JSON');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const lines=fs.readFileSync(process.argv[2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
function canonical(lines){let rows=[],owner=false;for(const l of lines){if(/^\s*$/.test(l)||l.startsWith('#')){owner=false;continue}if(l.startsWith('<')){owner=false;const m=l.match(/^(<f75r\.([PL])\.\d+;[HV]>)(.*)$/);if(!m)continue;rows.push([m[1],m[3].trim()]);owner=m[2]==='P'}else if(owner)rows.push(['+',l.trim()])}return JSON.stringify(rows)+'\n'}



if(lines.length!==385||sha(canonical(lines))!=='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d')throw Error('wrong historic page canonical records');const raw=fs.readFileSync(process.argv[3]);if(raw.length!==127299||sha(raw)!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong edition bytes');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const rows=JSON.parse(raw.toString('utf8')).chapters.map(ch=>{let n=words(ch.name);if(n[0]==='de')n.shift();if(n.length!==1)throw Error('not one name');return {name:n[0],body:words(ch.text.split('About this digital edition')[0]).slice(1)}});if(rows.length!==77||rows.reduce((a,x)=>a+x.body.length,0)!==13901)throw Error('edition schema');
const c379=(function lRepeat(lines){
 if(lines.length!==385)throw Error('fixed source lines');
 const wits={H:{P:new Map(),L:new Map()},V:{P:new Map(),L:new Map()}};
 function pwords(v){let s='',d=0;for(let c of v){if(c==='{'){if(!d)s+='#';d++}else if(c==='}'){if(!d)return [];d--}else if(!d)s+=c}return d?[]:s.split('.').slice(1,-1).map(x=>/^[a-z!]+$/.test(x)&&/[a-z]/.test(x)?x.replace(/!/g,''):null)}
 function lwords(v){const s=v.replace(/\{[^{}]*\}/g,'').trim();return /^[a-z]+(?:\.[a-z]+)*=$/.test(s)?s.slice(0,-1).split('.'):null}
 let owner=null;for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){owner=null;continue}if(l.startsWith('<')){owner=null;const m=l.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const a=wits[m[3]][m[1]],id=+m[2];if(a.has(id))throw Error('dup');if(m[1]==='L')a.set(id,lwords(m[4]));else{owner=[pwords(m[4])];a.set(id,owner)}}else if(owner)owner.push(pwords(l))}
 for(const w of Object.values(wits))if(w.P.size!==46||w.L.size!==7)throw Error('numbered entries');
 const P=new Map(),L=[];for(const[n,fs]of wits.H.P){const group=f=>new Set((f||[]).flat().filter(Boolean));const h=group(fs),v=group(wits.V.P.get(n));P.set(n,[...h].filter(s=>v.has(s)));}for(const[n,h]of wits.H.L){const v=wits.V.L.get(n);if(h&&v&&h.join('.')===v.join('.'))L.push(h)}
 const update=(x,w,known,k)=>{x[0]++;let n=0,not=0;for(let i=0;i+k<=w.length;i++){n++;not+=+!known.has(w.slice(i,i+k))}x[1]+=n;x[2]+=+(not>0);x[3]+=not};
 const o={commonLabels:L.length,one:{L:[],ordinary:[]},multi:{L:[],ordinary:[]}};for(const n of [1,2,3]){const all=new Set(),lc=new Map();
 for(const[i,ws]of P){const here=new Set();for(const w of ws)for(let j=0;j+n<=w.length;j++){const p=w.slice(j,j+n);all.add(p);here.add(p)}lc.set(i,here)}
 const excluding=new Map();for(const i of lc.keys()){const r=new Set();for(const[j,a]of lc)if(i!==j)for(const z of a)r.add(z);excluding.set(i,r)}
 for(const[q,tar]of Object.entries(o)){if(q==='commonLabels')continue;const k=[0,0,0,0],b=[0,0,0,0];for(const label of L.filter(x=>(x.length===1)===(q==='one')))for(const w of label){update(k,w,all,n);for(const [i,ws]of P)for(const t of ws)if(t.length===w.length)update(b,t,excluding.get(i),n)}tar.L.push(k);tar.ordinary.push(b)}
 }return o}),c380=(function lRepeat(lines){
 if(lines.length!==385)throw Error('fixed source lines');
 const wits={H:{P:new Map(),L:new Map()},V:{P:new Map(),L:new Map()}};
 function pwords(v){let s='',d=0;for(let c of v){if(c==='{'){if(!d)s+='#';d++}else if(c==='}'){if(!d)return [];d--}else if(!d)s+=c}return d?[]:s.split('.').slice(1,-1).map(x=>/^[a-z!]+$/.test(x)&&/[a-z]/.test(x)?x.replace(/!/g,''):null)}
 function lwords(v){const s=v.replace(/\{[^{}]*\}/g,'').trim();return /^[a-z]+(?:\.[a-z]+)*=$/.test(s)?s.slice(0,-1).split('.'):null}
 let owner=null;for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){owner=null;continue}if(l.startsWith('<')){owner=null;const m=l.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const a=wits[m[3]][m[1]],id=+m[2];if(a.has(id))throw Error('dup');if(m[1]==='L')a.set(id,lwords(m[4]));else{owner=[pwords(m[4])];a.set(id,owner)}}else if(owner)owner.push(pwords(l))}
 for(const w of Object.values(wits))if(w.P.size!==46||w.L.size!==7)throw Error('numbered entries');
 const P=new Map(),L=[];for(const[n,fs]of wits.H.P){const group=f=>new Set((f||[]).flat().filter(Boolean));const h=group(fs),v=group(wits.V.P.get(n));P.set(n,[...h].filter(s=>v.has(s)));}for(const[n,h]of wits.H.L){const v=wits.V.L.get(n);if(h&&v&&h.join('.')===v.join('.'))L.push(h)}
 function level(s,k,z){if(k>s.length)return null;for(let i=0;i+k<=s.length;i++)if(!z.has(s.slice(i,i+k)))return false;return true}const ngrams=[2,3].map(n=>new Set([...P.values()].flat().flatMap(w=>Array.from({length:Math.max(0,w.length-n+1)},(_,i)=>w.slice(i,i+n)))));
 const out={one:{bigram:[0,0,0,0,0],trigram:[0,0,0,0,0],joint:[0,0,0,0,0]},multi:{bigram:[0,0,0,0,0],trigram:[0,0,0,0,0],joint:[0,0,0,0,0]}};
 function instr(w,next){let f={};for(const c of w)f[c]=(f[c]||0)+1;function perm(p){if(p.length===w.length){next(p);return}for(const k of Object.keys(f))if(f[k]){f[k]--;perm(p+k);f[k]++}}perm('')}
 for(const j of L){const o=out[j.length===1?'one':'multi'];for(const w of j){if(w.length>8)throw Error('outside pre-specified 8 character limit');const a=w.length>=2&&level(w,2,ngrams[0]),b=w.length>=3&&level(w,3,ngrams[1]);let n=0,e=0,g=0,h=0;instr(w,k=>{n++;const u=level(k,2,ngrams[0]),v=level(k,3,ngrams[1]);e+=+!!u;g+=+!!v;h+=+(!!u&&!!v)});
 for(const [p,min,actual,passed]of [['bigram',2,a,e],['trigram',3,b,g],['joint',3,a&&b,h]])if(w.length>=min){const z=o[p];z[0]++;z[1]+=+!!actual;z[2]+=+(passed>0);z[3]+=n;z[4]+=passed}
 }}return out}),c381=(function lRepeat(lines){
 if(lines.length!==385)throw Error('fixed source lines');
 const wits={H:{P:new Map(),L:new Map()},V:{P:new Map(),L:new Map()}};
 function pwords(v){let s='',d=0;for(let c of v){if(c==='{'){if(!d)s+='#';d++}else if(c==='}'){if(!d)return [];d--}else if(!d)s+=c}return d?[]:s.split('.').slice(1,-1).map(x=>/^[a-z!]+$/.test(x)&&/[a-z]/.test(x)?x.replace(/!/g,''):null)}
 function lwords(v){const s=v.replace(/\{[^{}]*\}/g,'').trim();return /^[a-z]+(?:\.[a-z]+)*=$/.test(s)?s.slice(0,-1).split('.'):null}
 let owner=null;for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){owner=null;continue}if(l.startsWith('<')){owner=null;const m=l.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const a=wits[m[3]][m[1]],id=+m[2];if(a.has(id))throw Error('dup');if(m[1]==='L')a.set(id,lwords(m[4]));else{owner=[pwords(m[4])];a.set(id,owner)}}else if(owner)owner.push(pwords(l))}
 for(const w of Object.values(wits))if(w.P.size!==46||w.L.size!==7)throw Error('numbered entries');
 const P=new Map(),L=[];for(const[n,fs]of wits.H.P){const group=f=>new Set((f||[]).flat().filter(Boolean));const h=group(fs),v=group(wits.V.P.get(n));P.set(n,[...h].filter(s=>v.has(s)));}for(const[n,h]of wits.H.L){const v=wits.V.L.get(n);if(h&&v&&h.join('.')===v.join('.'))L.push(h)}
 const whole={H:new Set([...wits.H.P.values()].flat(2).filter(Boolean)),V:new Set([...wits.V.P.values()].flat(2).filter(Boolean)),joint:new Set([...P.values()].flat())};whole.union=new Set([...whole.H,...whole.V]);const ans={};for(const [k,T]of Object.entries(whole)){const rec={types:T.size,one:[],multi:[]};ans[k]=rec;for(let n=1;n<=3;n++){const known=new Set([...T].flatMap(w=>Array.from({length:Math.max(0,w.length-n+1)},(_,i)=>w.slice(i,i+n))));for(const mode of ['one','multi']){let a=[0,0,0,0];for(const l of L)if((l.length===1)===(mode==='one'))for(const w of l){a[0]++;let no=0;for(let i=0;i+n<=w.length;i++){a[1]++;no+=+!known.has(w.slice(i,i+n))}a[2]+=+(no>0);a[3]+=no}rec[mode].push(a)}}}return ans}),c382=(function lRepeat(lines){
 if(lines.length!==385)throw Error('fixed source lines');
 const chunk={H:new Set(),V:new Set()};const wits={H:{P:new Map(),L:new Map()},V:{P:new Map(),L:new Map()}};
 function pwords(v,w){let s='',d=0;for(let c of v){if(c==='{'){if(!d)s+='#';d++}else if(c==='}'){if(!d)return [];d--}else if(!d)s+=c}if(d)return [];for(const t of s.match(/[a-z!]+/g)||[])if(/[a-z]/.test(t))chunk[w].add(t.replace(/!/g,''));return s.split('.').slice(1,-1).map(x=>/^[a-z!]+$/.test(x)&&/[a-z]/.test(x)?x.replace(/!/g,''):null)}
 function lwords(v){const s=v.replace(/\{[^{}]*\}/g,'').trim();return /^[a-z]+(?:\.[a-z]+)*=$/.test(s)?s.slice(0,-1).split('.'):null}
 let owner=null,code=null;for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){owner=null;continue}if(l.startsWith('<')){owner=null;const m=l.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const a=wits[m[3]][m[1]],id=+m[2];if(a.has(id))throw Error('dup');if(m[1]==='L')a.set(id,lwords(m[4]));else{code=m[3];owner=[pwords(m[4],code)];a.set(id,owner)}}else if(owner)owner.push(pwords(l,code))}
 for(const w of Object.values(wits))if(w.P.size!==46||w.L.size!==7)throw Error('numbered entries');
 const P=new Map(),L=[];for(const[n,fs]of wits.H.P){const group=f=>new Set((f||[]).flat().filter(Boolean));const h=group(fs),v=group(wits.V.P.get(n));P.set(n,[...h].filter(s=>v.has(s)));}for(const[n,h]of wits.H.L){const v=wits.V.L.get(n);if(h&&v&&h.join('.')===v.join('.'))L.push(h)}
 for(const w of ['H','V'])for(const k of [...wits[w].P.values()].flat(2).filter(Boolean))if(!chunk[w].has(k))throw Error('strict words missing from supersets');const whole={H:chunk.H,V:chunk.V,union:new Set([...chunk.H,...chunk.V])};const ans={};for(const [k,T]of Object.entries(whole)){const rec={types:T.size,one:[],multi:[]};ans[k]=rec;for(let n=1;n<=3;n++){const known=new Set([...T].flatMap(w=>Array.from({length:Math.max(0,w.length-n+1)},(_,i)=>w.slice(i,i+n))));for(const mode of ['one','multi']){let a=[0,0,0,0];for(const l of L)if((l.length===1)===(mode==='one'))for(const w of l){a[0]++;let no=0;for(let i=0;i+n<=w.length;i++){a[1]++;no+=+!known.has(w.slice(i,i+n))}a[2]+=+(no>0);a[3]+=no}rec[mode].push(a)}}}return ans}),c383=(function novelty(rows){let o={exactFound:0,exactMissing:0,found:{own:[],other:[]},missing:{own:[],other:[]}};
 for(const {name,body} of rows){if(body.includes(name))o.exactFound++;else o.exactMissing++}
 const g=(w,n)=>Array.from({length:Math.max(0,w.length-n+1)},(_,i)=>w.slice(i,i+n));for(let n=1;n<=3;n++){const sets=rows.map(r=>new Set(r.body.flatMap(s=>g(s,n)))),counts=new Map();for(const p of sets)for(const x of p)counts.set(x,(counts.get(x)||0)+1);
 const sums={found:{own:[0,0,0,0],other:[0,0,0,0]},missing:{own:[0,0,0,0],other:[0,0,0,0]}};
 for(const[i,r]of rows.entries()){let a=sums[r.body.includes(r.name)?'found':'missing'],parts=g(r.name,n);for(const k of ['own','other']){let d=a[k],f=parts.filter(p=>k==='own'?!sets[i].has(p):(counts.get(p)||0)-Number(sets[i].has(p))<=0).length;d[0]++;d[1]+=parts.length;d[2]+=+(f>0);d[3]+=f}}
 for(const k of ['found','missing'])for(const z of ['own','other'])o[k][z].push(sums[k][z])}
 return o});console.log(JSON.stringify({c379:c379(lines),c380:c380(lines),c381:c381(lines),c382:c382(lines),c383:c383(rows)}));
