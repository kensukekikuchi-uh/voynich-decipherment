'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
if(process.argv.length!==4)throw Error('usage: node replay.cjs AUDITED_C379_EXPECTED AUDITED_C379_REPLAY');
const inp=fs.readFileSync(process.argv[2]),met=fs.readFileSync(process.argv[3]);
if(sha(inp)!=='ddcb17c86805d9494ba9e64ff28e257e4490e544c937ce3527d41d40946cb0ab'||
   sha(met)!=='959c84a6bc8177554d5c52dbc5260165c3a168c59aa5580cae205f7fbac916ab')throw Error('different prior verified aggregate or method');
const {c379,c380,c381,c382,c383}=JSON.parse(inp.toString('utf8'));
function endpoints(N,a,b){
  const lo=Math.max(0,a+b-N),hi=Math.min(a,b);
  return {missingInUnionBounds:[lo,hi],missingOwnPresentOtherBounds:[a-hi,a-lo],missingOtherPresentOwnBounds:[b-hi,b-lo]};
}
const own=c383.missing.own[2],other=c383.missing.other[2],found=c383.found.own[2],foundOther=c383.found.other[2];
if(own[0]!==other[0]||own[1]!==other[1]||own[0]!==c383.exactMissing||
   found[0]!==c383.exactFound||found[2]!==0||found[3]!==0||found[1]!==foundOther[1])throw Error('invalid fixed name cohorts');
const C483={
 namedButTokenAbsentOwn:c383.exactMissing,alignedWithinNameTripletPositions:own[1],
 ownAbsentTripletPositions:own[3],otherAbsentTripletPositions:other[3],
 positionBounds:endpoints(own[1],own[3],other[3]),
 namesWithAnyOwnAbsentTriplet:own[2],namesWithAnyOtherAbsentTriplet:other[2],
 nameAnyAbsenceMembershipTransitions:endpoints(own[0],own[2],other[2]),
 namesThatCanHaveAnyUnionGapUpperBound:Math.min(own[2],other[2]),
 ownLiteralAbsentNamesWithNoOwnTripletGap:own[0]-own[2],
 namesLiterallyFoundOwn:c383.exactFound,otherMissingPositionsRecoveredByUnionInLiteralFoundCohort:foundOther[3],
 recoveredOwnMissingUnigramsUsingOther:c383.missing.other[0][3]===0?c383.missing.own[0][3]:null,
 recoveredOwnMissingBigramsUsingOther:c383.missing.other[1][3]===0?c383.missing.own[1][3]:null
};
// "Missing in union" applying to names rather than positions is only an upper bound on actual union gaps.
// The nested object above describes intersection of name-level some-gap events, not a literal merged inventory.
C483.nameAnyAbsenceMembershipTransitions.missingInBothPoolsSomewhereBounds=C483.nameAnyAbsenceMembershipTransitions.missingInUnionBounds;
delete C483.nameAnyAbsenceMembershipTransitions.missingInUnionBounds;
function partition(ref,k,r){
 const H=ref.H[k][r],V=ref.V[k][r],U=ref.union[k][r],N=U[1],a=H[3],b=V[3],u=U[3];
 if(H[1]!==N||V[1]!==N||u>Math.min(a,b)||a+b-u>N)throw Error('literal position set triangle invalid');
 return {positionsInFixedLSlots:N,HOnlyVisible:b-u,VOnlyVisible:a-u,bothVisible:N-a-b+u,neitherVisible:u};
}
const scope={};
for(const [name,r] of [['bigram',1],['trigram',2]]){
 scope[name]={};
 for(const k of ['one','multi'])scope[name][k]={strict:partition(c381,k,r),maximalRuns:partition(c382,k,r)};
}
const B=scope.bigram.one,T=scope.trigram.one;
if(B.strict.neitherVisible!==3||B.maximalRuns.neitherVisible!==3||T.strict.neitherVisible-T.maximalRuns.neitherVisible!==2)
 throw Error('unexpected retained label position profile');
function orderBound(k){
 const J=c380[k].joint,B=c380[k].bigram,B1=c382.union[k][1],T1=c382.union[k][2],N=J[0];
 if(N!==4||B[0]!==N||B1[0]!==N||T1[0]!==N||B1[2]>T1[2])throw Error('same length-eligible cohort or tri→bi gate failed');
 const fullPrintedJoint=N-T1[2],fullPrintedBi=N-B1[2];
 const gainJ=fullPrintedJoint-J[1],gainB=fullPrintedBi-B[1];
 if(gainJ<0||gainB<0)throw Error('pool inclusion impossible');
 return {
  eligibleSlotsAtLeastThree:N,slotOrderCombinations:J[3],earlierJointPassingCombinations:J[4],
  laterPrintedOrderJointPassingSlots:fullPrintedJoint,newPrintedJointSlots:gainJ,
  laterAllOrdersJointPassingCombinationsLowerBound:J[4]+gainJ,
  laterAllOrdersBigramPassingCombinationsLowerBound:B[4]+gainB
 };
}
function solveBasics(slots,lengthSum,permSum,total,chars){
const fact=[1];for(let i=1;i<=8;i++)fact[i]=i*fact[i-1];
function patterns(len){
 const result=new Set();
 function rec(left,max,denom){if(!left){result.add(fact[len]/denom);return}for(let i=1;i<=Math.min(max,left);i++)rec(left-i,i,denom*fact[i])}
 rec(len,len,1);return [...result]
}
const ps={};for(let i=3;i<=8;i++)ps[i]=patterns(i);
const lengths=[];
function scan(l=[],sum=0){
 if(l.length!==slots){for(let i=l.at(-1)||3;i<=8&&sum+i<=lengthSum;i++)scan([...l,i],sum+i);return}
 if(sum!==lengthSum)return;
 let possible=new Set([0]);for(const k of l)possible=new Set([...possible].flatMap(a=>ps[k].map(b=>a+b).filter(x=>x<=permSum)));
 if(possible.has(permSum))lengths.push(l);
}scan();
const forms=[];
for(const l of lengths){
 const pairs=[...new Set(l)].map(n=>[n,l.filter(x=>x===n).length]);
 const solutions=[];
 function walk(i,r,s,v){
   if(i===pairs.length){if(!r&&!s)solutions.push(v);return}
   const [n,m]=pairs[i];
   if(i===pairs.length-1){if(r>=0&&r%m===0&&r*n===s)walk(i+1,0,0,[...v,r/m]);return}
   const next=pairs[i+1][0],last=pairs.at(-1)[0],lo=Math.max(0,Math.ceil((next*r-s)/(m*(next-n)))),hi=Math.min(Math.floor(r/m),Math.floor((last*r-s)/(m*(last-n))));
   for(let q=lo;q<=hi;q++)walk(i+1,r-m*q,s-n*m*q,[...v,q])
 }walk(0,total,chars,[]);forms.push({l,pairs,solutions});
}
return forms
}
function jointProfiles(A,B){
 const out=[];
 for(const X of A)for(const Y of B){
  const ls=[...new Set([...X.l,...Y.l])].sort((a,b)=>a-b);
  const w=ls.map(l=>[X.l.filter(x=>x===l).length,Y.l.filter(x=>x===l).length]);
  const ix=ls.map(l=>[X.pairs.findIndex(p=>p[0]===l),Y.pairs.findIndex(p=>p[0]===l)]);
  const solutions=[];
  for(const a of X.solutions)for(const b of Y.solutions){
   if(ix.some(([i,j])=>i>=0&&j>=0&&a[i]!==b[j]))continue;
   const q=ix.map(([i,j])=>i>=0?a[i]:b[j]);solutions.push({q,totals:[a.reduce((s,t)=>s+t,0),b.reduce((s,t)=>s+t,0)]});
  }
  if(solutions.length)out.push({lengths:[X.l,Y.l],ls,w,solutions});
 }
 return out;
}
function jointBounds(p,n,hits,pos){
 let ends=[null,null].map(()=>({lo:null,hi:null}));
 let supports=[];
 for(const {q,totals} of p.solutions){
  let matches=false;
  function filter(i,remaining,v){
   if(i===q.length){
     if(remaining.some(x=>x))return;
     let possible=new Set([0]),goal=pos.map((x,j)=>x-hits[j]),base=goal[1]+1, target=goal[0]*base+goal[1];
     for(let j=0;j<v.length;j++){
       const [A,B]=p.w[j], next=new Set();
       for(const code of possible)for(let extra=0;extra<=(p.ls[j]-n)*v[j];extra++){
        const u=Math.floor(code/base)+A*extra,z=code%base+B*extra;
        if(u>goal[0]||z>goal[1])break;
        next.add(u*base+z);
       }
       possible=next;
     }
     if(!possible.has(target))return;
     matches=true;
     for(let j=0;j<2;j++){
       const d=totals[j], H=v.reduce((a,b,i)=>a+(p.w[i][j]?b:0),0);
       if(!ends[j].lo||H*ends[j].lo[1]<ends[j].lo[0]*d)ends[j].lo=[H,d];
       if(!ends[j].hi||H*ends[j].hi[1]>ends[j].hi[0]*d)ends[j].hi=[H,d];
     }
     return;
   }
   const [A,B]=p.w[i];
   const min=Math.max(0,...[A,B].map((a,j)=>a?Math.ceil((remaining[j]-q.slice(i+1).reduce((s,x,k)=>s+x*p.w[i+1+k][j],0))/a):0));
   const max=Math.min(q[i], A?Math.floor(remaining[0]/A):q[i],B?Math.floor(remaining[1]/B):q[i]);
   for(let k=min;k<=max;k++)filter(i+1,[remaining[0]-A*k,remaining[1]-B*k],[...v,k]);
  }
  filter(0,hits,[]);
  if(matches)supports.push({q,totals});
 }
 return {ends,supports};
}

function collectC486C487(c379,c380){
 const names=['one','multi'], src=names.map(k=>{
   const L=c379[k].L,P=c379[k].ordinary, A=c380[k].trigram;
   if(L[0][0]!==4||L[0][0]!==A[0]||[1,2].some(i=>L[i][0]!==L[0][0]||
      P[i][0]!==P[0][0]||P[i][1]!==P[0][1]-i*P[0][0]))throw Error('inconsistent cohort');
   return {labelSlots:L[0][0],labelChars:L[0][1],orders:A[3],weightedRecords:P[0][0],weightedChars:P[0][1],
     labelAnyMiss:[L[1][2],L[2][2]],weightedAnyMiss:[P[1][2],P[2][2]],weightedMissingPositions:[P[1][3],P[2][3]]};
 });
 const [A,B]=src.map(s=>solveBasics(s.labelSlots,s.labelChars,s.orders,s.weightedRecords,s.weightedChars));
 const pairs=jointProfiles(A,B), C486={slotsPerCohort:4,eligibleLengths:[3,8],lockedAggregates:src,
  permutationCompatibleLengthMultisets:[A.map(p=>p.l),B.map(p=>p.l)],
  jointLengthProfiles:pairs.map(({lengths,solutions,w})=>{
   const shared=solutions.map(({q,totals})=>{const overlap=q.reduce((s,x,i)=>s+(w[i].every(Boolean)?x:0),0);
       return [totals[0],totals[1],overlap,totals[0]+totals[1]-overlap]});
   return {lengths,distinctCountVectors:solutions.length,
      rangesOfOneMultiSharedAndUnion:[0,1,2,3].map(j=>[Math.min(...shared.map(x=>x[j])),Math.max(...shared.map(x=>x[j]))])};
  })};
 const choose=(a,b,side)=>!a||((side==='lo'?1:-1)*(b[0]*a[1]-a[0]*b[1])<0)?b:a;
 const C487={windowOrders:[2,3],rates:[],profileCountVectorsSupportedBothWindowOrders:[],withinWordCrossOrderConstraintsNotApplied:true};
 const support=[];
 for(const [i,n] of [2,3].entries()){
   const hits=src.map(s=>s.weightedAnyMiss[i]),miss=src.map(s=>s.weightedMissingPositions[i]);
   const calc=pairs.map(p=>jointBounds(p,n,hits,miss));
   support.push(calc.map(x=>new Set(x.supports.map(s=>JSON.stringify(s.q)))));
   const unweightedByCohort=names.map((k,j)=>Object.fromEntries(['lo','hi'].map(side=>
       [side,calc.reduce((p,c)=>c.ends[j][side]?choose(p,c.ends[j][side],side):p,null)])));
   C487.rates.push({n,labelAnyMissFractions:src.map(s=>[s.labelAnyMiss[i],s.labelSlots]),unweightedByCohort,
      supportSizesByJointLengthProfile:calc.map(x=>x.supports.length)});
 }
 C487.profileCountVectorsSupportedBothWindowOrders=[...support[0].keys()].map(i=>[...support[0][i]].filter(k=>support[1][i].has(k)).length);
 return {C486,C487};
}

const {C486,C487}=collectC486C487(c379,c380);
console.log(JSON.stringify({c483ControlledKnownLatin:C483,c484ActualLegacySlotVisibility:scope,
 c485:{one:orderBound('one'),multi:orderBound('multi'),
    recoveredSingleWordTripletPositionsWhoseBothAdjacentBigramsWerePreviouslyInPool:T.strict.neitherVisible-T.maximalRuns.neitherVisible,
    expandedAllOrdersNotRerun:true},
 c486AnonymousCountConstraints:C486,c487SameControlUnweightedMissRates:C487,
 originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
