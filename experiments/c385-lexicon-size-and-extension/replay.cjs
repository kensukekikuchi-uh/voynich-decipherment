'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==4)throw Error('Use fixed F75R MACER_JSON');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const lines=fs.readFileSync(process.argv[2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
function canonical(lines){let rows=[],owner=false;for(const l of lines){if(/^\s*$/.test(l)||l.startsWith('#')){owner=false;continue}if(l.startsWith('<')){owner=false;const m=l.match(/^(<f75r\.([PL])\.\d+;[HV]>)(.*)$/);if(!m)continue;rows.push([m[1],m[3].trim()]);owner=m[2]==='P'}else if(owner)rows.push(['+',l.trim()])}return JSON.stringify(rows)+'\n'}



if(lines.length!==385||sha(canonical(lines))!=='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d')throw Error('wrong historic page canonical records');const raw=fs.readFileSync(process.argv[3]);if(raw.length!==127299||sha(raw)!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong edition bytes');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const rows=JSON.parse(raw.toString('utf8')).chapters.map(ch=>{let n=words(ch.name);if(n[0]==='de')n.shift();if(n.length!==1)throw Error('not one name');return {name:n[0],body:words(ch.text.split('About this digital edition')[0]).slice(1)}});if(rows.length!==77||rows.reduce((a,x)=>a+x.body.length,0)!==13901)throw Error('edition schema');
const c385=(function scale(lines,chapters,sha){
 const abc='abcdefghijklmnopqrstuvwxyz',length=26;
 const r={H:new Map(),V:new Map()};for(const l of lines){const h=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!h)continue;const n=+h[1],a=r[h[2]],s=h[3].replace(/\{[^{}]*\}/g,'').trim();if(a.has(n))throw Error('duplicate');const w=s.endsWith('=')?s.slice(0,-1).split('.'):[];a.set(n,w.length&&w.every(t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t))?w.map(t=>t.replace(/!/g,'')):null)}
 if(r.H.size!==7||r.V.size!==7)throw Error('layout');
 const shared=[...r.H].filter(([i,a])=>a&&a.join('.')===r.V.get(i)?.join('.')).sort((a,b)=>a[0]-b[0]).map(([,a])=>a);
 const train=shared.filter(a=>a.length===1).map(a=>a[0]),bits=new Set(train.join(''));if(train.length!==4||train.some(w=>w.length>=16))throw Error('Planned four short terms not met');
 const arr=w=>{const a=Array(length).fill(0);for(const x of w)a[abc.indexOf(x)]++;return a},upper=s=>[...s].sort().join(''),sig=v=>v.filter(x=>x>0).sort((a,b)=>a-b).join(',');
 const body=[...new Set(chapters.flatMap(x=>x.body))].map(w=>[w,sha('C385-reference-order-v1:'+w)]).sort((a,b)=>a[1]<b[1]?-1:a[1]>b[1]?1:a[0]<b[0]?-1:a[0]>b[0]?1:0).slice(0,1216).map(([w])=>({w,x:arr(w),q:upper(w)}));
 const sigs=[],groups=new Map();let trainVector=Array(length).fill(0);for(const w of train){const a=arr(w);trainVector=trainVector.map((x,i)=>x*16+a[i]);sigs.push(sig(trainVector))}
 for(let i=0;i<length;i++)if(trainVector[i]>0){const g=groups.get(trainVector[i])||[];g.push(i);groups.set(trainVector[i],g)}
 const ans={};for(const size of [76,152,304,608,1216]){const pool=body.slice(0,size),p=train.map(w=>{const q=sig(arr(w));return pool.filter(c=>sig(c.x)===q)}),visited=[0,0,0,0],kept=[0,0,0,0],cap=10000000;let explored=0;
  function dfs(z,v){if(z.length===4)return;const d=z.length;for(const c of p[d]){if(explored>=cap)return;if(z.some(y=>y.w===c.w))continue;explored++;visited[d]++;let n=v.map((i,j)=>i*16+c.x[j]);if(sig(n)===sigs[d]){kept[d]++;dfs([...z,c],n)}}}
 dfs([],Array(length).fill(0));const hist={};for(const x of p)hist[x.length]=(hist[x.length]||0)+1;ans[String(size)]={size:pool.length,localCountsHistogram:hist,preDistinctProduct:p.reduce((a,b)=>a*b.length,1),visited,kept,fullCompatible:kept[3],exhaustive:explored<cap};}
 return {labelCount:train.length,asAvailableTypes:new Set(chapters.flatMap(x=>x.body)).size,ans}});
const c386=(function extension(lines,chapters,sha){
 const abc='abcdefghijklmnopqrstuvwxyz',length=26;
 const r={H:new Map(),V:new Map()};for(const l of lines){const h=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!h)continue;const n=+h[1],a=r[h[2]],s=h[3].replace(/\{[^{}]*\}/g,'').trim();if(a.has(n))throw Error('duplicate');const w=s.endsWith('=')?s.slice(0,-1).split('.'):[];a.set(n,w.length&&w.every(t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t))?w.map(t=>t.replace(/!/g,'')):null)}
 if(r.H.size!==7||r.V.size!==7)throw Error('layout');
 const shared=[...r.H].filter(([i,a])=>a&&a.join('.')===r.V.get(i)?.join('.')).sort((a,b)=>a[0]-b[0]).map(([,a])=>a);
 const train=shared.filter(a=>a.length===1).map(a=>a[0]),bits=new Set(train.join(''));if(train.length!==4||train.some(w=>w.length>=16))throw Error('Planned four short terms not met');
 const arr=w=>{const a=Array(length).fill(0);for(const x of w)a[abc.indexOf(x)]++;return a},upper=s=>[...s].sort().join(''),sig=v=>v.filter(x=>x>0).sort((a,b)=>a-b).join(',');
 const body=[...new Set(chapters.flatMap(x=>x.body))].map(w=>[w,sha('C385-reference-order-v1:'+w)]).sort((a,b)=>a[1]<b[1]?-1:a[1]>b[1]?1:a[0]<b[0]?-1:a[0]>b[0]?1:0).slice(0,1216).map(([w])=>({w,x:arr(w),q:upper(w)}));
 const sigs=[],groups=new Map();let trainVector=Array(length).fill(0);for(const w of train){const a=arr(w);trainVector=trainVector.map((x,i)=>x*16+a[i]);sigs.push(sig(trainVector))}
 for(let i=0;i<length;i++)if(trainVector[i]>0){const g=groups.get(trainVector[i])||[];g.push(i);groups.set(trainVector[i],g)}
 const candidates=train.map(w=>{const q=sig(arr(w));return body.filter(c=>sig(c.x)===q)});
 let visits=0,tuples=0;const bags=new Map(),recordLimit=10000000;
 function walk(z,v){if(z.length===4){tuples++;bags.set(z.map(t=>t.q).join('|'),v);return}
 for(const x of candidates[z.length]){if(visits>=recordLimit)return;if(z.some(t=>t.w===x.w))continue;visits++;const a=v.map((y,i)=>y*16+x.x[i]);if(sig(a)===sigs[z.length])walk([...z,x],a)}}
 walk([],Array(length).fill(0));
 const fact=n=>n<=1?1n:BigInt(n)*fact(n-1),ways=[...groups.values()].reduce((a,v)=>a*fact(v.length),1n),total=BigInt(bags.size)*ways;
 const trainSummary={compatibleWordTuples:tuples,distinctBagTuples:bags.size,symbolClasses:groups.size,mapsPerBag:ways.toString(),distinctSupportedMaps:total.toString(),visited:visits,exhaustive:visits<recordLimit};
 const hold=shared.filter(a=>a.length>1),exposure=[hold.length,0,0,0];for(const q of hold){const s=[...q.join('')].filter(c=>!bits.has(c));if(s.length){exposure[2]++;exposure[3]+=s.length}else exposure[1]++}
 let tests={complete:true,numberOfMapsEnumerated:0,exposure,bagsByQuery:[]};
 if(!trainSummary.exhaustive||total>100000n){tests.complete=false;return{trainSummary,tests}}
 const valid=hold.filter(q=>[...q.join('')].every(c=>bits.has(c)));
 if(!valid.length)return {trainSummary,tests};
 const window=new Map();for(const n of new Set(valid.map(v=>v.length))){let rows=new Map(),amount=0;for(const ch of chapters)for(let i=0;i+n<=ch.body.length;i++){const k=ch.body.slice(i,i+n).map(upper).join('|');rows.set(k,(rows.get(k)||0)+1);amount++;}window.set(n,{rows,amount})}
 const hits=valid.map(_=>({v:new Set(),matches:new Set(),mapsWithMatch:0}));
 let jointMaps=0;
 for(const v of bags.values()){
  const dest=new Map();for(let i=0;i<length;i++)if(v[i]){const p=dest.get(v[i])||[];p.push(i);dest.set(v[i],p)}
  let group=[...groups],mapping=Array(length).fill(null);
  function perm(remaining,bag,callback){if(!remaining.length){callback(bag);return}for(let i=0;i<remaining.length;i++)perm(remaining.filter((_,j)=>j!==i),[...bag,remaining[i]],callback)}
  function enumerate(j){if(j===group.length){tests.numberOfMapsEnumerated++;let all=true;for(let i=0;i<valid.length;i++){const z=valid[i],a=z.map(w=>upper([...w].map(x=>mapping[abc.indexOf(x)]).join(''))).join('|'),rec=hits[i],w=window.get(z.length).rows;rec.v.add(a);if(w.has(a)){rec.matches.add(a);rec.mapsWithMatch++}else all=false}jointMaps+=+all;return}
   const [k,a]=group[j];perm(dest.get(k),[],p=>{for(let i=0;i<a.length;i++)mapping[a[i]]=abc[p[i]];enumerate(j+1)})}
  enumerate(0)
 }
 if(BigInt(tests.numberOfMapsEnumerated)!==total)throw Error('mapping count discrepancy');
 tests.bagsByQuery=hits.map((v,i)=>[v.v.size,window.get(valid[i].length).amount,v.matches.size,[...v.matches].reduce((a,k)=>a+window.get(valid[i].length).rows.get(k),0),v.mapsWithMatch]).sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b)));tests.jointMaps=jointMaps;
 return {trainSummary,tests}
});
const c388=(function extension(lines,chapters,sha){
 const abc='abcdefghijklmnopqrstuvwxyz',length=26;
 const r={H:new Map(),V:new Map()};for(const l of lines){const h=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!h)continue;const n=+h[1],a=r[h[2]],s=h[3].replace(/\{[^{}]*\}/g,'').trim();if(a.has(n))throw Error('duplicate');const w=s.endsWith('=')?s.slice(0,-1).split('.'):[];a.set(n,w.length&&w.every(t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t))?w.map(t=>t.replace(/!/g,'')):null)}
 if(r.H.size!==7||r.V.size!==7)throw Error('layout');
 const shared=[...r.H].filter(([i,a])=>a&&a.join('.')===r.V.get(i)?.join('.')).sort((a,b)=>a[0]-b[0]).map(([,a])=>a);
 const train=shared.filter(a=>a.length===1).map(a=>a[0]),bits=new Set(train.join(''));if(train.length!==4||train.some(w=>w.length>=16))throw Error('Planned four short terms not met');
 const arr=w=>{const a=Array(length).fill(0);for(const x of w)a[abc.indexOf(x)]++;return a},upper=s=>[...s].sort().join(''),sig=v=>v.filter(x=>x>0).sort((a,b)=>a-b).join(',');
 const body=[...new Set(chapters.flatMap(x=>x.body))].map(w=>[w,sha('C385-reference-order-v1:'+w)]).sort((a,b)=>a[1]<b[1]?-1:a[1]>b[1]?1:a[0]<b[0]?-1:a[0]>b[0]?1:0).slice(0,1216).map(([w])=>({w,x:arr(w),q:upper(w)}));
 const sigs=[],groups=new Map();let trainVector=Array(length).fill(0);for(const w of train){const a=arr(w);trainVector=trainVector.map((x,i)=>x*16+a[i]);sigs.push(sig(trainVector))}
 for(let i=0;i<length;i++)if(trainVector[i]>0){const g=groups.get(trainVector[i])||[];g.push(i);groups.set(trainVector[i],g)}
 const candidates=train.map(w=>{const q=sig(arr(w));return body.filter(c=>sig(c.x)===q)});
 let visits=0,tuples=0;const bags=new Map(),recordLimit=10000000;
 function walk(z,v){if(z.length===4){tuples++;bags.set(z.map(t=>t.q).join('|'),v);return}
 for(const x of candidates[z.length]){if(visits>=recordLimit)return;if(z.some(t=>t.w===x.w))continue;visits++;const a=v.map((y,i)=>y*16+x.x[i]);if(sig(a)===sigs[z.length])walk([...z,x],a)}}
 walk([],Array(length).fill(0));
 const fact=n=>n<=1?1n:BigInt(n)*fact(n-1),ways=[...groups.values()].reduce((a,v)=>a*fact(v.length),1n),total=BigInt(bags.size)*ways;
 const trainSummary={compatibleWordTuples:tuples,distinctBagTuples:bags.size,symbolClasses:groups.size,mapsPerBag:ways.toString(),distinctSupportedMaps:total.toString(),visited:visits,exhaustive:visits<recordLimit};
 const hold=shared.filter(a=>a.length>1),exposure=[hold.length,0,0,0];for(const q of hold){const s=[...q.join('')].filter(c=>!bits.has(c));if(s.length){exposure[2]++;exposure[3]+=s.length}else exposure[1]++}
if(!trainSummary.exhaustive||total>100000n)return{trainSummary,status:'active_map_cap',phrases:[]};
 function vec(ws){let v=Array(length).fill(0);for(const w of ws){const a=arr(w);v=v.map((x,i)=>x*16+a[i])}let m=new Map();for(let i=0;i<length;i++)if(v[i]){let a=m.get(v[i])||[];a.push(i);m.set(v[i],a)}return {v,m}}
 const knownSrc=new Set(trainVector.map((v,i)=>v?i:-1).filter(i=>i>=0));
 function perm(q,p,callback){if(q.length===0){callback(p);return}for(let i=0;i<q.length;i++)perm(q.filter((_,j)=>j!==i),p.concat(q[i]),callback)}
 function enumerate(A,B,callback){const both=[...A],x=Array(length).fill(-1);function go(j){if(j===both.length){callback(x);return}const[k,a]=both[j];perm(B.get(k),[],p=>{for(let i=0;i<a.length;i++)x[a[i]]=p[i];go(j+1)})}go(0)}
 const wanted=hold.map(phrase=>{const a=vec(phrase),freq=sig(a.v),sz=phrase.length,active=[],newIndices=[];for(let i=0;i<length;i++)if(a.v[i])(knownSrc.has(i)?active:newIndices).push(i);const candidates=new Map();let totalWindows=0,shapeWindows=0,dist=0;
 for(const c of chapters)for(let i=0;i+sz<=c.body.length;i++){const z=c.body.slice(i,i+sz);totalWindows++;if(z.some((w,j)=>w.length!==phrase[j].length))continue;const b=vec(z);if(sig(b.v)!==freq)continue;shapeWindows++;const k=z.map(upper).join('|');if(!candidates.has(k))candidates.set(k,b)}
 const options=new Map();let mappings=0;for(const b of candidates.values()){if(mappings>=100000)break;enumerate(a.m,b.m,x=>{if(mappings>=100000)return;mappings++;const key=active.map(i=>x[i]).join(',');let v=options.get(key);if(!v)options.set(key,v=new Set());v.add(newIndices.map(i=>x[i]).join(','))})}
 return {active,newIndices,options,totalWindows,shapeWindows,distinctBagWindows:candidates.size,partialMaps:mappings,activeHits:0,complete:mappings<100000}});
 const summary=()=>wanted.map(v=>[v.totalWindows,v.shapeWindows,v.distinctBagWindows,v.partialMaps,v.activeHits]);
 if(wanted.some(c=>!c.complete))return {trainSummary,status:'partial_map_cap',phrases:summary()};
 let both=0,extensions=0,numActive=0;
 function allowed(q,x,used){return [...(q.options.get(q.active.map(i=>x[i]).join(','))||[])].map(s=>s.split(',').filter(z=>z!=='').map(z=>+z)).filter(y=>y.every(t=>!used.has(t)))}
 function merge(a,ia,b,ib){let m=new Map(ia.map((x,j)=>[x,a[j]])),used=new Map([...m].map(([k,v])=>[v,k]));for(let j=0;j<ib.length;j++){let k=ib[j],v=b[j];if(m.has(k)&&m.get(k)!==v||used.has(v)&&used.get(v)!==k)return false;m.set(k,v);used.set(v,k)}return true}
 if(wanted.length!==2)throw Error('expected two anonymous additional phrases');
 for(const v of bags.values()){const B=new Map();for(let i=0;i<length;i++)if(v[i]){let a=B.get(v[i])||[];a.push(i);B.set(v[i],a)}enumerate(groups,B,x=>{numActive++;const used=new Set(x.filter(a=>a>=0)), list=wanted.map(q=>allowed(q,x,used));for(let j=0;j<wanted.length;j++)wanted[j].activeHits+=+(list[j].length>0);let n=0;for(const a of list[0])for(const b of list[1])n+=+merge(a,wanted[0].newIndices,b,wanted[1].newIndices);both+=+(n>0);extensions+=n})}
 if(BigInt(numActive)!==total)throw Error('wrong number active');
 return {trainSummary,status:'scored',phrases:summary().sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b))),activeMapsWithJointExtension:both,distinctJointExtendedMaps:extensions}
});
const c389=(function orderConstraint(lines,chapters){
 const abc='abcdefghijklmnopqrstuvwxyz',length=26;
 const r={H:new Map(),V:new Map()};for(const l of lines){const h=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!h)continue;const n=+h[1],a=r[h[2]],s=h[3].replace(/\{[^{}]*\}/g,'').trim();if(a.has(n))throw Error('duplicate');const w=s.endsWith('=')?s.slice(0,-1).split('.'):[];a.set(n,w.length&&w.every(t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t))?w.map(t=>t.replace(/!/g,'')):null)}
 if(r.H.size!==7||r.V.size!==7)throw Error('layout');
 const shared=[...r.H].filter(([i,a])=>a&&a.join('.')===r.V.get(i)?.join('.')).sort((a,b)=>a[0]-b[0]).map(([,a])=>a);
 const train=shared.filter(a=>a.length===1).map(a=>a[0]),bits=new Set(train.join(''));if(train.length!==4||train.some(w=>w.length>=16))throw Error('Planned four short terms not met');
 const arr=w=>{const a=Array(length).fill(0);for(const x of w)a[abc.indexOf(x)]++;return a},upper=s=>[...s].sort().join(''),sig=v=>v.filter(x=>x>0).sort((a,b)=>a-b).join(',');
function incidence(ws){let x=Array(26).fill(0);for(const p of ws){const y=arr(p);x=x.map((v,k)=>v*16+y[k])}return sig(x)}
 const seqs=[];for(let a=1;a<=3;a++)for(let b=1;b<=3;b++)for(let c=1;c<=3;c++)seqs.push([0,a,a+b,a+b+c]);
 let out={};for(let d=0;d<2;d++){const q=d?[...train].reverse():train,pat=q.map(w=>sig(arr(w))),key=incidence(q);const modes={contiguous:[0,0,0,0,0],spaced:[0,0,0,0,0]};
 function inc(a,res,distinct){a[0]++;a[1]+=+(res>0);a[2]+=+(res&&distinct);a[3]+=+(res===2);a[4]+=+(res===2&&distinct)}
 for(const {body} of chapters){const tags=body.map(w=>sig(arr(w)));
 for(let i=0;i<body.length;i++)for(const s of seqs){if(i+s[3]>=body.length)continue;let z=0,dis=false;if(s.every((x,j)=>tags[i+x]===pat[j])){const names=s.map(x=>body[i+x]);z=1;if(incidence(names)===key)z=2;dis=new Set(names).size===4}
 inc(modes.spaced,z,dis);if(s[3]===3)inc(modes.contiguous,z,dis)}}
 out[d?'reverse':'forward']=modes}
 return out});
const c390=(function orderConstraint(lines,chapters){
 const abc='abcdefghijklmnopqrstuvwxyz',length=26;
 const r={H:new Map(),V:new Map()};for(const l of lines){const h=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!h)continue;const n=+h[1],a=r[h[2]],s=h[3].replace(/\{[^{}]*\}/g,'').trim();if(a.has(n))throw Error('duplicate');const w=s.endsWith('=')?s.slice(0,-1).split('.'):[];a.set(n,w.length&&w.every(t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t))?w.map(t=>t.replace(/!/g,'')):null)}
 if(r.H.size!==7||r.V.size!==7)throw Error('layout');
 const shared=[...r.H].filter(([i,a])=>a&&a.join('.')===r.V.get(i)?.join('.')).sort((a,b)=>a[0]-b[0]).map(([,a])=>a);
 const train=shared.filter(a=>a.length===1).map(a=>a[0]),bits=new Set(train.join(''));if(train.length!==4||train.some(w=>w.length>=16))throw Error('Planned four short terms not met');
 const arr=w=>{const a=Array(length).fill(0);for(const x of w)a[abc.indexOf(x)]++;return a},upper=s=>[...s].sort().join(''),sig=v=>v.filter(x=>x>0).sort((a,b)=>a-b).join(',');
function incidence(ws){let x=Array(26).fill(0);for(const p of ws){const y=arr(p);x=x.map((v,k)=>v*16+y[k])}return sig(x)}

 function maxMatch(w){
   let n=w.length,m=w[0].length,U=Array(n+1).fill(0),V=Array(m+1).fill(0),P=Array(m+1).fill(0),Way=Array(m+1).fill(0);
   for(let i=1;i<=n;i++){P[0]=i;let j0=0,min=Array(m+1).fill(Infinity),used=Array(m+1).fill(false);do{used[j0]=true;let i0=P[j0],delta=Infinity,j1=0;for(let j=1;j<=m;j++)if(!used[j]){let cost=-w[i0-1][j-1]-U[i0]-V[j];if(cost<min[j]){min[j]=cost;Way[j]=j0}if(min[j]<delta){delta=min[j];j1=j}}for(let j=0;j<=m;j++){if(used[j]){U[P[j]]+=delta;V[j]-=delta}else min[j]-=delta}j0=j1}while(P[j0]);do{let j1=Way[j0];P[j0]=P[j1];j0=j1}while(j0)}let v=0;for(let j=1;j<=m;j++)if(P[j])v+=w[P[j]-1][j-1];return v;
 }

 const out={};function edit(a,b){
   const cs=[...new Set(a.join(''))],ts=[...new Set(b.join(''))],n=Math.max(cs.length,ts.length),W=Array.from({length:n},()=>Array(n).fill(0));
   for(let k=0;k<a.length;k++){const p=arr(a[k]),q=arr(b[k]);for(let i=0;i<cs.length;i++)for(let j=0;j<ts.length;j++)W[i][j]+=Math.min(p[abc.indexOf(cs[i])],q[abc.indexOf(ts[j])]);}
   return a.join('').length-maxMatch(W)
 }
 for(const [role,obs]of [['forward',train],['reverse',[...train].reverse()]]){const shapes=obs.map(w=>sig(arr(w))),groups={contiguous:{eligible:0,min:null,hist:{},atMost:[0,0]},spaced:{eligible:0,min:null,hist:{},atMost:[0,0]}};out[role]=groups;
 for(const {body} of chapters){const v=body.map(w=>sig(arr(w)));for(let i=0;i<body.length;i++)if(v[i]===shapes[0])for(let a=1;a<=3;a++)if(v[i+a]===shapes[1])for(let b=1;b<=3;b++)if(v[i+a+b]===shapes[2])for(let c=1;c<=3;c++)if(v[i+a+b+c]===shapes[3]){
 const d=edit(obs,[body[i],body[i+a],body[i+a+b],body[i+a+b+c]]);
 for(const z of a+b+c===3?[groups.contiguous,groups.spaced]:[groups.spaced]){z.eligible++;z.min=z.min===null?d:Math.min(z.min,d);z.hist[d]=(z.hist[d]||0)+1;z.atMost[0]+=+(d<=1);z.atMost[1]+=+(d<=2)}
 }}}
 return out});
const edits=c390(lines,rows);for(const g of Object.values(edits))for(const d of Object.values(g))if(!d.eligible)d.atMost=null;
console.log(JSON.stringify({c385:c385(lines,rows,sha),c386_387:c386(lines,rows,sha),c388:c388(lines,rows,sha),c389:c389(lines,rows),c390:edits}));
