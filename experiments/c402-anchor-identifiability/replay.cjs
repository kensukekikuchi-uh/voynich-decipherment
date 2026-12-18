'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==3)throw Error('Use fixed F75R');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const lines=fs.readFileSync(process.argv[2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
function canonical(lines){let rows=[],owner=false;for(const l of lines){if(/^\s*$/.test(l)||l.startsWith('#')){owner=false;continue}if(l.startsWith('<')){owner=false;const m=l.match(/^(<f75r\.([PL])\.\d+;[HV]>)(.*)$/);if(!m)continue;rows.push([m[1],m[3].trim()]);owner=m[2]==='P'}else if(owner)rows.push(['+',l.trim()])}return JSON.stringify(rows)+'\n'}



if(lines.length!==385||sha(canonical(lines))!=='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d')throw Error('wrong historic page canonical records');const source=(function matchedFourSource(lines){
 const R={H:{L:new Map,P:new Map},V:{L:new Map,P:new Map}};let own;
 function body(s){let clean='',dep=0;for(const c of s){if(c==='{'){if(!dep++)clean+='#'}else if(c==='}'){if(!dep)return [];dep--}else if(!dep)clean+=c}return dep?[]:clean.split('.').slice(1,-1).filter(x=>/^[a-z!]+$/.test(x)&&/[a-z]/.test(x)).map(x=>x.replace(/!/g,''))}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const a=l.match(/^<f75r\.([PL])\.(\d+);([HV])>\s*(.*)$/);if(!a)continue;const m=R[a[3]][a[1]],i=+a[2],s=a[4];if(m.has(i))throw Error('duplicate row');if(a[1]==='P'){own=body(s);m.set(i,own)}else{const v=s.replace(/\{[^{}]*\}/g,'').trim(),parts=v.endsWith('=')?v.slice(0,-1).split('.'):[];m.set(i,parts.length&&parts.every(w=>/^[a-z!]+$/.test(w)&&/[a-z]/.test(w))?parts.map(w=>w.replace(/!/g,'')):null)}}else if(own)own.push(...body(l))}
 for(const x of [R.H,R.V])if(x.L.size!==7||x.P.size!==46)throw Error('unexpected layout');const l=[...R.H.L].sort(([a],[b])=>a-b).filter(([i,w])=>w?.length===1&&R.V.L.get(i)?.length===1&&w[0]===R.V.L.get(i)[0]).map(([,w])=>w[0]);if(l.length!==4||new Set(l).size!==4)throw Error('not four types');
 const ordinary=new Set;for(const [i,ws]of R.H.P){const v=new Set(R.V.P.get(i)??[]);for(const w of ws)if(v.has(w))ordinary.add(w)}
 const sig=s=>Object.values([...s].reduce((a,c)=>{a[c]=(a[c]||0)+1;return a},Object.create(null))).sort((a,b)=>a-b).join(',');
 const typeShape=l.map(sig),pool=typeShape.map(z=>[...ordinary].filter(w=>!l.includes(w)&&sig(w)===z).sort());
 return {l,ordinary:[...ordinary]}
});
const select=(function selectEntries(lines){const r={H:new Map(),V:new Map()};for(const l of lines){const m=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const n=+m[1],a=r[m[2]],s=m[3].replace(/\{[^{}]*\}/g,'').trim();if(a.has(n))throw Error('duplicate');const w=s.endsWith('=')?s.slice(0,-1).split('.'):[];a.set(n,w.length&&w.every(t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t))?w.map(t=>t.replace(/!/g,'')):null)}if(r.H.size!==7||r.V.size!==7)throw Error('layout');const held=[...r.H].filter(([i,a])=>a&&a.join('.')===r.V.get(i)?.join('.')).sort((a,b)=>a[0]-b[0]).map(([id,words])=>({id,words}));if(held.filter(q=>q.words.length===1).length!==4||held.filter(q=>q.words.length===2).length!==2||held.length!==6)throw Error('layout');return held});
const a=(function anchors(T,L,P){
 if(T.length!==4||new Set(T).size!==4||![...T,...L,...P].every(x=>/^[a-z]+$/.test(x)))throw Error('scope');
 const A=[...new Set(T.join(''))].sort(), fit=new Set(T),active=new Set(A), groups=new Map(), pairs=[];
 const count=(w,c)=>w.split(c).length-1, f=n=>n<2?1n:BigInt(n)*f(n-1);
 for(const c of A){const z=T.map(w=>count(w,c)).join(',');if(!groups.has(z))groups.set(z,[]);groups.get(z).push(c)}
 for(const g of groups.values())for(let i=0;i<g.length;i++)for(let j=i+1;j<g.length;j++)pairs.push([g[i],g[j]]);
 const max=(1n<<BigInt(pairs.length))-1n, pop=m=>m.toString(2).split('').filter(t=>t==='1').length;
 function tier(words){
  const c=words.filter(w=>!fit.has(w));const exposed=c.filter(w=>[...w].every(x=>active.has(x)));const only=[...new Set(exposed)];
  const masks=only.map(w=>pairs.reduce((a,[x,y],i)=>a|(count(w,x)!==count(w,y)?1n<<BigInt(i):0n),0n));
  const union=masks.reduce((a,b)=>a|b,0n);
  const k={slots:words.length,excludedFitCopies:words.length-c.length,exposedSlots:exposed.length,unexposedSlots:c.length-exposed.length,exposedDistinctTypes:only.length,distinguishingTypes:masks.filter(Boolean).length,distinctNonzeroCoverageMasks:new Set(masks.filter(Boolean)).size,coveredPairs:pop(union),uncoveredPairs:pairs.length-pop(union),minimum:null,minimalSets:null,states:null,reason:'uncovered-pairs'};
  if(union!==max)return k;
  let dp=new Map([[0n,[0,1n]]]);for(const m of masks){if(!m)continue;const copy=new Map(dp);for(const [z,[size,ways]]of dp){const v=z|m;const cur=copy.get(v);if(!cur||size+1<cur[0])copy.set(v,[size+1,ways]);else if(size+1===cur[0])copy.set(v,[cur[0],cur[1]+ways]);}if(copy.size>100000){k.reason='state-cap';return k}dp=copy}
  const F=dp.get(max);if(!F)throw Error('inconsistent coverage');k.reason='solvable';k.minimum=F[0];k.minimalSets=F[1].toString();k.states=dp.size;return k}
 return {active:A.length,groups:groups.size,nontrivialGroups:[...groups.values()].map(g=>g.length).filter(n=>n>1).sort((a,b)=>a-b),symmetricPairs:pairs.length,conditionalKeys:[...groups.values()].reduce((a,g)=>a*f(g.length),1n).toString(),L:tier(L),P:tier([...new Set(P)]),combined:tier([...new Set([...L,...P])])};
});
const b=(function robust(T,L,P){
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
const items=source(lines),L=select(lines).filter(e=>e.words.length===2).flatMap(e=>e.words);console.log(JSON.stringify({c402:a(items.l,L,items.ordinary),c403:b(items.l,L,items.ordinary)}));
