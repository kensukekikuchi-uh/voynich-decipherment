'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==6)throw Error('Usage: F75R F68R1 F68R2 F68R3');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const pages={};[["f75r",385,"da9713b3801545f6816559da7f0245a37ba08df9f843c8ed02a2ea29fe7941fd"],["f68r1",247,"f490e912bbdcba15ff2761542fc7c1bffe02aa0b33586182a9066016b85e8583"],["f68r2",271,"cfedf060b78c679f766a23ab75669295c212a234f6052d763bc7e94b5176ecb4"],["f68r3",215,"1c056773e6976aaf3773dc540d06aa5030e008a63ac8282884bd9a352bfbd22b"]].forEach(([k,n,d],j)=>{const L=fs.readFileSync(process.argv[j+2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');if(L.length!==n||sha(L.join('\n')+'\n')!==d)throw Error('wrong historical source: '+k);pages[k]=L;});
const source=(function matchedFourSource(lines){
 const R={H:{L:new Map,P:new Map},V:{L:new Map,P:new Map}};let own;
 function body(s){let clean='',dep=0;for(const c of s){if(c==='{'){if(!dep++)clean+='#'}else if(c==='}'){if(!dep)return [];dep--}else if(!dep)clean+=c}return dep?[]:clean.split('.').slice(1,-1).filter(x=>/^[a-z!]+$/.test(x)&&/[a-z]/.test(x)).map(x=>x.replace(/!/g,''))}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const a=l.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!a)continue;const m=R[a[3]][a[1]],i=+a[2],s=a[4];if(m.has(i))throw Error('duplicate row');if(a[1]==='P'){own=body(s);m.set(i,own)}else{const v=s.replace(/\{[^{}]*\}/g,'').trim(),parts=v.endsWith('=')?v.slice(0,-1).split('.'):[];m.set(i,parts.length&&parts.every(w=>/^[a-z!]+$/.test(w)&&/[a-z]/.test(w))?parts.map(w=>w.replace(/!/g,'')):null)}}else if(own)own.push(...body(l))}
 for(const x of [R.H,R.V])if(x.L.size!==7||x.P.size!==46)throw Error('unexpected layout');const l=[...R.H.L].sort(([a],[b])=>a-b).filter(([i,w])=>w?.length===1&&R.V.L.get(i)?.length===1&&w[0]===R.V.L.get(i)[0]).map(([,w])=>w[0]);if(l.length!==4||new Set(l).size!==4)throw Error('not four types');
 const ordinary=new Set;for(const [i,ws]of R.H.P){const v=new Set(R.V.P.get(i)??[]);for(const w of ws)if(v.has(w))ordinary.add(w)}
 const sig=s=>Object.values([...s].reduce((a,c)=>{a[c]=(a[c]||0)+1;return a},Object.create(null))).sort((a,b)=>a-b).join(',');
 const typeShape=l.map(sig),pool=typeShape.map(z=>[...ordinary].filter(w=>!l.includes(w)&&sig(w)===z).sort());
 return {l,ordinary:[...ordinary]}
});
const entry=(function selectEntries(lines){const r={H:new Map(),V:new Map()};for(const l of lines){const m=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const n=+m[1],a=r[m[2]],s=m[3].replace(/\{[^{}]*\}/g,'').trim();if(a.has(n))throw Error('duplicate');const w=s.endsWith('=')?s.slice(0,-1).split('.'):[];a.set(n,w.length&&w.every(t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t))?w.map(t=>t.replace(/!/g,'')):null)}if(r.H.size!==7||r.V.size!==7)throw Error('layout');const held=[...r.H].filter(([i,a])=>a&&a.join('.')===r.V.get(i)?.join('.')).sort((a,b)=>a[0]-b[0]).map(([id,words])=>({id,words}));if(held.filter(q=>q.words.length===1).length!==4||held.filter(q=>q.words.length===2).length!==2||held.length!==6)throw Error('layout');return held});
const cover=(function robust(T,L,P){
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
});
const run=(function collectPanels(Q,extra,pages,cover){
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
});
const q=source(pages.f75r),extras=entry(pages.f75r).filter(x=>x.words.length===2).flatMap(x=>x.words);console.log(JSON.stringify(run(q,extras,pages,cover)));
