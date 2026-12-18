'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==3)throw Error('Use fixed F75R');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const lines=fs.readFileSync(process.argv[2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');
function canonical(lines){let rows=[],owner=false;for(const l of lines){if(/^\s*$/.test(l)||l.startsWith('#')){owner=false;continue}if(l.startsWith('<')){owner=false;const m=l.match(/^(<f75r\.([PL])\.\d+;[HV]>)(.*)$/);if(!m)continue;rows.push([m[1],m[3].trim()]);owner=m[2]==='P'}else if(owner)rows.push(['+',l.trim()])}return JSON.stringify(rows)+'\n'}



if(lines.length!==385||sha(canonical(lines))!=='371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d')throw Error('wrong historic page canonical records');const e=(function selectEntries(lines){const r={H:new Map(),V:new Map()};for(const l of lines){const m=l.match(/^<f75r\.L\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const n=+m[1],a=r[m[2]],s=m[3].replace(/\{[^{}]*\}/g,'').trim();if(a.has(n))throw Error('duplicate');const w=s.endsWith('=')?s.slice(0,-1).split('.'):[];a.set(n,w.length&&w.every(t=>/^[a-z!]+$/.test(t)&&/[a-z]/.test(t))?w.map(t=>t.replace(/!/g,'')):null)}if(r.H.size!==7||r.V.size!==7)throw Error('layout');const held=[...r.H].filter(([i,a])=>a&&a.join('.')===r.V.get(i)?.join('.')).sort((a,b)=>a[0]-b[0]).map(([id,words])=>({id,words}));if(held.filter(q=>q.words.length===1).length!==4||held.filter(q=>q.words.length===2).length!==2||held.length!==6)throw Error('layout');return held});
const cover=((function unsegmentedExposure(T,lines){
 const R={H:new Map,V:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return [];n--}else if(!n)s+=c}return n?[]:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}

 const active=new Set(T.join('')),out={active:active.size,arms:{}},row=[...R.H.keys()].filter(n=>R.V.has(n)),K=[4,8,12,16,20];
 for(const bang of [false,true]){
 const norm=t=>(bang?/^[a-z!]+$/.test(t)&&/[a-z]/.test(t):/^[a-z]+$/.test(t))?t.replace(/!/g,''):null;
 const C=[];for(const i of row){const h=R.H.get(i),v=R.V.get(i);if(h.length!==v.length)continue;
 for(let j=0;j<h.length;j++)if(h[j].length===v[j].length){let letters=[],owners=[];
   for(const [k,w]of h[j].entries()){const a=norm(w),b=norm(v[j][k]);if(a===null||a!==b){if(letters.length)C.push([letters,owners]);letters=[];owners=[];continue;}
     for(const t of a){letters.push(t);owners.push(k);}
   }if(letters.length)C.push([letters,owners]);}}
 const missing=[...new Set(C.flatMap(([l])=>l.filter(t=>!active.has(t))))], group=Object.fromEntries(K.map(k=>[k,{possible:0,possibleCrossBoundary:0,fullyActive:0,fullyActiveCrossBoundary:0,maxWithOne:null,maximizingOneSymbolChoices:null}]));
 const score=(extra,write)=>{const A=K.map(()=>0);let max=0;
 for(const[t,owner]of C){const bad=[0];let run=0;for(const x of t){const good=active.has(x)||x===extra;bad.push(bad[bad.length-1]+ +!good);run=good?run+1:0;max=Math.max(max,run)}
 for(let j=0;j<K.length;j++){const k=K[j];for(let i=0;i+k<=t.length;i++){const cross=owner[i]!==owner[i+k-1],good=bad[i+k]===bad[i];A[j]+=+good;if(write){const g=group[k];g.possible++;g.possibleCrossBoundary+=+cross;g.fullyActive+=+good;g.fullyActiveCrossBoundary+=+(good&&cross)}}}}
 return {n:A,run:max};}
 const base=score(null,true);const one=missing.map(x=>score(x,false));let longest=null,longestCount=null;
 if(one.length){longest=Math.max(...one.map(x=>x.run));longestCount=one.filter(x=>x.run===longest).length;for(let j=0;j<K.length;j++){const g=group[K[j]],n=Math.max(...one.map(x=>x.n[j]));g.maxWithOne=n;g.maximizingOneSymbolChoices=one.filter(x=>x.n[j]===n).length;}}
 out.arms[bang?'bang':'strict']={chunks:C.length,observedInactive:missing.length,longestAgreedCharacters:Math.max(0,...C.map(([x])=>x.length)),longestActiveCharacters:base.run,longestWithOne:longest,longestMaximizingChoices:longestCount,spans:group};
 }return out;
}));
const fixed=(function segmentation(lines){
 const R={H:new Map,V:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return [];n--}else if(!n)s+=c}return n?[]:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}

 const rows=[...R.H.keys()].filter(k=>R.V.has(k)).sort((a,b)=>a-b),out={commonP:rows.length,arms:{}};
 const start=()=>({pairs:0,enoughCells:0,eligibleEndpointPairs:0,identicalEndpointPairs:0,allInteriorCellsReadable:0,identicalInnerStreams:0,nonidenticalInnerStreams:0,sameCuts:0,differentCuts:0,differentCutTotalsH:0,differentCutTotalsV:0,uniqueCutsSumH:0,uniqueCutsSumV:0,totalSymmetricDifferenceCuts:0,maxSymmetricDifferenceCuts:0});
 for(const bang of [false,true]){
 const norm=w=> (bang?/^[a-z!]+$/.test(w)&&/[a-z]/.test(w):/^[a-z]+$/.test(w))?w.replace(/!/g,''):null;
 const out0={rowStructureUnavailable:0,equalCells:start(),differentCells:start()};
 for(const i of rows){const h=R.H.get(i),v=R.V.get(i);if(h.length!==v.length){out0.rowStructureUnavailable++;continue;}
 for(let p=0;p<h.length;p++){const A=h[p],B=v[p],z=A.length===B.length?out0.equalCells:out0.differentCells;z.pairs++;
 if(A.length<3||B.length<3)continue;z.enoughCells++;
 const hx=[norm(A[0]),norm(A[A.length-1])],vx=[norm(B[0]),norm(B[B.length-1])];if([...hx,...vx].some(x=>x===null))continue;z.eligibleEndpointPairs++;
 if(hx[0]!==vx[0]||hx[1]!==vx[1])continue;z.identicalEndpointPairs++;
 const x=A.slice(1,-1).map(norm),y=B.slice(1,-1).map(norm);if([...x,...y].some(x=>x===null))continue;
 z.allInteriorCellsReadable++;if(x.join('')!==y.join('')){z.nonidenticalInnerStreams++;continue;}z.identicalInnerStreams++;
 function cuts(L){let n=0;const s=new Set;for(let i=0;i+1<L.length;i++){n+=L[i].length;s.add(n)}return s}
 const U=cuts(x),V=cuts(y),lo=[...U].filter(q=>!V.has(q)).length,ro=[...V].filter(q=>!U.has(q)).length,m=lo+ro;
 if(m){z.differentCuts++;z.differentCutTotalsH+=U.size;z.differentCutTotalsV+=V.size;z.uniqueCutsSumH+=lo;z.uniqueCutsSumV+=ro;z.totalSymmetricDifferenceCuts+=m;z.maxSymmetricDifferenceCuts=Math.max(z.maxSymmetricDifferenceCuts,m);}else z.sameCuts++;
 }}
 out.arms[bang?'bang':'strict']=out0;
 }return out;
});
const flexible=(function internalAnchors(lines){
 const R={H:new Map,V:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return [];n--}else if(!n)s+=c}return n?[]:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}

 const rows=[...R.H.keys()].filter(k=>R.V.has(k)).sort((a,b)=>a-b),out={commonP:rows.length,arms:{}};
 const empty=()=>({fragments:0,tooFewAnchors:0,crossingAnchorOrder:0,anchoredFragments:0,intervals:0,bothEmpty:0,oneEmpty:0,nonemptyUnreadable:0,exactStreams:0,unequalStreams:0,sameCuts:0,differentCuts:0,changedCutTotalsH:0,changedCutTotalsV:0,nonSharedHCuts:0,nonSharedVCuts:0,nonSharedTotal:0});
 for(const bang of [false,true]){
 const norm=w=>(bang?/^[a-z!]+$/.test(w)&&/[a-z]/.test(w):/^[a-z]+$/.test(w))?w.replace(/!/g,''):null;
 const stats={rowCountMismatch:0,equalCells:empty(),unequalCells:empty()};
 function singletonPositions(words){const a=new Map();for(const[i,w]of words.entries()){if(w===null)continue;if(a.has(w))a.set(w,-1);else a.set(w,i);}return a}
 for(const row of rows){const H=R.H.get(row),V=R.V.get(row);if(H.length!==V.length){stats.rowCountMismatch++;continue;}
 for(let i=0;i<H.length;i++){
   const h=H[i].map(norm),v=V[i].map(norm),z=h.length===v.length?stats.equalCells:stats.unequalCells;z.fragments++;
   const p=singletonPositions(h),q=singletonPositions(v),links=[];for(const[w,j]of p)if(j>=0&&q.get(w)>=0)links.push([j,q.get(w)]);
   if(links.length<2){z.tooFewAnchors++;continue;}links.sort((a,b)=>a[0]-b[0]);
   if(links.some((a,j)=>j>0&&a[1]<=links[j-1][1])){z.crossingAnchorOrder++;continue;}z.anchoredFragments++;
   for(let j=1;j<links.length;j++){
     z.intervals++;const lo=links[j-1],hi=links[j],A=h.slice(lo[0]+1,hi[0]),B=v.slice(lo[1]+1,hi[1]);
     if(!A.length&&!B.length){z.bothEmpty++;continue;}if(!A.length||!B.length){z.oneEmpty++;continue;}if(A.includes(null)||B.includes(null)){z.nonemptyUnreadable++;continue;}
     if(A.join('')!==B.join('')){z.unequalStreams++;continue;}z.exactStreams++;
     const cuts=w=>{const s=new Set;let c=0;for(let i=0;i+1<w.length;i++){c+=w[i].length;s.add(c)}return s};
     const a=cuts(A),b=cuts(B),x=[...a].filter(k=>!b.has(k)).length,y=[...b].filter(k=>!a.has(k)).length;
     if(x+y){z.differentCuts++;z.changedCutTotalsH+=a.size;z.changedCutTotalsV+=b.size;z.nonSharedHCuts+=x;z.nonSharedVCuts+=y;z.nonSharedTotal+=x+y;}else z.sameCuts++;
   }
 }}
 for(const z of [stats.equalCells,stats.unequalCells]){
 if(z.fragments!==z.tooFewAnchors+z.crossingAnchorOrder+z.anchoredFragments||z.intervals!==z.bothEmpty+z.oneEmpty+z.nonemptyUnreadable+z.exactStreams+z.unequalStreams||z.exactStreams!==z.sameCuts+z.differentCuts)throw Error('partition mismatch');
 }
 out.arms[bang?'bang':'strict']=stats;
 }return out;
});
const pair=(function internalAnchors(lines){
 const R={H:new Map,V:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return [];n--}else if(!n)s+=c}return n?[]:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}

 const internal={strict:[],bang:[]};const rows=[...R.H.keys()].filter(k=>R.V.has(k)).sort((a,b)=>a-b),out={commonP:rows.length,arms:{}};
 const empty=()=>({fragments:0,tooFewAnchors:0,crossingAnchorOrder:0,anchoredFragments:0,intervals:0,bothEmpty:0,oneEmpty:0,nonemptyUnreadable:0,exactStreams:0,unequalStreams:0,sameCuts:0,differentCuts:0,changedCutTotalsH:0,changedCutTotalsV:0,nonSharedHCuts:0,nonSharedVCuts:0,nonSharedTotal:0});
 for(const bang of [false,true]){
 const norm=w=>(bang?/^[a-z!]+$/.test(w)&&/[a-z]/.test(w):/^[a-z]+$/.test(w))?w.replace(/!/g,''):null;
 const stats={rowCountMismatch:0,equalCells:empty(),unequalCells:empty()};
 function singletonPositions(words){const a=new Map();for(const[i,w]of words.entries()){if(w===null)continue;if(a.has(w))a.set(w,-1);else a.set(w,i);}return a}
 for(const row of rows){const H=R.H.get(row),V=R.V.get(row);if(H.length!==V.length){stats.rowCountMismatch++;continue;}
 for(let i=0;i<H.length;i++){
   const h=H[i].map(norm),v=V[i].map(norm),z=h.length===v.length?stats.equalCells:stats.unequalCells;z.fragments++;
   const p=singletonPositions(h),q=singletonPositions(v),links=[];for(const[w,j]of p)if(j>=0&&q.get(w)>=0)links.push([j,q.get(w)]);
   if(links.length<2){z.tooFewAnchors++;continue;}links.sort((a,b)=>a[0]-b[0]);
   if(links.some((a,j)=>j>0&&a[1]<=links[j-1][1])){z.crossingAnchorOrder++;continue;}z.anchoredFragments++;
   for(let j=1;j<links.length;j++){
     z.intervals++;const lo=links[j-1],hi=links[j],A=h.slice(lo[0]+1,hi[0]),B=v.slice(lo[1]+1,hi[1]);
     if(!A.length&&!B.length){z.bothEmpty++;continue;}if(!A.length||!B.length){z.oneEmpty++;continue;}if(A.includes(null)||B.includes(null)){z.nonemptyUnreadable++;continue;}
     if(A.join('')!==B.join('')){z.unequalStreams++;continue;}z.exactStreams++;
     const cuts=w=>{const s=new Set;let c=0;for(let i=0;i+1<w.length;i++){c+=w[i].length;s.add(c)}return s};
     const a=cuts(A),b=cuts(B),x=[...a].filter(k=>!b.has(k)).length,y=[...b].filter(k=>!a.has(k)).length;
     if(x+y){internal[bang?"bang":"strict"].push({H:A,V:B});z.differentCuts++;z.changedCutTotalsH+=a.size;z.changedCutTotalsV+=b.size;z.nonSharedHCuts+=x;z.nonSharedVCuts+=y;z.nonSharedTotal+=x+y;}else z.sameCuts++;
   }
 }}
 for(const z of [stats.equalCells,stats.unequalCells]){
 if(z.fragments!==z.tooFewAnchors+z.crossingAnchorOrder+z.anchoredFragments||z.intervals!==z.bothEmpty+z.oneEmpty+z.nonemptyUnreadable+z.exactStreams+z.unequalStreams||z.exactStreams!==z.sameCuts+z.differentCuts)throw Error('partition mismatch');
 }
 out.arms[bang?'bang':'strict']=stats;
 }return internal;
});
const glue=(function cutPossibilities(pairs,labels){
 const type=()=>({configurations:0,singleWordStarts:0,multiWordStarts:0,singleLabelTrials:0,multiLabelTrials:0,singleMatchPositions:0,multiMatchPositions:0}),T={intervals:pairs.length,cappedIntervals:0,recombinedIntervalsWithAnyAlternative:0,observedH:type(),observedV:type(),unobserved:type()};
 const sorted=(a)=>a.sort((x,y)=>x-y),cut=L=>{let n=0;const q=[];for(let i=0;i+1<L.length;i++){n+=L[i].length;q.push(n)}return q};
 function score(v,X){X.configurations++;X.singleWordStarts+=v.length;X.multiWordStarts+=Math.max(0,v.length-1);
 for(const y of labels){let d=Math.max(0,v.length-y.length+1),n=0;for(let j=0;j<d;j++)if(y.every((w,k)=>v[j+k]===w))n++;if(y.length===1){X.singleLabelTrials+=d;X.singleMatchPositions+=n}else{X.multiLabelTrials+=d;X.multiMatchPositions+=n}}}
 for(const {H,V}of pairs){if([H,V].some(L=>!L.length||L.some(w=>!/^[a-z]+$/.test(w)))||H.join('')!==V.join(''))throw Error('not an exact shared stream');
 const x=cut(H),y=cut(V),key=x.join('.'),z=y.join('.');if(key===z)throw Error('no attested segmentation alternatives');score(H,T.observedH);score(V,T.observedV);
 const core=x.filter(k=>y.includes(k)),choice=[...x.filter(k=>!y.includes(k)),...y.filter(k=>!x.includes(k))];if(choice.length>12){T.cappedIntervals++;continue;}
 const stream=H.join('');let alternatives=0;
 for(let a=0;a<2**choice.length;a++){const cuts=sorted([...core,...choice.filter((k,i)=>a&(1<<i))]),id=cuts.join('.');if(id===key||id===z)continue;
 const tok=[];let end=0;for(const c of [...cuts,stream.length]){tok.push(stream.slice(end,c));end=c}score(tok,T.unobserved);alternatives++;}
 T.recombinedIntervalsWithAnyAlternative+=+(alternatives>0);
 }return T;
});
const E=e(lines),T=E.filter(x=>x.words.length===1).map(x=>x.words[0]),L=E.map(x=>x.words),intervals=pair(lines);console.log(JSON.stringify({c416:cover(T,lines),c417:fixed(lines),c418:flexible(lines),c419:{strict:glue(intervals.strict,L),bang:glue(intervals.bang,L)}}));
