'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==7)throw Error('Usage: F75R F68R1 F68R2 F68R3 MACER_JSON');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const pages={};[["f75r",385,"da9713b3801545f6816559da7f0245a37ba08df9f843c8ed02a2ea29fe7941fd"],["f68r1",247,"f490e912bbdcba15ff2761542fc7c1bffe02aa0b33586182a9066016b85e8583"],["f68r2",271,"cfedf060b78c679f766a23ab75669295c212a234f6052d763bc7e94b5176ecb4"],["f68r3",215,"1c056773e6976aaf3773dc540d06aa5030e008a63ac8282884bd9a352bfbd22b"]].forEach(([k,n,d],j)=>{const L=fs.readFileSync(process.argv[j+2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');if(L.length!==n||sha(L.join('\n')+'\n')!==d)throw Error('wrong historical source: '+k);pages[k]=L;});
const raw=fs.readFileSync(process.argv[6]);if(raw.length!==127299||sha(raw)!=='652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6')throw Error('wrong edition bytes');
const words=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replace(/v/g,'u').replace(/j/g,'i').match(/[a-z]+/g)||[];
const rows=JSON.parse(raw.toString('utf8')).chapters.map(ch=>{let n=words(ch.name);if(n[0]==='de')n.shift();if(n.length!==1)throw Error('not one name');return {name:n[0],body:words(ch.text.split('About this digital edition')[0]).slice(1)}});if(rows.length!==77||rows.reduce((a,x)=>a+x.body.length,0)!==13901)throw Error('edition schema');
const s0=(function matchedFourSource(lines){
 const R={H:{L:new Map,P:new Map},V:{L:new Map,P:new Map}};let own;
 function body(s){let clean='',dep=0;for(const c of s){if(c==='{'){if(!dep++)clean+='#'}else if(c==='}'){if(!dep)return [];dep--}else if(!dep)clean+=c}return dep?[]:clean.split('.').slice(1,-1).filter(x=>/^[a-z!]+$/.test(x)&&/[a-z]/.test(x)).map(x=>x.replace(/!/g,''))}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const a=l.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!a)continue;const m=R[a[3]][a[1]],i=+a[2],s=a[4];if(m.has(i))throw Error('duplicate row');if(a[1]==='P'){own=body(s);m.set(i,own)}else{const v=s.replace(/\{[^{}]*\}/g,'').trim(),parts=v.endsWith('=')?v.slice(0,-1).split('.'):[];m.set(i,parts.length&&parts.every(w=>/^[a-z!]+$/.test(w)&&/[a-z]/.test(w))?parts.map(w=>w.replace(/!/g,'')):null)}}else if(own)own.push(...body(l))}
 for(const x of [R.H,R.V])if(x.L.size!==7||x.P.size!==46)throw Error('unexpected layout');const l=[...R.H.L].sort(([a],[b])=>a-b).filter(([i,w])=>w?.length===1&&R.V.L.get(i)?.length===1&&w[0]===R.V.L.get(i)[0]).map(([,w])=>w[0]);if(l.length!==4||new Set(l).size!==4)throw Error('not four types');
 const ordinary=new Set;for(const [i,ws]of R.H.P){const v=new Set(R.V.P.get(i)??[]);for(const w of ws)if(v.has(w))ordinary.add(w)}
 const sig=s=>Object.values([...s].reduce((a,c)=>{a[c]=(a[c]||0)+1;return a},Object.create(null))).sort((a,b)=>a-b).join(',');
 const typeShape=l.map(sig),pool=typeShape.map(z=>[...ordinary].filter(w=>!l.includes(w)&&sig(w)===z).sort());
 return {l,ordinary:[...ordinary]}
});
const L0=(function selectEntries(lines){const r={H:new Map(),V:new Map()};for(const l of lines){const m=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const n=+m[1],a=r[m[2]],s=m[3].replace(/\{[^{}]*\}/g,'').trim();if(a.has(n))throw Error('duplicate');const w=s.endsWith('=')?s.slice(0,-1).split('.'):[];a.set(n,w.length&&w.every(t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t))?w.map(t=>t.replace(/!/g,'')):null)}if(r.H.size!==7||r.V.size!==7)throw Error('layout');const held=[...r.H].filter(([i,a])=>a&&a.join('.')===r.V.get(i)?.join('.')).sort((a,b)=>a[0]-b[0]).map(([id,words])=>({id,words}));if(held.filter(q=>q.words.length===1).length!==4||held.filter(q=>q.words.length===2).length!==2||held.length!==6)throw Error('layout');return held});
const f68=(function collectPanels(Q,extra,pages,cover){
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
 const types=[...new Set(common)];seen[k]=types;E.push(...types);const x=cover(Q.l,[],types).P;
 out[k]={category:kind,headers:[m.H.size,m.V.size],commonNumbers:both.length,bothReadable:eligible,commonWords:common.length,wordTypes:types.length,repeatedOccurrences:common.length-types.length,knownActiveTypes:x.eligibles,pairSupport:x.support}; 
 }
 const all=[...new Set(E)], old=[...new Set([...Q.ordinary,...extra])];
 const merged=cover(Q.l,[],[...old,...all]).P;
 return {privateInventory:seen,panels:out,allPanelTypes:all.length,typesAlreadyInF75Control:all.filter(w=>old.includes(w)).length,mergedFullyExposed:merged.eligibles,mergedPairSupport:merged.support,threshold1:merged.r1,threshold2:merged.r2,threshold3:merged.r3};
});
const support=(function robust(T,L,P){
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
const partitionPairs=(function partitionPairs(T,G,maps){
 const a=new Set(T.join('')),ABC='abcdefghijklmnopqrstuvwxyz',M=new Map,output={};
 for(const g of G){
  const distinct=[...new Set(g.words)].filter(w=>!T.includes(w)&&[...w].every(c=>a.has(c))).sort(),q=distinct.length*(distinct.length-1)/2;
  if(q>10000){output[g.name]={eligible:distinct.length,pairs:q,status:'cap'};continue;}
  const r={eligible:distinct.length,pairs:q,sameSourceBagPairs:0,distinctSourceBagQueryPairs:0,queryPairsWithSingleton:0,singletonBucketsAcrossPairs:0,queryPairsFullySeparating:0,predictedPairOutcomesMin:null,predictedPairOutcomesMax:null,bestWorstRemaining:null,worstWorstRemaining:null}, reused=new Set;
  const code=w=>{if(M.has(w))return M.get(w);const ix=[...w].map(c=>c.charCodeAt(0)-97),enc=new Uint32Array(maps.length),by=new Map;
   for(let i=0;i<maps.length;i++){const h=ix.map(j=>ABC[maps[i][j]]).sort().join('');if(!by.has(h))by.set(h,by.size);enc[i]=by.get(h);}
   const a=[enc,by.size];M.set(w,a);return a};
  for(let i=0;i<distinct.length;i++)for(let j=i+1;j<distinct.length;j++){
   const x=distinct[i],y=distinct[j],a=[...x].sort().join(''),b=[...y].sort().join('');r.sameSourceBagPairs+=+(a===b);reused.add([a,b].sort().join('|'));
   const [c,cSize]=code(x),[d,dSize]=code(y),group=new Map;
   for(let k=0;k<maps.length;k++){const h=c[k]*dSize+d[k];group.set(h,(group.get(h)||0)+1);}
   let one=0,max=0;for(const n of group.values()){one+=+(n===1);max=Math.max(max,n);}
   r.queryPairsWithSingleton+=+(one>0);r.singletonBucketsAcrossPairs+=one;r.queryPairsFullySeparating+=+(max===1);
   r.predictedPairOutcomesMin=Math.min(group.size,r.predictedPairOutcomesMin??group.size);r.predictedPairOutcomesMax=Math.max(group.size,r.predictedPairOutcomesMax??group.size);
   r.bestWorstRemaining=Math.min(max,r.bestWorstRemaining??max);r.worstWorstRemaining=Math.max(max,r.worstWorstRemaining??max);}
  r.distinctSourceBagQueryPairs=reused.size;output[g.name]=r;
 }return output;
});
const triple=(function triples(T,G,keys){
 const A=new Set(T.join('')), alph='abcdefghijklmnopqrstuvwxyz',cache=new Map,out={}; 
 function project(w){if(cache.has(w))return cache.get(w);
   const ix=[...w].map(c=>c.charCodeAt(0)-97),enc=new Uint32Array(keys.length),b=new Map;
   for(let k=0;k<keys.length;k++){const s=ix.map(i=>alph[keys[k][i]]).sort().join('');if(!b.has(s))b.set(s,b.size);enc[k]=b.get(s)}
   const r=[enc,b.size];cache.set(w,r);return r;
 }
 for(const {name,words}of G){
   const W=[...new Set(words)].filter(w=>!T.includes(w)&&[...w].every(c=>A.has(c))).sort(),n=W.length;
   const count=n*(n-1)*(n-2)/6;if(count>10000){out[name]={fullyExposed:n,triples:count,status:'candidate-cap'};continue;}
   const successful=new Set,features=W.map(project);let separates=0,visited=0;
   for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)for(let k=j+1;k<n;k++){
    visited++;const [x]=features[i],[y,b]=features[j],[z,c]=features[k],sig=new Set;let okay=true;
    for(let h=0;h<keys.length;h++){const q=(x[h]*b+y[h])*c+z[h];if(sig.has(q)){okay=false;break;}sig.add(q);}
    if(okay){separates++;successful.add(i);successful.add(j);successful.add(k);}
   }
   if(visited!==count)throw Error('triple count');
   out[name]={fullyExposed:n,triples:count,fullySeparatingTriples:separates,typesInSeparatingTriples:successful.size,status:'scored'};
 }
 return out;
});
const entirely=(function unconstrained(T,L,P,SX){
 const A=[...new Set(T.join(''))].sort();if(!A.length||A.length>=26||T.length!==4||![...T,...L,...P,...SX].every(x=>/^[a-z]+$/.test(x)))throw Error('bounded type contract');const known=new Set(A),trained=new Set(T),pairs=[];
 for(let i=0;i<A.length;i++)for(let j=i+1;j<A.length;j++)pairs.push([i,j]);const D=A.length+pairs.length,cover=(1n<<BigInt(D))-1n;
 function measure(input){
 const words=[...new Set(input)].filter(w=>!trained.has(w)),eligible=words.filter(w=>[...w].every(c=>known.has(c))),supports=Array(D).fill(0), masks=eligible.map(w=>{const c=A.map(k=>w.split(k).length-1);let z=0n;const v=[...c.map(x=>x>0),...pairs.map(([i,j])=>c[i]!==c[j])];v.forEach((q,i)=>{if(q){supports[i]++;z|=1n<<BigInt(i)}});return z});
 const out={considered:words.length,fullyExposed:eligible.length,unexposed:words.length-eligible.length,presenceSupport:supports.slice(0,A.length).sort((a,b)=>a-b),differenceSupport:supports.slice(A.length).sort((a,b)=>a-b),uncoveredPresence:supports.slice(0,A.length).filter(x=>x===0).length,uncoveredDifferences:supports.slice(A.length).filter(x=>x===0).length,minimum:null,minimalSets:null,peakStates:null,status:'support-insufficient'};
 if(out.uncoveredPresence||out.uncoveredDifferences)return out;
 let Dp=new Map([[0n,[0,1n]]]);for(const x of masks){if(!x)continue;const next=new Map(Dp);
 for(const [s,[n,k]]of Dp){const v=s|x;if(v===s)continue;const y=next.get(v);if(!y||y[0]>n+1)next.set(v,[n+1,k]);else if(y[0]===n+1)next.set(v,[n+1,y[1]+k]);}
 if(next.size>100000){out.status='state-cap';return out;}Dp=next;
 }
 const r=Dp.get(cover);if(!r)throw Error('obligation graph not fully solved');out.minimum=r[0];out.minimalSets=r[1].toString();out.peakStates=Dp.size;out.status='solved';return out;
 }
 return {activeLetters:A.length,pairCount:pairs.length,P:measure(P),f75:measure([...P,...L]),all:measure([...P,...L,...SX])};
});
const r0=(function keysAndOneBag(T,dictionary,G){
 if(T.length!==4||new Set(T).size!==4||T.some(x=>!/^[a-z]{1,15}$/.test(x))||dictionary.length>1216||new Set(dictionary).size!==dictionary.length||dictionary.some(w=>!/^[a-z]+$/.test(w)))throw Error('fixed scope');
 const ABC='abcdefghijklmnopqrstuvwxyz';const counts=w=>{const r=new Uint8Array(26);for(const c of w)r[c.charCodeAt(0)-97]++;return r}, sigs=a=>Array.from(a).filter(Boolean).sort((x,y)=>x-y).join(','), bag=w=>[...w].sort().join('');
 const C=T.map(counts),sizes=C.map(sigs),pro=T.map(()=>null);let f=new Uint32Array(26);
 for(let i=0;i<4;i++){f=f.map((v,k)=>v*16+C[i][k]);pro[i]=sigs(f);}
 const stratum=new Map,active=[];for(let i=0;i<26;i++)if(f[i]){active.push(i);const z=stratum.get(f[i])??[];z.push(i);stratum.set(f[i],z)}
 const d=dictionary.map(w=>{const r=counts(w);return {w,r,s:sigs(r),b:bag(w)}});const ranges=sizes.map(s=>d.filter(x=>x.s===s)),vectors=new Map;
 let visits=0,tuples=0,bound=false;const sel=[];
 function walker(depth,v){
   if(depth===4){tuples++;vectors.set(sel.map(a=>a.b).join('|'),v);return}
   for(const t of ranges[depth]){if(sel.includes(t))continue;if(visits===10000000){bound=true;return}visits++;
     const next=v.map((a,i)=>a*16+t.r[i]);if(sigs(next)!==pro[depth])continue;
     sel.push(t);walker(depth+1,next);sel.pop();if(bound)return;
   }}
 walker(0,new Uint32Array(26));const factorial=n=>n<2?1:factorial(n-1)*n,maxPer=[...stratum.values()].reduce((a,g)=>a*factorial(g.length),1),pairs=vectors.size,theoretical=pairs*maxPer;
 const tally={visited:visits,literalMatches:tuples,orderedBagLists:pairs,activePerBag:maxPer,keys:null,complete:!bound};
 if(bound||theoretical>100000){tally.complete=false;return {status:bound?'branch-cap':'map-cap',tally,groups:null}}
 const maps=[],seen=new Set,relation=new Int8Array(26);relation.fill(-1);const R=[...stratum];
 function permute(left,at,cb){if(!left.length){cb(at);return;}for(let i=0;i<left.length;i++)permute(left.filter((_,j)=>i!==j),at.concat(left[i]),cb)}
 for(const v of vectors.values()){
   const target=new Map;for(let j=0;j<26;j++)if(v[j]){const g=target.get(v[j])??[];g.push(j);target.set(v[j],g)}
   function emit(k){if(k===R.length){const code=active.map(x=>relation[x]).join('.');if(!seen.has(code)){seen.add(code);maps.push(Int8Array.from(relation));}return}
    const [id,r]=R[k];permute(target.get(id),[],a=>{r.forEach((s,i)=>relation[s]=a[i]);emit(k+1)});
   }emit(0);
 }
 tally.keys=maps.length;if(tally.keys!==theoretical)throw Error('injective key partitions unexpectedly overlap');
 if(!maps.length)return {status:'no-fitted-maps',tally,groups:null};
 const cache=new Map,groups={};
 for(const g of G){const inputs=[...new Set(g.words)].filter(w=>!T.includes(w));if(inputs.some(w=>!/^[a-z]+$/.test(w))||Object.hasOwn(groups,g.name))throw Error('invalid group');
 const eligible=inputs.filter(w=>[...w].every(c=>f[c.charCodeAt(0)-97]>0));const m={types:inputs.length,eligible:eligible.length,unexposed:inputs.length-eligible.length,distinctBagMin:null,distinctBagMax:null,wordsWithSingletonBucket:0,singletonBucketTotal:0,wordsSeparatingAllKeys:0,bestWorstRemaining:null,worstWorstRemaining:null};
 for(const w of eligible){
   if(!cache.has(w)){
    const u=[...w].map(c=>c.charCodeAt(0)-97),b=new Map;
    for(const model of maps){const z=u.map(i=>ABC[model[i]]).sort().join('');b.set(z,(b.get(z)||0)+1);}
    let big=0,one=0;for(const z of b.values()){big=Math.max(big,z);one+=+(z===1)}
    cache.set(w,[b.size,big,one]);
   }
   const [n,b,o]=cache.get(w);m.distinctBagMin=Math.min(n,m.distinctBagMin??n);m.distinctBagMax=Math.max(n,m.distinctBagMax??n);m.wordsWithSingletonBucket+=+(o!==0);m.singletonBucketTotal+=o;m.wordsSeparatingAllKeys+=+(b===1);m.bestWorstRemaining=Math.min(b,m.bestWorstRemaining??b);m.worstWorstRemaining=Math.max(b,m.worstWorstRemaining??b);
 }
 groups[g.name]=m;
 }
 return {status:'scored',tally,groups,c411:partitionPairs(T,G.filter(x=>x.name==='P'||x.name==='union'),maps),c413:triple(T,[...G.filter(x=>x.name==='P'||x.name==='union'),{name:'f75',words:[...G.find(x=>x.name==='P').words,...G.find(x=>x.name==='L').words]}],maps)};
});
const q=s0(pages.f75r),L=L0(pages.f75r).filter(a=>a.words.length===2).flatMap(a=>a.words),Panels=f68(q,L,pages,support).privateInventory,SX=Object.values(Panels).flat(),groups=[{name:'L',words:L},{name:'P',words:q.ordinary},...Object.entries(Panels).map(([name,words])=>({name,words})),{name:'union',words:[...L,...q.ordinary,...SX]}];
const dict=[...new Set(rows.flatMap(x=>x.body))].map(w=>[w,sha('C385-reference-order-v1:'+w)]).sort((a,b)=>a[1]<b[1]?-1:a[1]>b[1]?1:a[0]<b[0]?-1:a[0]>b[0]?1:0).slice(0,1216).map(x=>x[0]);
const r=r0(q.l,dict,groups);if(!r.tally.complete||r.tally.keys!==44460||r.tally.literalMatches!==4121||r.tally.orderedBagLists!==3705)throw Error('known comparison ensemble did not reproduce');
console.log(JSON.stringify({c410:{status:r.status,tally:r.tally,groups:r.groups},c411:r.c411,c412:entirely(q.l,L,q.ordinary,SX),c413:r.c413}));
