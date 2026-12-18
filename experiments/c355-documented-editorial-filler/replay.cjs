'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==6)throw Error('Usage: F75R F68R1 F68R2 F68R3');const sha=s=>crypto.createHash('sha256').update(s,'utf8').digest('hex');
const input=p=>fs.readFileSync(p,'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
function canonical(lines){let rows=[],owner=false;for(const l of lines){if(/^\s*$/.test(l)||l.startsWith('#')){owner=false;continue}if(l.startsWith('<')){owner=false;const m=l.match(/^(<f75r\.([PL])\.\d+;[HV]>)(.*)$/);if(!m)continue;rows.push([m[1],m[3].trim()]);owner=m[2]==='P'}else if(owner)rows.push(['+',l.trim()])}return JSON.stringify(rows)+'\n'}


function canonStar(f,lines){const ty=f==='f68r3'?'X':'S';return lines.map(l=>l.match(/^(<(f68r[123])\.([SX])\.\d+;[HURV]>)(.*)$/)).filter(x=>x&&x[2]===f&&x[3]===ty).map(x=>x[1]+x[4].trim()).join('\n')+'\n'}
function extractPinnedTarget(lines){const a=lines.map(s=>s.match(/^<f68r3\.X\.1;V>\s*(.*)$/)).filter(Boolean);if(a.length!==1)throw Error('Expected exactly one target V record');const t=a[0][1].replace(/\{[^{}]*\}/g,'').trim();if(!/^[a-z]{5}=$/.test(t))throw Error('Invalid target for this exercise');return t.slice(0,-1)}
const f75=input(process.argv[2]);if(sha(canonical(f75))!=='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d')throw Error('f75r numbered openings or fragments changed');
const stars={},pins={"f68r1":"c1537e5db3ccc0b7ba3501b0a2dc10c95250791e0261efa7e89d8a0557098df4","f68r2":"482b5a116f176034687f4098d4c23bc9b66e24eb50e02a51b567c1d1b7c50f0c","f68r3":"816fddd827d2105ac7f1abd543c8d72a2244ae373239704c8ed92705e73a77b0"};Object.keys(pins).forEach((f,i)=>{stars[f]=input(process.argv[i+3]);if(sha(canonStar(f,stars[f]))!==pins[f])throw Error('historical starred source digest differs '+f)});const target=extractPinnedTarget(stars.f68r3);
const c357=(function normalized(lines){if(lines.length!==385)throw Error('expected fixed input length');
function evaluate(allow){
 const v={H:{L:new Map(),P:new Map(),changedP:0,changedL:0},V:{L:new Map(),P:new Map(),changedP:0,changedL:0}};let owner=null;
 function token(seg){if(/^[a-z]+$/.test(seg))return {w:seg,removed:false};if(allow&&/^[a-z!]+$/.test(seg)&&/[a-z]/.test(seg))return {w:seg.replace(/!/g,''),removed:true};return null}
 function frag(raw,vis){let res='',d=0;for(const c of raw){if(c==='{'){if(!d)res+='#';d++}else if(c==='}'){if(!d)return [];d--}else if(!d)res+=c}if(d)return [];return res.split('.').slice(1,-1).map(t=>{const w=token(t);if(w?.removed)vis.changedP++;return w})}
 function label(raw,vis){const x=raw.replace(/\{[^{}]*\}/g,'').trim();if(!x.endsWith('='))return null;const ws=x.slice(0,-1).split('.').map(token);if(ws.some(x=>!x))return null;if(ws.some(x=>x.removed))vis.changedL++;return ws}
 for(const ln of lines){if(ln.startsWith('#')||/^\s*$/.test(ln)){owner=null;continue}if(ln.startsWith('<')){owner=null;const a=ln.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!a)continue;const d=v[a[3]],n=+a[2];if(d[a[1]].has(n))throw Error('duplicate');if(a[1]==='L')d.L.set(n,label(a[4],d));else{const f=[frag(a[4],d)];d.P.set(n,f);owner={f,d}}}else if(owner)owner.f.push(frag(ln,owner.d))}
 const result={},commonL=[0,0];for(const w of ['H','V']){const p=v[w];if(p.P.size!==46||p.L.size!==7)throw Error('record count');const out={words:[0,p.changedP],recentL:p.changedL,one:[0,0,0,0,0],multiple:[0,0,0,0,0]};for(const f of p.P.values())for(const a of f)out.words[0]+=a.filter(Boolean).length;
 for(const l of p.L.values())if(l){const stat=out[l.length===1?'one':'multiple'];stat[0]++;let opportunity=false,has=false;for(const fr of p.P.values())for(const a of fr)for(let i=0;i+l.length<=a.length;i++){if(!l.every((t,j)=>a[i+j]?.w.length===t.w.length))continue;opportunity=true;if(l.every((t,j)=>a[i+j].w===t.w)){has=true;stat[3]++;stat[4]+=+(l.some(t=>t.removed)||a.slice(i,i+l.length).some(t=>t.removed))}}stat[1]+=+opportunity;stat[2]+=+has}
 result[w]=out}
 const common={one:[0,0,0,0],multiple:[0,0,0,0]},join=ws=>ws.map(t=>t.w).join('.');
 function windows(f,n){let m=new Set();for(const a of f||[])for(let j=0;j+n<=a.length;j++){const r=a.slice(j,j+n);if(r.every(Boolean))m.add(join(r))}return m}
 for(const [i,l]of v.H.L){const r=v.V.L.get(i);if(!l||!r)continue;commonL[0]++;if(join(l)!==join(r))continue;commonL[1]++;let c=common[l.length===1?'one':'multiple'];c[0]++;let t=0,b=0,constKey=join(l),vec=constKey.split('.').map(s=>s.length).join(',');for(const [j,fs]of v.H.P){const p=windows(fs,l.length),q=windows(v.V.P.get(j),l.length);for(const s of p)if(q.has(s)&&s.split('.').map(w=>w.length).join(',')===vec){t++;b+=+(s===constKey)}}c[1]+=+(t>0);c[2]+=+(b>0);c[3]+=b}
 return {byWitness:result,commonL,common}
}
return {strict:evaluate(false),removeFillers:evaluate(true)}}),c358=(function normalizeLookup(lines){
 if(lines.length!==385)throw Error("fixed length");
 function parse(allow){const r={H:new Map(),V:new Map()};let p=null;
 function grab(v){let s='',depth=0;for(const x of v){if(x==='{'){if(!depth)s+='#';depth++}else if(x==='}'){if(!depth)return [];depth--}else if(!depth)s+=x}return depth?[]:s.split('.').slice(1,-1).map(t=>/^[a-z]+$/.test(t)?t:allow&&/^[a-z!]+$/.test(t)&&/[a-z]/.test(t)?t.replace(/!/g,''):null)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){p=null;continue}if(l.startsWith('<')){p=null;const h=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!h)continue;const a=r[h[2]],id=+h[1];if(a.has(id))throw Error('duplicate');p=[grab(h[3])];a.set(id,p)}else if(p)p.push(grab(l))}if(r.H.size!==46||r.V.size!==46)throw Error('record count');return r}
 const bank=[parse(false),parse(true)],result={};
 const conv=(m,n)=>new Map([...m].map(([i,fa])=>{let done=[];for(const a of fa)for(let j=0;j+n<=a.length;j++){let w=a.slice(j,j+n);if(w.every(Boolean))done.push(w.join('.'))}return [i,done]}));
 function summary(source,target){const x={denominators:[0,0,0,0],all:[0,0,0,0,0],exposed:[0,0,0,0,0]};const ix=new Map();for(const[i,ws]of target){x.denominators[2]+=ws.length;x.denominators[3]+=+(ws.length>0);for(const w of ws){if(!ix.has(w))ix.set(w,new Set());ix.get(w).add(i)}}
 for(const[i,w]of source){if(!w.length)continue;const exposed=(target.get(i)||[]).length>0,hits=ix.get(w[0])||new Set(),own=hits.has(i);x.denominators[0]++;x.denominators[1]+=+exposed;let j=own?(hits.size===1?0:1):hits.size?2:3;for(const g of exposed?[x.all,x.exposed]:[x.all]){g[j]++;g[4]+=hits.size-Number(own)}}
 return x}
 for(const n of [2,3,4,10]){const wins=bank.map(s=>({H:conv(s.H,n),V:conv(s.V,n)}));let out={};for(const [h,v]of [['H','V'],['V','H']]){const fixed=wins[0][h],newQ=wins[1][h],check=[0,0,0,0];for(const[i,ws]of newQ){const old=fixed.get(i);if(!ws.length&&old.length)throw Error('normalization lost windows');if(!ws.length)continue;check[0]++;if(!old.length)check[1]++;else if(ws[0]===old[0])check[2]++;else check[3]++}const A=summary(fixed,wins[0][v]),B=summary(fixed,wins[1][v]),C=summary(newQ,wins[1][v]);if(B.all[0]+B.all[1]<A.all[0]+A.all[1])throw Error('paired true hit lost');out[h+'>'+v]={A,B,C,newQueryCohort:check}}
 result[n]=out}
 return result}),c359=(function normalizeStar(panels,target){let report={},base={H:[0,0,0,0],U:[0,0,0,0],R:[0,0,0,0],V:[0,0,0,0]},vWords=[target],vOther=[];
 function read(v){const raw=v.replace(/\{[^{}]*\}/g,'').trim();if(!raw.endsWith('='))return [null,null];const stable=raw.slice(0,-1).split('.');const s=stable.every(w=>/^[a-z]+$/.test(w))?stable.join('.'):null;
 const q=stable.every(w=>/^[a-z!]+$/.test(w)&&/[a-z]/.test(w))?stable.map(w=>w.replace(/!/g,'')).join('.'):null;
 return [s,q]}
 for(const [face,nExpect]of [['f68r1',29],['f68r2',24],['f68r3',10]]){const by=new Map();for(const l of panels[face]){const m=l.match(/^<(f68r[123])\.([SX])\.(\d+);([A-Za-z0-9])>\s*(.*)$/);if(!m||m[1]!==face||m[2]!==(face==='f68r3'?'X':'S')||!(m[4] in base))continue;const [_,f,k,n,w,p]=m;
 if(face==='f68r3'&&+n===1&&w==='V'&&read(p)[0]!==target)throw Error('target');if(face==='f68r3'&&+n<=2)continue;
 if(!by.has(+n))by.set(+n,{});let r=by.get(+n);if(w in r)throw Error('duplicate');const [s,q]=read(p);r[w]=[s,q];base[w][0]+=Number(s!==null);base[w][1]+=Number(q!==null);base[w][2]+=Number(q===target);base[w][3]+=+(s!==q&&q!==null);
 if(w==='V'&&q!==null){vWords.push(q);vOther.push(q)}
 }
 if(by.size!==nExpect)throw Error('position count');const sites=[by.size,0,0,0],pairsStrict=[0,0,0,0],pairsNew=[0,0,0,0];for(const w of by.values()){const a=Object.values(w);sites[1]+=+(a.filter(x=>x[0]!==null).length>=2);sites[2]+=+(a.filter(x=>x[1]!==null).length>=2);let same=false;for(let i=0;i<a.length;i++)for(let j=i+1;j<a.length;j++){const [p,h]=a[i],[r,k]=a[j];if(h===null||k===null)continue;const o=p!==null&&r!==null?pairsStrict:pairsNew,eq=h===k;const c=eq?0:h.split('.').join('')===k.split('.').join('')?1:2;o[0]++;o[c+1]++;same||=eq}sites[3]+=+same}report[face]={sites,pairsStrict,pairsNew}}
 const b=new Map();for(const v of vWords)b.set(v,(b.get(v)||0)+1);
 return {report,base,Vprofile:{other:[vOther.length,vOther.filter(s=>b.get(s)===1).length],targetPlusDistinct:b.size}}}),c360=(function shifts(panels){const out={};for(const f of ['f68r1','f68r2','f68r3']){let rows=new Map(),o={strict:{counts:[0,0,0,0,0],edgeTypes:{}},newlyAdmitted:{counts:[0,0,0,0,0],edgeTypes:{}}};out[f]=o;
 for(const l of panels[f]){const h=l.match(/^<(f68r[123])\.([SX])\.(\d+);([HURV])>\s*(.*)$/);if(!h||h[1]!==f||h[2]!==(f==='f68r3'?'X':'S')||(f==='f68r3'&&+h[3]<=2))continue;const id=+h[3],d=rows.get(id)||new Map();if(d.has(h[4]))throw Error('duplicate');const raw=h[5].replace(/\{[^{}]*\}/g,'').trim();let s=null;
 if(raw.endsWith('=')){const parts=raw.slice(0,-1).split('.');if(parts.every(x=>/^[a-z!]+$/.test(x)&&/[a-z]/.test(x)))s={strict:!raw.includes('!'),form:parts.map(x=>x.replace(/!/g,'')).join('.')}}
 d.set(h[4],s);rows.set(id,d)}
 for(const rr of rows.values()){const a=[...rr.values()].filter(Boolean);const flags=new Set();for(let i=0;i<a.length;i++)for(let j=i+1;j<a.length;j++){let x=a[i].form,y=a[j].form;if(x===y||x.replace(/\./g,'')!==y.replace(/\./g,''))continue;const tag=a[i].strict&&a[j].strict?'strict':'newlyAdmitted',d=o[tag];flags.add(tag);d.counts[0]++;const p=x.split('.').length-1,q=y.split('.').length-1,k=[p,q].sort((a,b)=>a-b).join('/');d.edgeTypes[k]=(d.edgeTypes[k]||0)+1;if(p===1&&q===1){d.counts[1]++;const delta=Math.abs(x.indexOf('.')-y.indexOf('.'));d.counts[delta===1?2:3]++}}
 for(const k of flags)o[k].counts[4]++}
 }return out});console.log(JSON.stringify({c357:c357(f75),c358:c358(f75),c359:c359(stars,target),c360:c360(stars)}));
