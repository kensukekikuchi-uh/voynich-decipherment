'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["a2e5b0cc8f9c56cec03b6592fc2f0ccb54b7007cfe5872767c34d25ae2d32f14","af1d73633cf6168de83f3ba9dd372d9ff1f7bdf11f38aa2fe75dd7527bb5bb70"];
if(process.argv.length!==4)throw Error('pass two pinned results');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');return JSON.parse(b.toString('utf8'));});
function run([archive,existing]){
const prior=archive.c341['2'],H=prior['H>V'],V=prior['V>H'];
const n=H.denominators[1];
if(n!==44||H.denominators[0]!==n||V.denominators[0]!==n+1||V.denominators[1]!==n||existing.C569.sameTwoWordEligibleIdCount!==n)throw Error('wrong row universe');
const over=(a,b,n)=>[Math.max(0,a+b-n),Math.min(a,b)];
const span=n=>Array.from({length:n},(_,i)=>i);
const r=(a,b)=>{const g=(x,y)=>y?g(y,x%y):x;const f=g(a,b);return f?[a/f,b/f]:null;};
const C701=[],C702=[];
function notBothUnique(a,b){
 const A=[a[0],a[1],n-a[0]-a[1]],B=[b[0],b[1],n-b[0]-b[1]],C=[];
 for(let p=0;p<=Math.min(A[0],B[0]);p++)for(let q=0;q<=Math.min(A[0]-p,B[1]);q++)for(let i=0;i<=Math.min(A[1],B[0]-p);i++)for(let j=0;j<=Math.min(A[1]-i,B[1]-q);j++){
  const tail=B[2]-(A[0]-p-q)-(A[1]-i-j);
  if(tail>=0)C.push(q+i+j);
 }
 return [Math.min(...C),Math.max(...C)];
}
for(const m of ['L','E','S','M']){
 const a=H[m].exposed,b=V[m].exposed;
 const t=over(a[0]+a[1],b[0]+b[1],n),w=Math.min(a[4],b[4]);
 const s=over(a[0],b[0],n), z=Math.min(a[2],b[2]);
 const mayBeUnique=x=>[Math.max(0,x[2]-(x[4]-x[1]-x[2])),x[2]];
 C701.push({method:m,sameNumericRowReciprocalBound:t,reciprocalSameRowWithCompetitorInAtLeastOneDirectionBounds:notBothUnique(a,b),nonmatchingNumericRowReciprocalUpper:w,allCandidateEdgeReferencePrecisionLower:r(t[0],t[0]+w),nonmatchingUpperWithOutsideReverseRowIncluded:Math.min(H[m].all[4],V[m].all[4]),unpairedOutsideReverseNonmatchingEdgeTotal:V[m].all[4]-b[4],forwardNonmatchingEdgesWithoutReverseWithinScopeAtLeast:a[4]-w});
 C702.push({method:m,sameNumericRowReciprocalBothOriginalSingletonBound:s,nonmatchingNumericRowReciprocalBothOriginalSingletonUpper:z,originalSingletonNonmatchingQueriesByDirection:[mayBeUnique(a),mayBeUnique(b)],referencePrecisionLowerIfAnyAccepted:r(s[0],s[0]+z)});
}
if(C702[0].sameNumericRowReciprocalBothOriginalSingletonBound.join()!==existing.C569.mutuallyUniqueLiteralBounds.join())throw Error('short scope mismatch');
const l=archive.c342['H>V'].E1.exposed,k=archive.c342['V>H'].E1.exposed;
const lg=over(l[0],k[0],archive.c342['H>V'].exposure[1]);
if(l[4]||k[4]||lg.join()!==existing.C565.mutualAfterBounds.join())throw Error('long archive mismatch');
C702.push({method:'four-word E1 with both original singleton',sameNumericRowReciprocalBothOriginalSingletonBound:lg,nonmatchingNumericRowReciprocalBothOriginalSingletonUpper:0,referencePrecisionLowerIfAnyAccepted:[1,1]});
const total=a=>a.reduce((x,y)=>x+y,0);
const mapCost=(X,Y,f)=>span(X[0].length).map(j=>total(f.map((b,a)=>Math.max(0,X[a][j]-Y[b][j]))));
function* maps(n,q,into=[]){if(into.length===n){yield into;return}for(let j=0;j<q;j++)if(!into.includes(j))yield* maps(n,q,[...into,j]);}
const allVectors=(X,Y)=>[...maps(X.length,Y.length)].map(f=>mapCost(X,Y,f));
const sumGap=allVectors([[3,3],[1,1]],[[3,1],[1,3]]);
const argGap=allVectors([[2,2,2],[1,1,1]],[[2,2,0],[1,1,3]]);
if(sumGap.map(x=>x.join()).join(';')!=='0,2;2,0'||argGap.map(x=>x.join()).join(';')!=='0,0,2;1,1,1')throw Error('bad examples');
const pairs=[];for(let x=0;x<4;x++)for(let y=x+1;y<4;y++)pairs.push([x,y]);
const X=span(4).map(a=>pairs.map(()=>a<2?2:1));
const Y=span(4).map(b=>pairs.map(q=>q.includes(b)?2:1));
const all=allVectors(X,Y);
const fits=x=>x.every(t=>t<=1);
const omit=span(6).map(i=>all.filter(v=>fits(v.filter((_,j)=>j!==i))).length);
if(all.some(fits)||omit.some(n=>n!==4)||all.some(v=>v.filter(c=>c===2).length!==1||v.filter(c=>c===0).length!==1))throw Error('six-slot proof');
function withPairConflicts(X,Y){
 const d=(a,b)=>span(X[0].length).map(i=>Math.max(0,X[a][i]-Y[b][i]));
 const edges=X.map((_,a)=>span(Y.length).map(b=>({b,v:d(a,b)})).filter(e=>fits(e.v)));
 const order=span(X.length).sort((a,b)=>edges[a].length-edges[b].length);
 function explore(i,P){
  if(i===X.length)return true;
  return edges[order[i]].some(e=>P.every(p=>p.b!==e.b&&p.v.every((x,j)=>x+e.v[j]<=1))&&explore(i+1,[...P,e]));
 }
 return {fit:explore(0,[]),wide:edges.some(e=>e.length>2)};
}
let seed=34462,wide=0,narrow=0,fitsN=0;
const rand=n=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)>>>16)%n;
for(let s=0;s<640;s++){
 const a=1+rand(4),b=a+rand(5-a),k=1+rand(6),AX=span(a).map(()=>span(k).map(()=>0)),BY=span(b).map(()=>span(k).map(()=>0));
 for(let i=0;i<k;i++){
  const len=1+rand(8);
  for(const j of span(len)){AX[rand(a)][i]++;BY[rand(b)][i]++;}
 }
 const one=withPairConflicts(AX,BY),two=allVectors(AX,BY).some(fits);
 if(one.fit!==two)throw Error('invalid pair encoding');
 if(one.wide)wide++;else narrow++;
 if(two)fitsN++;
}
const C703={twoWordSlotSharedCostsUnderTwoKeys:sumGap,unweightedAndAnyNonnegativeWeightedLowerBoundMayPassWhileNoKeyWorks:true,otherExampleKeyCosts:argGap,leastSummedCostCanSelectAViolatingKeyEvenWhenAnotherKeyIsFeasible:true,entirelyArtificial:true};
const C704={sixWordSlotCounterexample:{allOneSlotOptimalCostsZero:true,allFiveSlotSubsetsFit:true,fitKeyCountsPerFiveSlotSubset:omit,allSixNoFit:true,bothLeftAndRightFourActiveLetters:true,allBindingEdgesPassPerSlotSingleEdgePruning:true,minimumTotalCostSix:true},exactBudgetOneTest:'forbid any binding with deficit >=2 in a slot and any two distinct bindings each with deficit 1 in the same slot; separately enforce one global injection',binaryTailWhenAllDomainsHaveAtMostTwoChoices:true,syntheticChecks:{fixtures:wide+narrow,wide,narrow,fits:fitsN}};
const rec=C702[0].sameNumericRowReciprocalBothOriginalSingletonBound;
const tuple=[];
for(let a=lg[0];a<=lg[1];a++)for(let b=rec[0];b<=rec[1];b++)for(let i=Math.max(0,a+b-n);i<=Math.min(a,b);i++)tuple.push([a+b-i,b-i,a-i]);
const ranges=k=>[Math.min(...tuple.map(x=>x[k])),Math.max(...tuple.map(x=>x[k]))];
const C705={pairedEligibleOuterDenominator:n,afterReservingLongCorrectPairsThenOriginalUniqueShortPairs:{correctPairCountBounds:ranges(0),addedCorrectOverLongOnlyBounds:ranges(1),addedCorrectOverShortOnlyBounds:ranges(2),nonmatchingRowPairsAtMost:1,ifOneNonmatchingPairSurvivesTruePairCountAtMost:42},survivingShortNonmatchingPairRequiresBothEndsOutsideReservedLongPairs:true,originalSingletonCountsNotRecomputedAfterFiltering:true,noActualPairIdentitiesAvailable:true};
return {C701,C702,C703,C704,C705,referenceMeansSameEditorialNumberOnly:true,independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(previous)));
