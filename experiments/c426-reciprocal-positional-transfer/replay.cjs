'use strict';const fs=require('node:fs'),crypto=require('node:crypto');if(process.argv.length!==6)throw Error('Usage: F75R F68R1 F68R2 F68R3');const sha=s=>crypto.createHash('sha256').update(s).digest('hex');
const pages={};[["f75r",385,"da9713b3801545f6816559da7f0245a37ba08df9f843c8ed02a2ea29fe7941fd"],["f68r1",247,"f490e912bbdcba15ff2761542fc7c1bffe02aa0b33586182a9066016b85e8583"],["f68r2",271,"cfedf060b78c679f766a23ab75669295c212a234f6052d763bc7e94b5176ecb4"],["f68r3",215,"1c056773e6976aaf3773dc540d06aa5030e008a63ac8282884bd9a352bfbd22b"]].forEach(([k,n,d],j)=>{const L=fs.readFileSync(process.argv[j+2],'utf8').replace(/^\uFEFF/,'').replace(/\r\n/g,'\n').replace(/\n$/,'').split('\n');if(L.length!==n||sha(L.join('\n')+'\n')!==d)throw Error('wrong historical source: '+k);pages[k]=L;});
const folds=(function getTypes(lines){
 const R={H:new Map,V:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return [];n--}else if(!n)s+=c}return n?[]:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}

 const rows=[...R.H.keys()].filter(k=>R.V.has(k)),out={};
 for(const bang of [false,true]){const G=[new Set(),new Set()],norm=w=>(bang?/^[a-z!]+$/.test(w)&&/[a-z]/.test(w):/^[a-z]+$/.test(w))?w.replace(/!/g,''):null;
 for(const i of rows){const H=R.H.get(i),V=R.V.get(i);if(H.length!==V.length)continue;for(let j=0;j<H.length;j++){const p=H[j],q=V[j];if(p.length!==q.length)continue;
 for(let k=0;k<p.length;k++){const a=norm(p[k]),b=norm(q[k]);if(a!==null&&a===b&&a.length>=4)G[i<=23?0:1].add(a);}}}
 out[bang?'bang':'strict']=G.map(x=>[...x].sort());}return out;
});
const cuts=(function internalAnchors(lines){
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
     if(x+y){internal[bang?"bang":"strict"].push({row,H:A,V:B});z.differentCuts++;z.changedCutTotalsH+=a.size;z.changedCutTotalsV+=b.size;z.nonSharedHCuts+=x;z.nonSharedVCuts+=y;z.nonSharedTotal+=x+y;}else z.sameCuts++;
   }
 }}
 for(const z of [stats.equalCells,stats.unequalCells]){
 if(z.fragments!==z.tooFewAnchors+z.crossingAnchorOrder+z.anchoredFragments||z.intervals!==z.bothEmpty+z.oneEmpty+z.nonemptyUnreadable+z.exactStreams+z.unequalStreams||z.exactStreams!==z.sameCuts+z.differentCuts)throw Error('partition mismatch');
 }
 out.arms[bang?'bang':'strict']=stats;
 }return internal;
});
const windowCue=(function cueOnAlternativeCuts(m,pairs){
 if(!/^[a-z]{2}$/.test(m))throw Error('frozen cue');const cut=(v)=>{let k=0;const x=new Set;for(let j=0;j+1<v.length;j++){k+=v[j].length;x.add(k)}return x};
 const group=()=>({intervals:0,allGaps:[0,0,0,0],singleCuePredicted:[0,0,0,0],doubleCuePredicted:[0,0,0,0],singleContestedTestableIntervals:0,doubleContestedTestableIntervals:0});
 const result={trainSide:group(),heldSide:group()};
 for(const{row,H,V}of pairs){
 const c=H.join(''),z=V.join('');if(!c||c!==z||[H,V].some(v=>v.some(x=>!/^[a-z]+$/.test(x)))||!Number.isInteger(row))throw Error('not a certified literal interval');
 const a=cut(H),b=cut(V),r=row<=23?result.trainSide:result.heldSide;if(a.size===b.size&&[...a].every(k=>b.has(k)))throw Error('need alternative segmentation');
 r.intervals++;let one=0,two=0;
 for(let i=1;i<c.length;i++){const h=a.has(i),v=b.has(i),k=h?(v?0:1):(v?2:3);
 r.allGaps[k]++;if(c[i]===m[0]){r.singleCuePredicted[k]++;one+=+(k===1||k===2);}
 if(c.slice(i,i+2)===m){r.doubleCuePredicted[k]++;two+=+(k===1||k===2);}
 }
 r.singleContestedTestableIntervals+=+(one>0);r.doubleContestedTestableIntervals+=+(two>0);
 }
 return result;
});
const panels=(function panel(pages,bang){
 const u={};for(const[k,s]of [['f68r1','S'],['f68r2','S'],['f68r3','X']]){
 const m={H:new Map,V:new Map};for(const l of pages[k]){const q=l.match(/^<([a-z0-9]+)\.([SX])\.(\d+);([HV])>\s*(.*)$/);
 if(!q||q[1]!==k||q[2]!==s)continue;
 const id=+q[3],r=m[q[4]],c=q[5].replace(/\{[^{}]*\}/g,'').trim(),w=c.endsWith('=')?c.slice(0,-1):'';
 if(r.has(id))throw Error('duplicate historical field');
 const ok=bang?/^[a-z!]+$/.test(w)&&/[a-z]/.test(w):/^[a-z]+$/.test(w);r.set(id,ok?w.replace(/!/g,''):null);}
 u[k]=[...new Set([...m.H].filter(([id,w])=>w&&m.V.get(id)===w&&w.length>=4).map(([,w])=>w))];
 }return u;
});
const rotation=(function rotationTransfer(low,high){
 const groups=[...new Set(low),...new Set(high)];if(groups.some(w=>!/^[a-z]{4,}$/.test(w)))throw Error('eligible length/type contract');
 const gcd=(x,y)=>y?gcd(y,x%y):x, lcm=(x,y)=>x/gcd(x,y)*y;
 function cyclic(w){const x=new Map;for(let i=0;i<w.length;i++){const k=w[i]+w[(i+1)%w.length];x.set(k,(x.get(k)||0)+1)}return x}
 function test(A,B,isEnd){
  const set=new Set(A),held=[...new Set(B)].filter(w=>!set.has(w)),train=[...set],D=train.reduce((a,w)=>lcm(a,BigInt(w.length)),1n),motif=new Map;
  let bestPositiveScore=0n,best=null;
  for(const w of train){const front=isEnd?w.slice(-2):w.slice(0,2),mul=D/BigInt(w.length);for(const [k,n]of cyclic(w)){
    const d=motif.get(k)??{support:0,obs:0,expectedNumerator:0n};d.support++;d.obs+=+(k===front);d.expectedNumerator+=BigInt(n)*mul;motif.set(k,d);
  }}
  let countEligibleMotifs=0;for(const [k,d]of motif){if(d.support<5)continue;const m=BigInt(d.obs)*D-d.expectedNumerator;if(m<=0n)continue;countEligibleMotifs++;if(m>bestPositiveScore||m===bestPositiveScore&&(best===null||k<best)){bestPositiveScore=m;best=k;}}
  const R={trainTypes:train.length,heldTypes:held.length,removedForTrainOverlap:new Set(B).size-held.length,trainingEligibleMotifs:countEligibleMotifs,trainingSupport:best?motif.get(best).support:null,heldSupport:null,heldObserved:null,heldExpected:null,upperTail:null,passesFixedFour:null,status:'no-training-candidate'};
  if(!best)return R;
  const Z=held.map(w=>[w.length,cyclic(w).get(best)??0,+(best===(isEnd?w.slice(-2):w.slice(0,2)))]); 
  R.heldSupport=Z.filter(row=>row[1]>0).length;R.heldObserved=Z.reduce((a,r)=>a+r[2],0);
  const E=Z.reduce((a,r)=>lcm(a,BigInt(r[0])),1n),exp=Z.reduce((a,r)=>a+BigInt(r[1])*(E/BigInt(r[0])),0n),red=gcd(exp,E);R.heldExpected=[(exp/red).toString(),(E/red).toString()];
  if(held.length<15){R.status='held-size-insufficient';return R}if(R.heldSupport<5){R.status='held-motif-exposure-insufficient';return R}
  let coeff=[1n],total=1n;for(const [den,x]of Z){const c=BigInt(x),r=BigInt(den-x);total*=BigInt(den);const next=Array(coeff.length+1).fill(0n);coeff.forEach((m,j)=>{next[j]+=m*r;next[j+1]+=m*c;});coeff=next;}
  const tail=coeff.slice(R.heldObserved).reduce((a,x)=>a+x,0n),g=gcd(tail,total);
  R.upperTail=[(tail/g).toString(),(total/g).toString()];R.passesFixedFour=80n*tail<=total;R.status='scored';return R;
 }
 return {lowToHigh:{initial:test(low,high,false),terminal:test(low,high,true)},highToLow:{initial:test(high,low,false),terminal:test(high,low,true)}};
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
const adj=(function spanPhase(m,words){
 if(!/^[a-z]{2}$/.test(m))throw Error('frozen cue');const U=[...new Set(words)];if(U.some(w=>!/^[a-z]{4,}$/.test(w)))throw Error('word type scope');const gcd=(a,b)=>b?gcd(b,a%b):a,lcm=(a,b)=>a/gcd(a,b)*b, E=U.reduce((n,w)=>lcm(n,BigInt(w.length)),1n),D=U.reduce((n,w)=>lcm(n,BigInt(w.length-1)),1n);
 let normal=0,wrapPossible=0,wrapOnly=0,detected=0,circular=0,pre=0,inside=0,last=0,e=0n,d=0n;
 for(const w of U){let m0=0,m1=0,m2=0;for(let i=0;i+1<w.length;i++)if(w.slice(i,i+2)===m){if(i===0)m0++;else if(i+2===w.length)m2++;else m1++;}
 const k=m0+m1+m2,w0=+(w.at(-1)+w[0]===m);wrapPossible+=w0;wrapOnly+=+(w0&&k===0);normal+=+(k>0);circular+=+(k+w0>0);detected+=+(m0>0);pre+=m0;inside+=m1;last+=m2;e+=BigInt(k+w0)*(E/BigInt(w.length));d+=BigInt(k)*(D/BigInt(w.length-1));}
 const a=gcd(e,E),b=gcd(d,D);return {heldTypes:U.length,cyclicOpportunityTypes:circular,linearOpportunityTypes:normal,wrapOpportunityTypes:wrapPossible,wrapOnlyTypes:wrapOnly,observedInitialTypes:detected,observedLinearMotifOccurrences:[pre,inside,last],cyclicExpected:[(e/a).toString(),(E/a).toString()],linearExpected:[(d/b).toString(),(D/b).toString()],linearFiveOpportunityGate:normal>=5};
});
const condition=(function positionDiagnosis(records,m){
 if(!/^[a-z]{2}$/.test(m))throw Error('frozen motif');
 const lower=new Set(records.filter(z=>z.row<=23&&/^[a-z]{4,}$/.test(z.type)).map(z=>z.type)),held=new Map;const rawHigh=new Set;for(const{row,type}of records){if(row<=23||!/^[a-z]{4,}$/.test(type))continue;rawHigh.add(type);if(lower.has(type))continue;const x=held.get(type)??new Set;x.add(row);held.set(type,x);}
 const allRows=new Set([...held.values()].flatMap(x=>[...x])),T=[...held.entries()],positive=T.filter(([w])=>w.startsWith(m)),positiveRows=new Set(positive.flatMap(([,R])=>[...R]));let least=null,most=null;for(const n of allRows){const k=positive.filter(([,v])=>v.size!==1||!v.has(n)).length;least=Math.min(k,least??k);most=Math.max(k,most??k);}
 const gcd=(a,b)=>b?gcd(b,a%b):a,lcm=(a,b)=>a/gcd(a,b)*b;
 function summary(restrict){const counts=T.map(([w])=>{let den=0,s=0;for(let k=0;k<w.length;k++){if(restrict&&w[k]!==w[0])continue;den++;if(w[k]+w[(k+1)%w.length]===m)s++}return [den,s]});const D=counts.reduce((a,z)=>lcm(a,BigInt(z[0])),1n),E=counts.reduce((a,[d,n])=>a+BigInt(n)*(D/BigInt(d)),0n),div=gcd(E,D);const info={support:counts.filter(([,n])=>n>0).length,variable:counts.filter(([d,n])=>n>0&&n<d).length,certain:counts.filter(([d,n])=>d===n).length,expected:[(E/div).toString(),(D/div).toString()],exploratoryUpper:null};
 if(restrict&&T.length>=15&&info.variable>=5){let row=[1n],total=1n;for(const[d,n]of counts){const p=BigInt(n),q=BigInt(d-n),x=Array(row.length+1).fill(0n);total*=BigInt(d);row.forEach((v,j)=>{x[j]+=v*q;x[j+1]+=v*p});row=x;}const p=row.slice(positive.length).reduce((a,b)=>a+b,0n),s=gcd(total,p);info.exploratoryUpper=[(p/s).toString(),(total/s).toString()];}
 return info;}
 const ordinary=summary(false),conditional=summary(true);
 return {heldTypes:T.length,excludedTypes:rawHigh.size-T.length,positiveTypes:positive.length,heldRows:allRows.size,positiveRows:positiveRows.size,minPositiveTypesLeavingOneRow:least,maxPositiveTypesLeavingOneRow:most,ordinary,conditional,conditionalStatus:T.length<15?'held-size-insufficient':conditional.variable<5?'conditional-variation-insufficient':'exploratory-scored'};
});
const audit=(function leadingCueAudit(m,cohorts){
 if(!/^[a-z]{2}$/.test(m))throw Error('fixed cue');const first=m[0],r={};
 for(const [k,raw] of Object.entries(cohorts)){
 const words=[...new Set(raw)];if(words.some(w=>!/^[a-z]{4,}$/.test(w)))throw Error('format');const o={types:words.length,hasLeadingSymbol:0,leadingAtStart:0,leadingInside:0,leadingAtStartAndInside:0,leadingOccurrences:0,leadingInitialOccurrences:0,startsWithLeadingNotFullCue:0,fullCueInitial:0,fullCueNoninitial:0,fullCueWrap:0};
 for(const w of words){const n=[...w].filter(c=>c===first).length,p=w[0]===first,i=w.slice(1).includes(first),q=w.startsWith(m),v=w.slice(1).includes(m);
 o.hasLeadingSymbol+=+(n>0);o.leadingAtStart+=+p;o.leadingInside+=+i;o.leadingAtStartAndInside+=+(p&&i);o.leadingOccurrences+=n;o.leadingInitialOccurrences+=+p;o.startsWithLeadingNotFullCue+=+(p&&!q);o.fullCueInitial+=+q;o.fullCueNoninitial+=+v;o.fullCueWrap+=+(w[w.length-1]+w[0]===m);}
 r[k]=o;
 }return r;
});
const cutsRecovered=((function boundaryScores(cueA,cueB,exA,exB,lines){
 const R={H:new Map,V:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return [];n--}else if(!n)s+=c}return n?[]:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}

 const rows=[...R.H.keys()].filter(n=>n>23&&R.V.has(n)),out={arms:{}};
 const score=()=>({eligibleGapsWithLookahead:0,TP:0,FP:0,FN:0,TN:0,predictions:0,precision:null,recall:null});
 const blank=()=>({usableWords:0,chunks:0,interiorGaps:0,agreedCuts:0,first:score(),pair:score()});
 for(const bang of [false,true]){
 const norm=t=>(bang?/^[a-z!]+$/.test(t)&&/[a-z]/.test(t):/^[a-z]+$/.test(t))?t.replace(/!/g,''):null;
 const r={A:blank(),B:blank(),rowMismatch:0,fragmentMismatch:0,fragmentEligible:0};out.arms[bang?'bang':'strict']=r;
 for(const n of rows){const h=R.H.get(n),v=R.V.get(n);if(h.length!==v.length){r.rowMismatch++;continue;}for(let i=0;i<h.length;i++){const a=h[i],b=v[i];if(a.length!==b.length){r.fragmentMismatch++;continue;}r.fragmentEligible++;
 const agree=a.map((x,j)=>{const u=norm(x),w=norm(b[j]);return u!==null&&u.length>=4&&u===w?u:null});
 for(const [key,c,known]of [['A',cueA,exA],['B',cueB,exB]]){
  if(!/^[a-z]{2}$/.test(c))throw Error('fixed cue missing');const seen=new Set(known),X=r[key];let chars='',cuts=new Set;
  const finish=()=>{
    if(!chars)return;X.chunks++;
    X.interiorGaps+=chars.length-1;X.agreedCuts+=cuts.size;
    for(let j=1;j<chars.length;j++){const actual=cuts.has(j);
      for(const[k,eligible,pred]of [['first',true,chars[j]===c[0]],['pair',j+1<chars.length,chars.slice(j,j+2)===c]]){
        const S=X[k];S.eligibleGapsWithLookahead+=+eligible;S.predictions+=+pred;S[pred?(actual?'TP':'FP'):(actual?'FN':'TN')]++;
      }}
   chars='';cuts=new Set;
  };
  for(const w of agree){if(w===null||seen.has(w)){finish();continue;}if(chars.length)cuts.add(chars.length);chars+=w;X.usableWords++;}finish();
 }
 }}
 for(const k of ['A','B']){const X=r[k];for(const s of [X.first,X.pair]){
 if(s.TP+s.FP+s.FN+s.TN!==X.interiorGaps||s.TP+s.FN!==X.agreedCuts||s.TP+s.FP!==s.predictions)throw Error('classification sum');
 s.precision=s.predictions?[s.TP,s.predictions]:null;s.recall=X.agreedCuts?[s.TP,X.agreedCuts]:null;}}
 }
 return out;
}));
const W=folds(pages.f75r),P={strict:panels(pages,false),bang:panels(pages,true)},A=select(W.strict[0],[],{}).internalCue,B=select(P.strict.f68r2,[],{}).internalCue,seen=[...new Set(Object.values(P).flatMap(o=>[...o.f68r1,...o.f68r2]))],known=new Set(seen);
const C=cuts(pages.f75r),c426={strict:windowCue(A,C.strict),bang:windowCue(A,C.bang)},c427={},c428={},c429={},c430={};
for(const m of ['strict','bang']){
 const a=P[m].f68r1,b=P[m].f68r2,mo=select(b,[],{}).internalCue;
 c427[m]=rotation(a,b);c428[m]=adj(mo,a.filter(w=>!b.includes(w)));
 const PTypes=[...new Set(W[m].flat())],X=P[m].f68r3,R=select(P.strict.f68r2,seen,{P:PTypes,X});if(R.internalCue!==B)throw Error('cue drift');delete R.internalCue;
 const novel=PTypes.filter(w=>w.length>=4&&!known.has(w)),other=X.filter(w=>w.length>=4&&!known.has(w));
 c429[m]={transfer:R,nonWrap:{P:adj(B,novel),X:adj(B,other)}};
 const q=condition(novel.map(type=>({row:24,type})),B);c430[m]={heldTypes:q.heldTypes,observed:q.positiveTypes,ordinary:q.ordinary,conditional:q.conditional,conditionalStatus:q.conditionalStatus,diagnostic:audit(B,{P:novel}).P};
}
const c431=cutsRecovered(A,B,[...new Set([...W.strict[0],...W.bang[0]])],seen,pages.f75r);
const common=((function compareOnCommon(A,B,exclude,lines){
 const R={H:new Map,V:new Map};let own=null;
 function slots(v){let s='',n=0;for(const c of v){if(c==='{'){if(n++===0)s+='@'}else if(c==='}'){if(n===0)return [];n--}else if(!n)s+=c}return n?[]:s.split('.').slice(1,-1)}
 for(const l of lines){if(l.startsWith('#')||/^\s*$/.test(l)){own=null;continue}if(l.startsWith('<')){own=null;const m=l.match(/^<f75r\.P\.(\d+);([HV])>\s*(.*)$/);if(!m)continue;const i=+m[1],r=R[m[2]];if(r.has(i))throw Error('duplicate row');own=[slots(m[3])];r.set(i,own)}else if(own)own.push(slots(l))}

 if(!/^[a-z]{2}$/.test(A)||!/^[a-z]{2}$/.test(B))throw Error('fixed cue format');
 const rows=[...R.H.keys()].filter(n=>n>23&&R.V.has(n)),seen=new Set(exclude),out={arms:{}};
 const names=['A1','B1','OR1','AND1','A2','B2','OR2','AND2'];
 function scores(){return {gaps:0,cuts:0,rules:Object.fromEntries(names.map(n=>[n,[0,0,0,0]])),complements:{leading:[0,0,0,0],pair:[0,0,0,0]}}}
 function score(G,actual,p,q,u,v){G.gaps++;G.cuts+=+actual;const flags=[p,q,p||q,p&&q,u,v,u||v,u&&v];for(let i=0;i<8;i++)G.rules[names[i]][flags[i]?(actual?0:1):(actual?2:3)]++;
 if(actual){G.complements.leading[p?(q?2:0):(q?1:3)]++;G.complements.pair[u?(v?2:0):(v?1:3)]++;}}
 for(const bang of [false,true]){
 const norm=t=>(bang?/^[a-z!]+$/.test(t)&&/[a-z]/.test(t):/^[a-z]+$/.test(t))?t.replace(/!/g,''):null,
 r={rows:rows.length,fragmentCountMismatchRows:0,cellCountMismatchFragments:0,matchedFragments:0,agreedWords:0,chunks:0,withoutTwoLetterLookahead:0,lookaheadMissingAtTrueCut:0,full:scores(),sharedCallable:scores()};out.arms[bang?'bang':'strict']=r;
 for(const n of rows){const H=R.H.get(n),V=R.V.get(n);if(H.length!==V.length){r.fragmentCountMismatchRows++;continue;}
 for(let j=0;j<H.length;j++){const u=H[j],v=V[j];if(u.length!==v.length){r.cellCountMismatchFragments++;continue;}r.matchedFragments++;let stream='',cuts=new Set;
 function finish(){if(!stream)return;r.chunks++;for(let k=1;k<stream.length;k++){const a=cuts.has(k),x=stream[k]===A[0],y=stream[k]===B[0],look=k+1<stream.length,z=look&&stream.slice(k,k+2)===A,w=look&&stream.slice(k,k+2)===B;
  score(r.full,a,x,y,z,w);if(look)score(r.sharedCallable,a,x,y,z,w);else{r.withoutTwoLetterLookahead++;r.lookaheadMissingAtTrueCut+=+a;}
 }stream='';cuts=new Set;}
 for(let k=0;k<u.length;k++){const a=norm(u[k]),b=norm(v[k]);if(a===null||a!==b||a.length<4||seen.has(a)){finish();continue;}if(stream)cuts.add(stream.length);stream+=a;r.agreedWords++;}
 finish();
 }}
 if(r.full.gaps!==r.sharedCallable.gaps+r.withoutTwoLetterLookahead||r.full.cuts!==r.sharedCallable.cuts+r.lookaheadMissingAtTrueCut)throw Error('common-denominator no-call check');
 }
 return out;
}));
const c432=common(A,B,[...new Set([...W.strict[0],...W.bang[0],...seen])],pages.f75r);
console.log(JSON.stringify({c426,c427,c428,c429,c430,c431,c432}));
