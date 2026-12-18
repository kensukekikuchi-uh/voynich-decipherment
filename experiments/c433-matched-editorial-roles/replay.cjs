'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==5)throw Error('Usage: F75R F68R1 F68R2');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');const pages={};[["f75r",385,"da9713b3801545f6816559da7f0245a37ba08df9f843c8ed02a2ea29fe7941fd"],["f68r1",247,"f490e912bbdcba15ff2761542fc7c1bffe02aa0b33586182a9066016b85e8583"],["f68r2",271,"cfedf060b78c679f766a23ab75669295c212a234f6052d763bc7e94b5176ecb4"]].forEach(([k,n,d],i)=>{const L=fs.readFileSync(process.argv[i+2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');if(L.length!==n||sha(L.join('\n')+'\n')!==d)throw Error('wrong historical source: '+k);pages[k]=L;});
const f75=(function getTypes(lines){
 const R={H:new Map,V:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return [];n--}else if(!n)s+=c}return n?[]:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}

 const rows=[...R.H.keys()].filter(k=>R.V.has(k)),out={};
 for(const bang of [false,true]){const G=[new Set(),new Set()],norm=w=>(bang?/^[a-z!]+$/.test(w)&&/[a-z]/.test(w):/^[a-z]+$/.test(w))?w.replace(/!/g,''):null;
 for(const i of rows){const H=R.H.get(i),V=R.V.get(i);if(H.length!==V.length)continue;for(let j=0;j<H.length;j++){const p=H[j],q=V[j];if(p.length!==q.length)continue;
 for(let k=0;k<p.length;k++){const a=norm(p[k]),b=norm(q[k]);if(a!==null&&a===b&&a.length>=4)G[i<=23?0:1].add(a);}}}
 out[bang?'bang':'strict']=G.map(x=>[...x].sort());}return out;
});
const select=(function transferMotif(train,seen,panels){
 const d=(a,b)=>b?d(b,a%b):a,lc=(a,b)=>a/d(a,b)*b, q=(w,k)=>{let n=0;for(let j=0;j<w.length;j++)n+=+(w[j]+w[(j+1)%w.length]===k);return n;}
 const U=[...new Set(train)],D=U.reduce((a,w)=>lc(a,BigInt(w.length)),1n),cands=new Set(U.flatMap(w=>[...w].map((a,j)=>a+w[(j+1)%w.length])));let motif=null,m=0n,trainSupport=null;
 for(const k of cands){const x=U.map(w=>[q(w,k),w.length,+(w.startsWith(k))]),n=x.filter(z=>z[0]>0).length;if(n<5)continue;const v=x.reduce((a,[i,l,o])=>a+BigInt(o)*D-BigInt(i)*(D/BigInt(l)),0n);if(v>m||v===m&&v>0n&&(motif===null||k<motif)){m=v;motif=k;trainSupport=n;}}
 if(!motif)return {trainingTypes:U.length,trainingSupport:null,status:'no-frozen-motif',target:null};
 const known=new Set(seen),target={};
 for(const[k,raw]of Object.entries(panels)){
   const u=[...new Set(raw)].filter(w=>w.length>=4),t=u.filter(w=>!known.has(w)),weights=t.map(w=>[w.length,q(w,motif),+(w.startsWith(motif))]);
   const o=weights.reduce((a,w)=>a+w[2],0),support=weights.filter(w=>w[1]>0).length,E=weights.reduce((a,w)=>lc(a,BigInt(w[0])),1n),e=weights.reduce((a,[n,f])=>a+BigInt(f)*(E/BigInt(n)),0n),g=d(e,E);
   const r={lengthEligibleTypes:u.length,excludedEarlierLiteralTypes:u.length-t.length,testTypes:t.length,withMotifOpportunity:support,observedInitial:o,expectedInitial:[(e/g).toString(),(E/g).toString()],upperTail:null,passesFixedTwo:null,status:null};target[k]=r;
   if(t.length<15||support<5){r.status=t.length<15?'target-type-count-insufficient':'motif-opportunity-insufficient';continue;}
   let score=[1n],D=1n;for(const[n,q]of weights){const m=BigInt(n),q0=BigInt(q),next=Array(score.length+1).fill(0n);score.forEach((a,i)=>{next[i]+=(m-q0)*a;next[i+1]+=q0*a;});score=next;D*=m;}
   const tail=score.slice(o).reduce((a,b)=>a+b,0n),r0=d(tail,D);r.upperTail=[(tail/r0).toString(),(D/r0).toString()];r.passesFixedTwo=40n*tail<=D;r.status='scored';
 }
 return {trainingTypes:U.length,trainingSupport:trainSupport,status:'frozen',target,internalCue:motif};
});
const getS=(function getS(L,field,bang){const m={H:new Map,V:new Map};for(const line of L){const r=line.match(/^<([a-z0-9]+)\.S\.(\d+);([HV])>\s*(.*)$/);if(!r||r[1]!==field)continue;const n=+r[2],s=r[4].replace(/\{[^{}]*}/g,'').trim();const t=s.endsWith('=')?s.slice(0,-1):'';const q=(bang?/^[a-z!]+$/.test(t)&&/[a-z]/.test(t):/^[a-z]+$/.test(t))?t.replace(/!/g,''):null;const M=m[r[3]];if(M.has(n))throw Error('duplicate position');M.set(n,q);}
 return [...new Set([...m.H].filter(([n,w])=>w&&w.length>=4&&m.V.get(n)===w).map(([,w])=>w))];});
const bounds=(function compareOnCommon(A,B,exclude,lines){
 const R={H:new Map,F:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return null;n--}else if(!n)s+=c}return n?null:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f68r[12]\.P\.(\d+);([HF])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}

 if(!/^[a-z]{2}$/.test(A)||!/^[a-z]{2}$/.test(B))throw Error('fixed cue format');
 const rows=[...R.H.keys()].filter(n=>R.F.has(n)),seen=new Set(exclude),out={arms:{}};
 const names=['A1','B1','OR1','AND1','A2','B2','OR2','AND2'];
 function scores(){return {gaps:0,cuts:0,rules:Object.fromEntries(names.map(n=>[n,[0,0,0,0]])),complements:{leading:[0,0,0,0],pair:[0,0,0,0]}}}
 function score(G,actual,p,q,u,v){G.gaps++;G.cuts+=+actual;const flags=[p,q,p||q,p&&q,u,v,u||v,u&&v];for(let i=0;i<8;i++)G.rules[names[i]][flags[i]?(actual?0:1):(actual?2:3)]++;
 if(actual){G.complements.leading[p?(q?2:0):(q?1:3)]++;G.complements.pair[u?(v?2:0):(v?1:3)]++;}}
 for(const bang of [false,true]){
 const norm=t=>(bang?/^[a-z!]+$/.test(t)&&/[a-z]/.test(t):/^[a-z]+$/.test(t))?t.replace(/!/g,''):null,
 r={rows:rows.length,fragmentCountMismatchRows:0,malformedFragmentPairs:0,cellCountMismatchFragments:0,matchedFragments:0,agreedWords:0,chunks:0,withoutTwoLetterLookahead:0,lookaheadMissingAtTrueCut:0,full:scores(),sharedCallable:scores()};out.arms[bang?'bang':'strict']=r;
 for(const n of rows){const H=R.H.get(n),V=R.F.get(n);if(H.length!==V.length){r.fragmentCountMismatchRows++;continue;}
 for(let j=0;j<H.length;j++){const u=H[j],v=V[j];if(u===null||v===null){r.malformedFragmentPairs++;continue;}if(u.length!==v.length){r.cellCountMismatchFragments++;continue;}r.matchedFragments++;let stream='',cuts=new Set;
 function finish(){if(!stream)return;r.chunks++;for(let k=1;k<stream.length;k++){const a=cuts.has(k),x=stream[k]===A[0],y=stream[k]===B[0],look=k+1<stream.length,z=look&&stream.slice(k,k+2)===A,w=look&&stream.slice(k,k+2)===B;
  score(r.full,a,x,y,z,w);if(look)score(r.sharedCallable,a,x,y,z,w);else{r.withoutTwoLetterLookahead++;r.lookaheadMissingAtTrueCut+=+a;}
 }stream='';cuts=new Set;}
 for(let k=0;k<u.length;k++){const a=norm(u[k]),b=norm(v[k]);if(a===null||a!==b||a.length<4||seen.has(a)){finish();continue;}if(stream)cuts.add(stream.length);stream+=a;r.agreedWords++;}
 finish();
 }}
 if(r.full.gaps!==r.sharedCallable.gaps+r.withoutTwoLetterLookahead||r.full.cuts!==r.sharedCallable.cuts+r.lookaheadMissingAtTrueCut)throw Error('common-denominator no-call check');
 }
 return out;
});
const roles=(function sameEditorRoles(cue,train,P){
 if(!/^[a-z]{2}$/.test(cue))throw Error('frozen cue');const known=new Set(train),out={panels:{},internal:{}};
 const norm=(w,bang)=>w!==null&&(bang?/^[a-z!]+$/.test(w)&&/[a-z]/.test(w):/^[a-z]+$/.test(w))?w.replace(/!/g,''):null;
 function inner(s){let d=0,x='';for(const c of s){if(c==='{'){if(d++===0)x+='#'}else if(c==='}'){if(d===0)return null;d--}else if(!d)x+=c;}return d?null:x.split('.').slice(1,-1);}
 function label(s,b){const x=s.replace(/\{[^{}]*}/g,'').trim();return x.endsWith('=')?norm(x.slice(0,-1),b):null;}
 function summary(list){
  const w=[...new Set(list.filter(x=>x!==null&&x.length>=4))],o={types:w.length,firstSymbolPresentTypes:0,firstSymbolInitialTypes:0,firstSymbolNoninitialTypes:0,firstSymbolOccurrences:0,anyLinearTypes:0,wrapOnlyTypes:0,occurrences:[0,0,0,0],typesByLocation:[0,0,0,0],byLength:{}};
  for(const t of w){const n=t.length,v=[0,0,0,0],lead=[...t].filter(x=>x===cue[0]).length;
   o.firstSymbolPresentTypes+=+(lead>0);o.firstSymbolInitialTypes+=+(t.startsWith(cue[0]));o.firstSymbolNoninitialTypes+=+(t.slice(1).includes(cue[0]));o.firstSymbolOccurrences+=lead;
   for(let i=0;i+1<n;i++)if(t.slice(i,i+2)===cue)v[i===0?0:i+2===n?2:1]++;
   v[3]=+(t[n-1]+t[0]===cue);
   const linear=v.slice(0,3).some(Boolean);o.anyLinearTypes+=+linear;o.wrapOnlyTypes+=+(!linear&&v[3]>0);for(let j=0;j<4;j++){o.occurrences[j]+=v[j];o.typesByLocation[j]+=+(v[j]>0);}
   const l=o.byLength[n]??[0,0,0,0];l[0]++;l[1]+=+linear;l[2]+=+(v[0]>0);l[3]+=+(!linear&&v[3]>0);o.byLength[n]=l;
  }return o;
 }
 for(const k of ['f68r1','f68r2']){
   const regime={P:{H:new Map,F:new Map},S:{H:new Map,V:new Map}};let own=null;
   for(const line of P[k]){if(line.startsWith('#')||/^\s*$/.test(line)){own=null;continue;}if(line.startsWith('<')){
     own=null;const r=line.match(/^<([a-z0-9]+)\.([PS])\.(\d+);([HFV])>\s*(.*)$/);if(!r||r[1]!==k)continue;const n=+r[3],m=regime[r[2]][r[4]];if(!m)continue;if(m.has(n))throw Error('duplicate record');if(r[2]==='P'){own=[inner(r[5])];m.set(n,own)}else m.set(n,r[5]);
   }else if(own)own.push(inner(line));}
   const saved={};out.internal[k]={};for(const mode of ['strict','bang']){const b=mode==='bang',values={PH:[],SH:[],PHF:[],SHV:[]},p=regime.P,s=regime.S;
   for(const[id,fr] of p.H){for(const x of fr)if(x)values.PH.push(...x.map(w=>norm(w,b)));const next=p.F.get(id);if(!next||next.length!==fr.length)continue;
     for(const[i,L]of fr.entries()){const M=next[i];if(!L||!M||L.length!==M.length)continue;for(let j=0;j<L.length;j++){const a=norm(L[j],b),v=norm(M[j],b);if(a!==null&&a===v)values.PHF.push(a);}}
   }for(const[id,t]of s.H){const a=label(t,b);values.SH.push(a);if(a!==null&&s.V.has(id)&&a===label(s.V.get(id),b))values.SHV.push(a);}
   out.internal[k][mode]=Object.fromEntries(Object.entries(values).map(([z,L])=>[z,[...new Set(L.filter(w=>w!==null&&w.length>=4&&!known.has(w)))]]));saved[mode]=Object.fromEntries(Object.entries(values).map(([key,list])=>[key,{all:summary(list),novel:summary(list.filter(w=>!known.has(w)))}]));}
   out.panels[k]=saved;
 }return out;
});
const matched=(function matchedRoles(cue,plist,slist){
 const p=[...new Set(plist)],s=[...new Set(slist)];if(!/^[a-z]{2}$/.test(cue)||[...p,...s].some(w=>!/^[a-z]{4,}$/.test(w)))throw Error('role contract');
 const share=new Set(p.filter(q=>s.includes(q))),P=p.filter(w=>!share.has(w)&&w.includes(cue)),S=s.filter(w=>!share.has(w)&&w.includes(cue)),o={distinctP:p.length,distinctS:s.length,sharedTypesExcluded:share.size,eligiblePWithCue:P.length,eligibleSWithCue:S.length,matchedLengths:0,pairs:0,outcomes:[0,0,0,0],byLength:{},status:'no-matched-length'};
 for(const a of P)for(const b of S){if(a.length!==b.length)continue;const k=a.length,z=o.byLength[k]??[0,0,0,0],d=a.startsWith(cue)?(b.startsWith(cue)?0:1):(b.startsWith(cue)?2:3);z[d]++;o.byLength[k]=z;o.outcomes[d]++;o.pairs++;}o.matchedLengths=Object.keys(o.byLength).length;if(o.pairs)o.status='descriptive';return o;
});
const compact=(function score(r){const out={};for(const[k,t]of Object.entries(r))out[k]={arms:Object.fromEntries(Object.entries(t.arms).map(([a,z])=>[a,{rows:z.rows,fragmentCountMismatchRows:z.fragmentCountMismatchRows,malformedFragmentPairs:z.malformedFragmentPairs,cellCountMismatchFragments:z.cellCountMismatchFragments,matchedFragments:z.matchedFragments,agreedWords:z.agreedWords,chunks:z.chunks,internalGaps:z.full.gaps,editorialCuts:z.full.cuts,A1:z.full.rules.A1,A2:z.full.rules.A2,B1:z.full.rules.B1,B2:z.full.rules.B2}]))};return out;});
const S=[];for(const k of ['f68r1','f68r2'])for(const bang of [false,true])S.push(getS(pages[k],k,bang));
const T=f75(pages.f75r),A=select(T.strict[0],[],{}).internalCue,B=select(S[2],[],{}).internalCue;if(!A||!B)throw Error('fixed cue not exposed');
const E=[...new Set([...T.strict[0],...T.bang[0],...S.flat()])];
const c433=compact(Object.fromEntries(['f68r1','f68r2'].map(k=>[k,bounds(A,B,E,pages[k])]))), diag=roles(B,S[2],pages);
const c435=Object.fromEntries(Object.entries(diag.internal.f68r1).map(([k,x])=>[k,{H:matched(B,x.PH,x.SH),consensus:matched(B,x.PHF,x.SHV)}]));delete diag.internal;
console.log(JSON.stringify({c433,c434:diag,c435}));
