'use strict';const fs=require('node:fs'),{createHash}=require('node:crypto');if(process.argv.length!==4)throw Error('Use F75R MACER_JSON');const sha=s=>createHash('sha256').update(s).digest('hex');
const lines=fs.readFileSync(process.argv[2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
function canonical(lines){let rows=[],owner=false;for(const l of lines){if(/^\s*$/.test(l)||l.startsWith('#')){owner=false;continue}if(l.startsWith('<')){owner=false;const m=l.match(/^(<f75r\.([PL])\.\d+;[HV]>)(.*)$/);if(!m)continue;rows.push([m[1],m[3].trim()]);owner=m[2]==='P'}else if(owner)rows.push(['+',l.trim()])}return JSON.stringify(rows)+'\n'}


if(sha(canonical(lines))!=='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d')throw Error('historical source normalization differs');
const b=fs.readFileSync(process.argv[3]);if(b.length!==127299||sha(b)!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('not the pinned Macer byte object');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const chapters=JSON.parse(b.toString('utf8')).chapters.map(ch=>{const n=words(ch.name);if(n[0]==='de')n.shift();if(n.length!==1)throw Error('Expected single-word chapter names');return {name:n[0],body:words(ch.text.split('About this digital edition')[0]).slice(1)}});if(chapters.length!==77||chapters.reduce((s,r)=>s+r.body.length,0)!==13901)throw Error('edition normalization');
const near=(function lRepeat(lines){
 if(lines.length!==385)throw Error('fixed source lines');
 const wits={H:{P:new Map(),L:new Map()},V:{P:new Map(),L:new Map()}};
 function pwords(v){let s='',d=0;for(let c of v){if(c==='{'){if(!d)s+='#';d++}else if(c==='}'){if(!d)return [];d--}else if(!d)s+=c}return d?[]:s.split('.').slice(1,-1).map(x=>/^[a-z]+$/.test(x)?x:null)}
 function lwords(v){const s=v.replace(/\{[^{}]*\}/g,'').trim();return /^[a-z]+(?:\.[a-z]+)*=$/.test(s)?s.slice(0,-1).split('.'):null}
 let owner=null;for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){owner=null;continue}if(l.startsWith('<')){owner=null;const m=l.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const a=wits[m[3]][m[1]],id=+m[2];if(a.has(id))throw Error('dup');if(m[1]==='L')a.set(id,lwords(m[4]));else{owner=[pwords(m[4])];a.set(id,owner)}}else if(owner)owner.push(pwords(l))}
 for(const w of Object.values(wits))if(w.P.size!==46||w.L.size!==7)throw Error('numbered entries');
 const qsets={one:[0,0,0,0,0,0,0],multi:[0,0,0,0,0,0,0]},controls={one:[0,0,0],multi:[0,0,0]},save=new Map();
 function windows(ls,n){const q=new Set();for(const f of ls||[])for(let j=0;j+n<=f.length;j++){const s=f.slice(j,j+n);if(s.every(Boolean))q.add(s.join('.'))}return q}
 function target(n){if(save.has(n))return save.get(n);const q=[];for(const[i,hs]of wits.H.P){const a=windows(hs,n),b=windows(wits.V.P.get(i),n);for(const s of a)if(b.has(s))q.push([i,s])}save.set(n,q);return q}
 const len=s=>s.split('.').map(w=>w.length).join('.');
 function delta(a,b){let n=0;for(let j=0;j<a.length;j++)if(a[j]!==b[j]&&++n>1)return 2;return n}
 for(const[i,ws]of wits.H.L){if(!ws||ws.join('.')!==wits.V.L.get(i)?.join('.'))continue;const q=ws.join('.'),kind=ws.length===1?'one':'multi',r=qsets[kind],s=controls[kind],v=len(q),univ=target(ws.length).filter(([,s])=>len(s)===v);let same=0,near=0;r[0]++;r[1]+=+(univ.length>0);for(const[,w]of univ){let d=delta(w,q);same+=+(d===0);near+=+(d===1)}r[2]+=+(same>0);r[3]+=+(near>0);r[4]+=univ.length;r[5]+=same;r[6]+=near;
 for(const [i,a]of univ){let D=false,E=false;s[0]++;for(const [j,b]of univ){if(i===j)continue;const d=delta(a,b);D||=d===1;E||=d===0}s[1]+=+D;s[2]+=+E}
 }
 return {queries:qsets,ordinaryControls:controls}}),rare=(function strictControls(lines){
 if(lines.length!==385)throw Error('fixed source lines');
 const wits={H:{P:new Map(),L:new Map()},V:{P:new Map(),L:new Map()}};
 function pwords(v){let s='',d=0;for(let c of v){if(c==='{'){if(!d)s+='#';d++}else if(c==='}'){if(!d)return [];d--}else if(!d)s+=c}return d?[]:s.split('.').slice(1,-1).map(x=>/^[a-z]+$/.test(x)?x:null)}
 function lwords(v){const s=v.replace(/\{[^{}]*\}/g,'').trim();return /^[a-z]+(?:\.[a-z]+)*=$/.test(s)?s.slice(0,-1).split('.'):null}
 let owner=null;for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){owner=null;continue}if(l.startsWith('<')){owner=null;const m=l.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const a=wits[m[3]][m[1]],id=+m[2];if(a.has(id))throw Error('dup');if(m[1]==='L')a.set(id,lwords(m[4]));else{owner=[pwords(m[4])];a.set(id,owner)}}else if(owner)owner.push(pwords(l))}
 for(const w of Object.values(wits))if(w.P.size!==46||w.L.size!==7)throw Error('numbered entries');
 const extra={one:{singleton:[0,0],anchor:[0,0,0],overlap:[0,0]},multi:{singleton:[0,0],anchor:[0,0,0],overlap:[0,0]}};const qsets={one:[0,0,0,0,0,0,0],multi:[0,0,0,0,0,0,0]},controls={one:[0,0,0],multi:[0,0,0]},save=new Map();
 function windows(ls,n){const q=new Set();for(const f of ls||[])for(let j=0;j+n<=f.length;j++){const s=f.slice(j,j+n);if(s.every(Boolean))q.add(s.join('.'))}return q}
 function target(n){if(save.has(n))return save.get(n);const q=[];for(const[i,hs]of wits.H.P){const a=windows(hs,n),b=windows(wits.V.P.get(i),n);for(const s of a)if(b.has(s))q.push([i,s])}save.set(n,q);return q}
 const len=s=>s.split('.').map(w=>w.length).join('.');
 function delta(a,b){let n=0;for(let j=0;j<a.length;j++)if(a[j]!==b[j]&&++n>1)return 2;return n}
 for(const[i,ws]of wits.H.L){if(!ws||ws.join('.')!==wits.V.L.get(i)?.join('.'))continue;const q=ws.join('.'),kind=ws.length===1?'one':'multi',r=qsets[kind],s=controls[kind],v=len(q),univ=target(ws.length).filter(([,s])=>len(s)===v);let same=0,near=0;r[0]++;r[1]+=+(univ.length>0);for(const[,w]of univ){let d=delta(w,q);same+=+(d===0);near+=+(d===1)}r[2]+=+(same>0);r[3]+=+(near>0);r[4]+=univ.length;r[5]+=same;r[6]+=near;
 const A=w=>w.split('.').map(x=>x[0]+x.at(-1)).join('|'),targetShape=A(q),stats=extra[kind];stats.anchor[0]+=+univ.some(([,w])=>A(w)===targetShape);for(const [i,a]of univ){let D=false,E=false;s[0]++;for(const [j,b]of univ){if(i===j)continue;const d=delta(a,b);D||=d===1;E||=d===0}s[1]+=+D;s[2]+=+E;if(!E){stats.singleton[0]++;stats.singleton[1]+=+D}if(A(a)===targetShape){stats.anchor[1]++;stats.anchor[2]+=+D;if(!E){stats.overlap[0]++;stats.overlap[1]+=+D}}}
 }
 return extra}),order=(function lRepeat(lines){
 if(lines.length!==385)throw Error('fixed source lines');
 const wits={H:{P:new Map(),L:new Map()},V:{P:new Map(),L:new Map()}};
 function pwords(v){let s='',d=0;for(let c of v){if(c==='{'){if(!d)s+='#';d++}else if(c==='}'){if(!d)return [];d--}else if(!d)s+=c}return d?[]:s.split('.').slice(1,-1).map(x=>/^[a-z]+$/.test(x)?x:null)}
 function lwords(v){const s=v.replace(/\{[^{}]*\}/g,'').trim();return /^[a-z]+(?:\.[a-z]+)*=$/.test(s)?s.slice(0,-1).split('.'):null}
 let owner=null;for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){owner=null;continue}if(l.startsWith('<')){owner=null;const m=l.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const a=wits[m[3]][m[1]],id=+m[2];if(a.has(id))throw Error('dup');if(m[1]==='L')a.set(id,lwords(m[4]));else{owner=[pwords(m[4])];a.set(id,owner)}}else if(owner)owner.push(pwords(l))}
 for(const w of Object.values(wits))if(w.P.size!==46||w.L.size!==7)throw Error('numbered entries');
 const qsets={one:[0,0,0,0,0,0],multi:[0,0,0,0,0,0]},controls={one:[0,0,0,0],multi:[0,0,0,0]},save=new Map();
 function windows(ls,n){const q=new Set();for(const f of ls||[])for(let j=0;j+n<=f.length;j++){const s=f.slice(j,j+n);if(s.every(Boolean))q.add(s.join('.'))}return q}
 function target(n){if(save.has(n))return save.get(n);const q=[];for(const[i,hs]of wits.H.P){const a=windows(hs,n),b=windows(wits.V.P.get(i),n);for(const s of a)if(b.has(s))q.push([i,s])}save.set(n,q);return q}
 const bag=s=>s.split('.').map(w=>[...w].sort().join('')).join('.');const len=s=>s.split('.').map(w=>w.length).join('.');
 function delta(a,b){let n=0;for(let j=0;j<a.length;j++)if(a[j]!==b[j]&&++n>1)return 2;return n}
 for(const[i,ws]of wits.H.L){if(!ws||ws.join('.')!==wits.V.L.get(i)?.join('.'))continue;const q=ws.join('.'),kind=ws.length===1?'one':'multi',r=qsets[kind],s=controls[kind],v=len(q),univ=target(ws.length).filter(([,s])=>len(s)===v);let same=0,near=0;r[0]++;r[1]+=+(univ.length>0);for(const[,w]of univ){same+=+(w===q);near+=+(w!==q&&bag(w)===bag(q))}r[2]+=+(near>0);r[3]+=univ.length;r[4]+=same;r[5]+=near;
 for(const [i,a]of univ){let D=false,E=false;s[0]++;for(const [j,b]of univ){if(i===j)continue;D||=a!==b&&bag(a)===bag(b);E||=a===b}s[1]+=+(!E);s[2]+=+D;s[3]+=+(!E&&D)}
 }
 return {queries:qsets,ordinaryControls:controls}}),control=(function namedControl(rows){
const sig=w=>[...w].sort().join(''), pattern=w=>{const m={};for(const c of w)m[c]=(m[c]||0)+1;return Object.values(m).sort((a,b)=>a-b).join(',')};
const R=rows.map(r=>({name:r.name,ws:[...new Set(r.body)]}));
function h(a,b){if(a.length!==b.length)return false;let d=0;for(let i=0;i<a.length;i++)if(a[i]!==b[i]&&++d>1)return false;return true}
const rule={L:(a,b)=>a===b,I:(a,b)=>sig(a)===sig(b),H:h,U:(a,b)=>pattern(a)===pattern(b)};
const out={chapters:R.length,missingLiteralOwn:0,methods:{}};
const O=(cnt,right,alt)=>{const j=right?(cnt===1?0:1):cnt?2:3;alt[j]++;alt[4]+=cnt-Number(right)};
for (const k in rule)out.methods[k]={all:[0,0,0,0,0],literalMisses:[0,0,0,0,0]};
for(let i=0;i<R.length;i++){const a=R[i].name,miss=!R[i].ws.includes(a);out.missingLiteralOwn+=+miss;for(const[k,test]of Object.entries(rule)){let found=0,trueO=false;for(let j=0;j<R.length;j++)if(R[j].ws.some(b=>test(a,b))){found++;trueO||=i===j}O(found,trueO,out.methods[k].all);if(miss)O(found,trueO,out.methods[k].literalMisses)}}
return out});console.log(JSON.stringify({c343:near(lines),c344:rare(lines),c345:order(lines),c346:control(chapters)}));
