'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["ddcb17c86805d9494ba9e64ff28e257e4490e544c937ce3527d41d40946cb0ab","959c84a6bc8177554d5c52dbc5260165c3a168c59aa5580cae205f7fbac916ab","c6066ccfb98d42a216ea4b16b8f444dc3b09ee67dd207d6bc6915e4e1efb76d4","706546a31e28715ddce81074b524bdc3692da6cdef014be3fc1513f0d9ec6e4c","b23646df3a1dcc145bbae876e73f0d3a53804c2b2a2ad2b5d4e14386a478a080","ec120ea6e1e2bd49fe4af4e37cc3e19f75347b5c8bf0e0694dc31215779ae344"];
if(process.argv.length!==8)throw Error('usage: six scanned files, expected/replay pairs from C379, C426 and C483 in that order');
const input=process.argv.slice(2).map((p,i)=>{const x=fs.readFileSync(p);if(sha(x)!==pins[i])throw Error('unexpected predecessor bytes');return x});
const [old,,cuts,,controls]=input.map((x,i)=>i%2?null:JSON.parse(x.toString('utf8')));
function allocations(p, q, n, hit, pos) {
 let seen=[], debt=pos.map((x,j)=>x-hit[j]);
 const lim=q.map((x,i)=>[0,1].map(j=>q.slice(i+1).reduce((sum,y,k)=>sum+y*p.w[i+k+1][j],0)));
 function run(i,H,v) {
  if(i===q.length) {
   if(H[0]||H[1])return;
   const [g,h]=debt,base=h+1;let reachable=new Set([0]);
   for (let k=0;k<q.length;k++){
    const next=new Set(),[u,w]=p.w[k];
    for(const e of reachable)for(let l=0;l<=v[k]*(p.ls[k]-n);l++){
      const a=Math.floor(e/base)+l*u,b=e%base+l*w;
      if(a>g||b>h)break;
      next.add(a*base+b);
    }
    reachable=next;
   }
   if(reachable.has(g*base+h))seen.push(v);
   return;
  }
  const [a,b]=p.w[i],lo=Math.max(0,...p.w[i].map((m,j)=>m?Math.ceil((H[j]-lim[i][j])/m):0)),hi=Math.min(q[i],a?Math.floor(H[0]/a):q[i],b?Math.floor(H[1]/b):q[i]);
  for(let j=lo;j<=hi;j++)run(i+1,[H[0]-a*j,H[1]-b*j],[...v,j]);
 }
 run(0,hit,[]);
 return seen;
}
function localMin(n,a,c,B){
 if(c<a||B<a||B>(n-1)*a)throw Error('invalid local counts');
 return B-Math.min(a,Math.floor((B-a)/(n-2)))+c-a;
}
function weighted(w,lo,hi,target,visit){
 let a=target.slice();const min=w.map((v,i)=>[0,1].map(j=>w.slice(i+1).reduce((s,v,k)=>s+v[j]*lo[i+1+k],0)));
 const max=w.map((v,i)=>[0,1].map(j=>w.slice(i+1).reduce((s,v,k)=>s+v[j]*hi[i+1+k],0)));
 function step(i,r,p){
   if(i===w.length)return !r.some(Boolean)&&visit(p);
   const [u,v]=w[i],m=Math.max(lo[i],...w[i].map((t,j)=>t?Math.ceil((r[j]-max[i][j])/t):lo[i])),
     M=Math.min(hi[i],...w[i].map((t,j)=>t?Math.floor((r[j]-min[i][j])/t):hi[i]));
   for(let x=m;x<=M;x++)if(step(i+1,[r[0]-x*u,r[1]-x*v],[...p,x]))return true;
   return false;
 }
 return step(0,a,[]);
}
function verifyLocal(p,b,t){
 return weighted(p.w,b,b.map((u,i)=>u*(p.ls[i]-1)),[24,11],B=>{
    const min=p.ls.map((l,i)=>localMin(l,b[i],t[i],B[i])),max=p.ls.map((l,i)=>(l-2)*t[i]);
    return weighted(p.w,min,max,[64,26],()=>true);
 });
}


const add=a=>a.reduce((s,x)=>s+x,0);
const observedCuts=arm=>{
 const a=cuts.c426[arm].heldSide;
 return {intervals:a.intervals,allInteriorGaps:add(a.allGaps),contestedGaps:a.allGaps[1]+a.allGaps[2],A1Positive:add(a.singleCuePredicted),A2Positive:add(a.doubleCuePredicted)};
};
const C488={strict:observedCuts('strict'),padding:observedCuts('bang'),agreeingCutA1:cuts.c432.arms.bang.full.rules.A1};
if(C488.strict.intervals!==0||C488.padding.A1Positive!==0||C488.padding.A2Positive!==0)throw Error('no-cue gate mismatch');
function group(R,k){
 const b=R[k][1],t=R[k][2];
 if(b[0]!==4||b[0]!==t[0]||b[2]>t[2])throw Error('invalid nesting');
 return {biCompleteSlots:b[0]-b[2],amongThoseTriGapSlots:t[2]-b[2]};
}
function reduced(n,d){let a=n,b=d;while(b)[a,b]=[b,a%b];return [n/a,d/a]}
const controlOne=controls.c486AnonymousCountConstraints.lockedAggregates[0];
const [oneBi,oneTri]=controlOne.weightedAnyMiss,oneN=controlOne.weightedRecords;
const C489={one:{},multi:{},ordinaryOne:{triOnlyOverall:reduced(oneTri-oneBi,oneN),triGapAmongBiComplete:reduced(oneTri-oneBi,oneN-oneBi)}};
for(const k of ['one','multi']){
 C489[k].joint=group(old.c381.joint,k);
 for(const arm of ['H','V','union'])C489[k][arm]={strict:group(old.c381[arm],k),maximalRuns:group(old.c382[arm],k)};
}
if(C489.one.joint.biCompleteSlots!==0||C489.one.union.maximalRuns.biCompleteSlots!==1||
   Object.values(C489.one).slice(1).some(x=>[x.strict,x.maximalRuns].some(y=>y.biCompleteSlots!==1))||
   old.c382.V.one[2][3]-old.c382.union.one[2][3]!==1)throw Error('common bi-complete slot or V-only one-position gate');
C489.runVOnlyResidualTripletPositionsInSharedBiCompleteSingleSlot=1;
const L=controls.c486AnonymousCountConstraints.jointLengthProfiles;
const src=controls.c486AnonymousCountConstraints.lockedAggregates;
const hit=[0,1].map(i=>src.map(x=>x.weightedAnyMiss[i]));
const pos=[0,1].map(i=>src.map(x=>x.weightedMissingPositions[i]));
if(String(hit)!=='24,9,40,20'||String(pos)!=='24,11,64,26')throw Error('pinned cohort totals');
function asProfile(z){
 const lengths=z.lengths,ls=[...new Set(lengths.flat())].sort((a,b)=>a-b);
 const w=ls.map(x=>lengths.map(y=>y.filter(l=>l===x).length));
 const T=src.map((s,j)=>s.weightedRecords),P=src.map((s,j)=>s.weightedChars),solutions=[];
 // At each step, reject a remaining weighted mean outside the support of the remaining lengths.
 function countWithMean(i,t,p,q){
   if(i===ls.length){
     if([...t,...p].some(Boolean))return;
     const totals=T.map((_,j)=>q.reduce((s,x,i)=>s+(w[i][j]?x:0),0));
     solutions.push({q,totals});return;
   }
   const l=ls[i],m=w[i],possible=[0,1].map(j=>ls.slice(i+1).filter((_,k)=>w[i+1+k][j]));
   const max=Math.min(...[0,1].flatMap(j=>m[j]?[Math.floor(t[j]/m[j]),Math.floor(p[j]/(l*m[j]))]:[]));
   for(let k=0;k<=max;k++){
      const tt=t.map((x,j)=>x-m[j]*k),pp=p.map((x,j)=>x-l*m[j]*k);
      if([0,1].some(j=>!possible[j].length?tt[j]!==0||pp[j]!==0:pp[j]<tt[j]*possible[j][0]||pp[j]>tt[j]*possible[j].at(-1)))continue;
      countWithMean(i+1,tt,pp,[...q,k]);
   }
 }
 countWithMean(0,T,P,[]);
 if(solutions.length!==z.distinctCountVectors)throw Error('joint profile count');
 return {lengths,ls,w,solutions};
}
const rowCap=46, poolTypes=old.c381.joint.types;
if(poolTypes!==102)throw Error('pinned page-wide ordinary reference');
function collect(p){
 const ends=[0,1].map(()=>({lower:null,upper:null}));let pairTrials=0,hitsNested=0;
 const typeBounds=[0,1].map(()=>[0,1,2].map(()=>({lower:null,upper:null,wlo:null,whi:null})));
 function update(x,b,t,k,d1,d2){
   if(d1<=0||d2<=0)throw Error('no type denominator');
   if(!x.lower||k*x.lower[1]<x.lower[0]*d2){x.lower=[k,d2];x.wlo=[b,t]}
   if(!x.upper||k*x.upper[1]>x.upper[0]*d1){x.upper=[k,d1];x.whi=[b,t]}
 }
 const witnesses=p.solutions.map(({q,totals})=>{
  const b=allocations(p,q,2,hit[0],pos[0]),t=allocations(p,q,3,hit[1],pos[1]);
  const byCohort=v=>[0,1].map(j=>v.reduce((s,x,i)=>s+(p.w[i][j]?x:0),0));
  return {q,totals,b:b.map(v=>[v,byCohort(v)]),t:t.map(v=>[v,byCohort(v)])}
 });
 for(const {q,totals,b,t} of witnesses){
    for(const [B,BB] of b) for(const [T,TT] of t){
      pairTrials++;if(B.some((v,i)=>v>T[i]))continue;hitsNested++;
      const uMin=q.map((x,i)=>T[i]+Math.ceil((x-T[i])/rowCap)),minimumAll=add(uMin);
      for(let j=0;j<2;j++){
        const y=TT[j]-BB[j],d=totals[j]-BB[j];if(!d)throw Error('no conditioned ordinary controls');
        const r=ends[j];
        if(!r.lower||y*r.lower[1]<r.lower[0]*d)r.lower=[y,d];
        if(!r.upper||y*r.upper[1]>r.upper[0]*d)r.upper=[y,d];
        if(minimumAll<=poolTypes){
          const low=uMin.reduce((s,x,i)=>s+(p.w[i][j]?x:0),0), high=Math.min(totals[j],poolTypes-(minimumAll-low));
          [[BB[j],low,high],[TT[j],low,high],[y,low-BB[j],high-BB[j]]].forEach(([n,d1,d2],k)=>update(typeBounds[j][k],B,T,n,d1,d2));
        }
      }
    }
 }
 const localEndpointWitnesses=ends.map(({lower,upper},j)=>[lower,upper].map(([n,d])=>{
   for(const w of witnesses)for(const [B,BB] of w.b)for(const [T,TT] of w.t){
     if((TT[j]-BB[j])*d!==n*(w.totals[j]-BB[j])||B.some((x,i)=>x>T[i]))continue;
     if(verifyLocal(p,B,T))return true;
   }
   return false;
 }));
 return {lengths:p.lengths,pairTrials,hitsNested,ends,localEndpointWitnesses, poolTypeBounds:
   typeBounds.map(row=>row.map(x=>({lower:x.lower,upper:x.upper,locallyFeasibleMaskEndpoints:[x.wlo,x.whi].map(([b,t])=>verifyLocal(p,b,t))}))) };
}
const C490=L.map(asProfile).map(collect);
if(!C490.every(x=>x.localEndpointWitnesses.flat().every(Boolean)))throw Error('an endpoint lacks bounded local-mask witness');
function checkLocalMasks(){
 let vectorsScored=0,possibleVectors=0;
 for(let n=3;n<=8;n++){
  const types=new Set();
  const pop=x=>x.toString(2).replace(/0/g,'').length;
  for(let b=0;b<1<<(n-1);b++)for(let t=0;t<1<<(n-2);t++){
   const need=(b|(b>>1))&((1<<(n-2))-1);
   if((need&~t)===0)types.add([+!!b,+!!t,pop(b),pop(t)].join(','));
  }
  let S=new Set(['0,0,0,0']);
  for(let q=1;q<=5;q++){
   const seen=new Set();
   for(const s of S)for(const t of types){const x=s.split(',').map(Number),y=t.split(',').map(Number);seen.add(x.map((a,i)=>a+y[i]).join(','))}
   S=seen;possibleVectors+=S.size;
   for(let a=0;a<=q;a++)for(let c=a;c<=q;c++)for(let B=a;B<=(n-1)*a;B++)for(let T=0;T<=(n-2)*c;T++){
      vectorsScored++;if(S.has([a,c,B,T].join(','))!==(T>=localMin(n,a,c,B)))throw Error('synthetic mask formula failure');
   }
  }
 }
 return {vectorsScored,possibleVectors};
}
const C491={artificialLocalMaskCheck:checkLocalMasks(),endpointsFeasibleAsPositionMasks:true,globalCrossWordConsistencyAssessed:false};
const relaxedTypes=C490.map(({lengths,poolTypeBounds})=>({lengths,poolTypeBounds}));
for (const c of C490) delete c.poolTypeBounds;
if(!relaxedTypes.every(({poolTypeBounds})=>poolTypeBounds.flat().every(x=>x.locallyFeasibleMaskEndpoints.every(Boolean))))throw Error('type endpoint local-mask check');
const typeMetricOrder=['anyBigramGap','anyTrigramGap','trigramGapAmongBigramComplete'];
const pooledTypeBounds=[0,1].map(j=>typeMetricOrder.map((name,i)=>{
  const a=relaxedTypes.map(p=>p.poolTypeBounds[j][i]);
  const pick=(side,dir)=>a.map(x=>x[side]).reduce((p,c)=>(c[0]*p[1]-p[0]*c[1])*dir>0?c:p);
  return {name,lower:pick('lower',-1),upper:pick('upper',1)};
}));
const C492C493={rowCap,poolTypes,typeMetricOrder,relaxedTypes,pooledTypeBounds,notActualGlobalWordTypeRates:true};
console.log(JSON.stringify({C488,C489,C490,C491,C492C493,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
