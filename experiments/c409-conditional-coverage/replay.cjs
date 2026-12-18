'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==6)throw Error('Usage: F75R F68R1 F68R2 F68R3');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const pages={};[["f75r",385,"da9713b3801545f6816559da7f0245a37ba08df9f843c8ed02a2ea29fe7941fd"],["f68r1",247,"f490e912bbdcba15ff2761542fc7c1bffe02aa0b33586182a9066016b85e8583"],["f68r2",271,"cfedf060b78c679f766a23ab75669295c212a234f6052d763bc7e94b5176ecb4"],["f68r3",215,"1c056773e6976aaf3773dc540d06aa5030e008a63ac8282884bd9a352bfbd22b"]].forEach(([k,n,d],j)=>{const L=fs.readFileSync(process.argv[j+2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');if(L.length!==n||sha(L.join('\n')+'\n')!==d)throw Error('wrong historical source: '+k);pages[k]=L;});
const ps=(function matchedFourSource(lines){
 const R={H:{L:new Map,P:new Map},V:{L:new Map,P:new Map}};let own;
 function body(s){let clean='',dep=0;for(const c of s){if(c==='{'){if(!dep++)clean+='#'}else if(c==='}'){if(!dep)return [];dep--}else if(!dep)clean+=c}return dep?[]:clean.split('.').slice(1,-1).filter(x=>/^[a-z]+$/.test(x))}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const a=l.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!a)continue;const m=R[a[3]][a[1]],i=+a[2],s=a[4];if(m.has(i))throw Error('duplicate row');if(a[1]==='P'){own=body(s);m.set(i,own)}else{const v=s.replace(/\{[^{}]*\}/g,'').trim(),parts=v.endsWith('=')?v.slice(0,-1).split('.'):[];m.set(i,parts.length&&parts.every(w=>/^[a-z!]+$/.test(w)&&/[a-z]/.test(w))?parts.map(w=>w.replace(/!/g,'')):null)}}else if(own)own.push(...body(l))}
 for(const x of [R.H,R.V])if(x.L.size!==7||x.P.size!==46)throw Error('unexpected layout');const l=[...R.H.L].sort(([a],[b])=>a-b).filter(([i,w])=>w?.length===1&&R.V.L.get(i)?.length===1&&w[0]===R.V.L.get(i)[0]).map(([,w])=>w[0]);if(l.length!==4||new Set(l).size!==4)throw Error('not four types');
 const ordinary=new Set;for(const [i,ws]of R.H.P){const v=new Set(R.V.P.get(i)??[]);for(const w of ws)if(v.has(w))ordinary.add(w)}
 const sig=s=>Object.values([...s].reduce((a,c)=>{a[c]=(a[c]||0)+1;return a},Object.create(null))).sort((a,b)=>a-b).join(',');
 const typeShape=l.map(sig),pool=typeShape.map(z=>[...ordinary].filter(w=>!l.includes(w)&&sig(w)===z).sort());
 return {l,ordinary:[...ordinary]}
}),pb=(function matchedFourSource(lines){
 const R={H:{L:new Map,P:new Map},V:{L:new Map,P:new Map}};let own;
 function body(s){let clean='',dep=0;for(const c of s){if(c==='{'){if(!dep++)clean+='#'}else if(c==='}'){if(!dep)return [];dep--}else if(!dep)clean+=c}return dep?[]:clean.split('.').slice(1,-1).filter(x=>/^[a-z!]+$/.test(x)&&/[a-z]/.test(x)).map(x=>x.replace(/!/g,''))}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const a=l.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!a)continue;const m=R[a[3]][a[1]],i=+a[2],s=a[4];if(m.has(i))throw Error('duplicate row');if(a[1]==='P'){own=body(s);m.set(i,own)}else{const v=s.replace(/\{[^{}]*\}/g,'').trim(),parts=v.endsWith('=')?v.slice(0,-1).split('.'):[];m.set(i,parts.length&&parts.every(w=>/^[a-z!]+$/.test(w)&&/[a-z]/.test(w))?parts.map(w=>w.replace(/!/g,'')):null)}}else if(own)own.push(...body(l))}
 for(const x of [R.H,R.V])if(x.L.size!==7||x.P.size!==46)throw Error('unexpected layout');const l=[...R.H.L].sort(([a],[b])=>a-b).filter(([i,w])=>w?.length===1&&R.V.L.get(i)?.length===1&&w[0]===R.V.L.get(i)[0]).map(([,w])=>w[0]);if(l.length!==4||new Set(l).size!==4)throw Error('not four types');
 const ordinary=new Set;for(const [i,ws]of R.H.P){const v=new Set(R.V.P.get(i)??[]);for(const w of ws)if(v.has(w))ordinary.add(w)}
 const sig=s=>Object.values([...s].reduce((a,c)=>{a[c]=(a[c]||0)+1;return a},Object.create(null))).sort((a,b)=>a-b).join(',');
 const typeShape=l.map(sig),pool=typeShape.map(z=>[...ordinary].filter(w=>!l.includes(w)&&sig(w)===z).sort());
 return {l,ordinary:[...ordinary]}
}),fs0=(function collectPanels(Q,extra,pages,cover){
 const plan={f68r1:'S',f68r2:'S',f68r3:'X'},seen={},out={},E=[];
 for(const [k,kind]of Object.entries(plan)){
 const m={H:new Map,V:new Map};const A=pages[k];
 for(const l of A){const x=l.match(/^<([a-z0-9]+)\.([SX])\.(\d+);([HV])>\s*(.*)$/);if(!x||x[1]!==k||x[2]!==kind)continue;
 const n=+x[3],r=m[x[4]],s=x[5].replace(/\{[^{}]*\}/g,'').trim();if(r.has(n))throw Error('duplicate selected record');
 const v=s.endsWith('=')?s.slice(0,-1):null;
 r.set(n,v!==null&&/^[a-z]+$/.test(v)?v:null);
 }
 const both=[...m.H.keys()].filter(n=>m.V.has(n));const common=[];let eligible=0;
 for(const n of both){const a=m.H.get(n),b=m.V.get(n);if(!a||!b)continue;eligible++;if(a===b)common.push(a);}
 const types=[...new Set(common)];E.push(...types);const x=cover(Q.l,[],types).P;
 out[k]={category:kind,headers:[m.H.size,m.V.size],commonNumbers:both.length,bothReadable:eligible,commonWords:common.length,wordTypes:types.length,repeatedOccurrences:common.length-types.length,knownActiveTypes:x.eligibles,pairSupport:x.support}; 
 }
 const all=[...new Set(E)], old=[...new Set([...Q.ordinary,...extra])];
 const merged=cover(Q.l,[],[...old,...all]).P;
 return {panels:out,allPanelTypes:all.length,typesAlreadyInF75Control:all.filter(w=>old.includes(w)).length,mergedFullyExposed:merged.eligibles,mergedPairSupport:merged.support,threshold1:merged.r1,threshold2:merged.r2,threshold3:merged.r3};
}),fb=(function collectPanels(Q,extra,pages,cover){
 const plan={f68r1:'S',f68r2:'S',f68r3:'X'},seen={},out={},E=[];
 for(const [k,kind]of Object.entries(plan)){
 const m={H:new Map,V:new Map};const A=pages[k];
 for(const l of A){const x=l.match(/^<([a-z0-9]+)\.([SX])\.(\d+);([HV])>\s*(.*)$/);if(!x||x[1]!==k||x[2]!==kind)continue;
 const n=+x[3],r=m[x[4]],s=x[5].replace(/\{[^{}]*\}/g,'').trim();if(r.has(n))throw Error('duplicate selected record');
 const v=s.endsWith('=')?s.slice(0,-1):null;
 r.set(n,v!==null&&/^[a-z!]+$/.test(v)&&/[a-z]/.test(v)?v.replace(/!/g,''):null);
 }
 const both=[...m.H.keys()].filter(n=>m.V.has(n));const common=[];let eligible=0;
 for(const n of both){const a=m.H.get(n),b=m.V.get(n);if(!a||!b)continue;eligible++;if(a===b)common.push(a);}
 const types=[...new Set(common)];E.push(...types);const x=cover(Q.l,[],types).P;
 out[k]={category:kind,headers:[m.H.size,m.V.size],commonNumbers:both.length,bothReadable:eligible,commonWords:common.length,wordTypes:types.length,repeatedOccurrences:common.length-types.length,knownActiveTypes:x.eligibles,pairSupport:x.support}; 
 }
 const all=[...new Set(E)], old=[...new Set([...Q.ordinary,...extra])];
 const merged=cover(Q.l,[],[...old,...all]).P;
 return {panels:out,allPanelTypes:all.length,typesAlreadyInF75Control:all.filter(w=>old.includes(w)).length,mergedFullyExposed:merged.eligibles,mergedPairSupport:merged.support,threshold1:merged.r1,threshold2:merged.r2,threshold3:merged.r3};
}),multi=(function robust(T,L,P){
 if(T.length!==4||new Set(T).size!==4||![...T,...L,...P].every(t=>/^[a-z]+$/.test(t)))throw Error('scope');
 const count=(w,c)=>w.split(c).length-1,active=new Set(T.join('')),fits=new Set(T);const groups=new Map;
 for(const c of active){const k=T.map(w=>count(w,c)).join(':');if(!groups.has(k))groups.set(k,[]);groups.get(k).push(c)}
 const pairs=[];for(const g of groups.values())for(let i=0;i<g.length;i++)for(let j=i+1;j<g.length;j++)pairs.push([g[i],g[j]]);
 function tier(v){const eligible=[...new Set(v)].filter(w=>!fits.has(w)&&[...w].every(c=>active.has(c))),maps=eligible.map(w=>pairs.map(([a,b])=>+(count(w,a)!==count(w,b)))),support=pairs.map((_,j)=>maps.reduce((a,x)=>a+x[j],0)).sort((a,b)=>a-b);
  function minCover(r){if(support.some(v=>v<r))return {reason:'uncovered',minimum:null,sets:null,states:null};const base=BigInt(r+1),pow=pairs.map((_,i)=>base**BigInt(i)),goal=base**BigInt(pairs.length)-1n;
   let dp=new Map([[0n,[0,1n]]]);for(const u of maps){if(!u.some(Boolean))continue;const next=new Map(dp);for(const [m,[sz,nw]]of dp){let k=m;for(let i=0;i<u.length;i++)if(u[i]&&m/pow[i]%base<BigInt(r))k+=pow[i];if(k===m)continue;const prev=next.get(k);if(!prev||prev[0]>sz+1)next.set(k,[sz+1,nw]);else if(prev[0]===sz+1)next.set(k,[sz+1,prev[1]+nw]);}if(next.size>100000)return {reason:'state-cap',minimum:null,sets:null,states:null};dp=next;}
   const [min,n]=dp.get(goal)??[];if(min===undefined)throw Error('full support but unsolved');
   return {reason:'solved',minimum:min,sets:n.toString(),states:dp.size};
  }
  return {eligibles:eligible.length,support,r1:minCover(1),r2:minCover(2),r3:minCover(3)};
 }return {pairCount:pairs.length,L:tier(L),P:tier(P),combined:tier([...L,...P])};
}),R=(function selectEntries(lines){const r={H:new Map(),V:new Map()};for(const l of lines){const m=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const n=+m[1],a=r[m[2]],s=m[3].replace(/\{[^{}]*\}/g,'').trim();if(a.has(n))throw Error('duplicate');const w=s.endsWith('=')?s.slice(0,-1).split('.'):[];a.set(n,w.length&&w.every(t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t))?w.map(t=>t.replace(/!/g,'')):null)}if(r.H.size!==7||r.V.size!==7)throw Error('layout');const held=[...r.H].filter(([i,a])=>a&&a.join('.')===r.V.get(i)?.join('.')).sort((a,b)=>a[0]-b[0]).map(([id,words])=>({id,words}));if(held.filter(q=>q.words.length===1).length!==4||held.filter(q=>q.words.length===2).length!==2||held.length!==6)throw Error('layout');return held}),short=(function compact409(r){return {ordinaryTypes:r.Ptypes,panelTypeCounts:Object.values(r.panels).map(z=>[z.wordTypes,z.knownActiveTypes]),mergedFullyExposed:r.mergedFullyExposed,mergedPairSupport:r.mergedPairSupport,threshold1:[r.threshold1.minimum,r.threshold1.sets],threshold2:[r.threshold2.minimum,r.threshold2.sets],threshold3:[r.threshold3.minimum,r.threshold3.sets]};}),crop=(function crop(r){const x={activeSymbols:r.activeSymbols,commonP:r.commonP,arms:{}};for(const [k,R]of Object.entries(r.arms)){const w={alignment:R.alignment};for(const f of ['H','V','joint']){const z=R[f];w[f]={totalSlots:z.totalSlots,totalWindows:z.totalWindows,readableSlots:z.readableSlots,fullyActiveSlots:z.fullyActiveSlots,readableWindows:z.readableWindows,activeWindows:z.activeWindows,fragments:z.fragments};}x.arms[k]=w;}return x;}),slots=((function exposure(T,lines){
 const R={H:new Map,V:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return [];n--}else if(!n)s+=c}return n?[]:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}

 const letters=new Set(T.join(''));if(T.length!==4||letters.size===0)throw Error('training contract');
 const ids=[...R.H.keys()].filter(n=>R.V.has(n)).sort((a,b)=>a-b);
 const out={activeSymbols:letters.size,commonP:ids.length,arms:{}};
 const score=(M,A)=>{M.totalSlots+=A.length;M.totalWindows+=Math.max(0,A.length-3);for(const w of A)if(w!==null){M.readableSlots++;M.readableGlyphOccurrences+=w.length;const n=[...w].filter(c=>letters.has(c)).length;M.activeGlyphOccurrences+=n;if(n===w.length)M.fullyActiveSlots++;}
 for(let i=0;i+3<A.length;i++){const ws=A.slice(i,i+4);if(ws.some(v=>v===null))continue;M.readableWindows++;if(ws.every(w=>[...w].every(c=>letters.has(c))))M.activeWindows++;}
 let longest=0,run=0;for(const w of A){if(w!==null&&[...w].every(c=>letters.has(c)))run++;else run=0;longest=Math.max(longest,run);}M.maxActiveRun=Math.max(M.maxActiveRun,longest);};
 const cell=()=>({totalSlots:0,totalWindows:0,readableSlots:0,readableGlyphOccurrences:0,activeGlyphOccurrences:0,fullyActiveSlots:0,readableWindows:0,activeWindows:0,maxActiveRun:0,fragments:0});
 for(const bang of [false,true]){
 const normal=(c)=>bang?/^[a-z!]+$/.test(c)&&/[a-z]/.test(c)?c.replace(/!/g,''):null:/^[a-z]+$/.test(c)?c:null;
 const Z={H:cell(),V:cell(),joint:cell(),alignment:{rowStructureExcluded:0,fragmentsCompared:0,fragmentsShapeExcluded:0,bothReadable:0,bothReadableDifferent:0,oneReadable:0,neitherReadable:0}};
 for(const row of ids){const h=R.H.get(row),v=R.V.get(row);for(const [k,F]of [['H',h],['V',v]])for(const L of F){Z[k].fragments++;score(Z[k],L.map(normal));}
 if(h.length!==v.length){Z.alignment.rowStructureExcluded++;continue;}
 for(let i=0;i<h.length;i++){if(h[i].length!==v[i].length){Z.alignment.fragmentsShapeExcluded++;continue;}
 Z.alignment.fragmentsCompared++;Z.joint.fragments++;
 const left=h[i].map(normal),right=v[i].map(normal),slots=[];
 for(let j=0;j<left.length;j++){const a=left[j],b=right[j];if(a!==null&&b!==null){Z.alignment.bothReadable++;if(a===b){slots.push(a);continue;}Z.alignment.bothReadableDifferent++;}
 else if(a!==null||b!==null)Z.alignment.oneReadable++;else Z.alignment.neitherReadable++;
 slots.push(null);}
 score(Z.joint,slots);
 }}
 const a=Z.alignment;if(a.bothReadable+a.oneReadable+a.neitherReadable!==Z.joint.totalSlots||a.bothReadable-a.bothReadableDifferent!==Z.joint.readableSlots)throw Error('conservative alignment coverage decomposition');
 out.arms[bang?'bang':'strict']=Z;
 }
 return out;
})),upper=((function expansion(T,lines){
 const R={H:new Map,V:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return [];n--}else if(!n)s+=c}return n?[]:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}

 const active=new Set(T.join('')),out={active:active.size,arms:{}},row=[...R.H.keys()].filter(n=>R.V.has(n));
 for(const bang of [false,true]){
 const norm=t=>(bang?/^[a-z!]+$/.test(t)&&/[a-z]/.test(t):/^[a-z]+$/.test(t))?t.replace(/!/g,''):null;
 const F=[];for(const i of row){const h=R.H.get(i),v=R.V.get(i);if(h.length!==v.length)continue;
 for(let j=0;j<h.length;j++)if(h[j].length===v[j].length){F.push(h[j].map((s,k)=>{const p=norm(s),q=norm(v[j][k]);return p!==null&&p===q?p:null;}));}}
 const inactive=[...new Set(F.flat().filter(Boolean).join(''))].filter(s=>!active.has(s)).sort(),n=inactive.length;
 const key=bang?'bang':'strict';if(n>15){out.arms[key]={inactive:n,status:'cap'};continue;}
 const W=new Int32Array(1<<n),Q=new Int32Array(1<<n),where=new Map(inactive.map((s,i)=>[s,i]));let words=0,windows=0;
 const mask=t=>[...t].reduce((a,s)=>a|(where.has(s)?1<<where.get(s):0),0);
 for(const L of F){for(const w of L)if(w!==null){W[mask(w)]++;words++;}for(let i=0;i+3<L.length;i++){
 const d=L.slice(i,i+4);if(d.some(w=>w===null))continue;Q[mask(d.join(''))]++;windows++;}}
 for(let bit=0;bit<n;bit++)for(let m=0;m<W.length;m++)if((m&(1<<bit))>0){W[m]+=W[m^(1<<bit)];Q[m]+=Q[m^(1<<bit)];}
 if(W[W.length-1]!==words||Q[Q.length-1]!==windows)throw Error('full support does not yield all eligible positions');
 const budget=Array.from({length:n+1},()=>({sets:0,bestWords:0,bestWindows:0,wordMaximizers:0,windowMaximizers:0,maximizersOfBoth:0}));
 const pc=new Uint8Array(W.length);for(let m=0;m<W.length;m++){if(m)pc[m]=pc[m>>1]+(m&1);const r=budget[pc[m]];r.sets++;if(W[m]>r.bestWords){r.bestWords=W[m];r.wordMaximizers=0;}if(Q[m]>r.bestWindows){r.bestWindows=Q[m];r.windowMaximizers=0;}r.wordMaximizers+=+(W[m]===r.bestWords);r.windowMaximizers+=+(Q[m]===r.bestWindows);}
 for(let m=0;m<W.length;m++){const r=budget[pc[m]];r.maximizersOfBoth+=+(W[m]===r.bestWords&&Q[m]===r.bestWindows);}
 out.arms[key]={inactive:n,agreedWords:words,agreedWindows:windows,budget,status:'complete'};
 }return out;
}));
const e=R(pages.f75r).filter(z=>z.words.length===2).flatMap(z=>z.words),train=pb(pages.f75r).l,arms={};
for(const [t,p]of [['strict',ps],['bang',pb]])for(const [s,f]of [['strict',fs0],['bang',fb]]){const q=p(pages.f75r);if(q.l.join('.')!==train.join('.'))throw Error('fixed training profile changed');arms[t+'_'+s]=short({...f(q,e,pages,multi),Ptypes:q.ordinary.length});}
console.log(JSON.stringify({c409:arms,c414:crop(slots(train,pages.f75r)),c415:upper(train,pages.f75r)}));
