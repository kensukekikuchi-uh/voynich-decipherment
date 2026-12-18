'use strict';
const N=30;
const mod=(x,q)=>((x%q)+q)%q;
const gcd=(a,b)=>b?gcd(b,mod(a,b)):a;
const minMultipleEdit=(x,q)=>Math.min(mod(x,q),mod(-x,q));
const factorial=n=>Array.from({length:n},(_,i)=>BigInt(i+1)).reduce((a,b)=>a*b,1n);
// These are the two already reviewed C303–C304 documentary counts for
// figure-near labels, not a new scrape or a claim about exact drawn sites.
const counts=[29,15], gs=gcd(...counts);
const divisors=Array.from({length:N-1},(_,i)=>i+2).filter(q=>N%q===0);
const rotations=Array.from({length:N-1},(_,i)=>i+1).map(s=>[s,N/gcd(N,s)]);
const C811={nearFigureLabelCounts:{Pisces:counts[0],Aries:counts[1]},
 centralStarsAndMonthNamesNotPooled:true,
 assumedThirtyCellModelNontrivialRotationsCompatibleWithPiscesTotal:
  rotations.filter(([,q])=>counts[0]%q===0).map(([s])=>s),
 equalNumberOfRepetitionBlocksCompatibleWithBothTotals:gs===1?[1]:[],
 integerCountRepairDistanceForCommonThirtyCellRotationOrbitSize:
 Object.fromEntries(divisors.map(q=>[q,counts.map(x=>minMultipleEdit(x,q)).reduce((a,b)=>a+b,0)])),
 twoPanelTotalsCompatibleWithOneCountEditAllowingNontrivialOrbitSizes:
 Object.fromEntries([[30,15],[28,15],[29,14],[29,16]].map(([x,y])=>[[x,y].join(','),
   divisors.filter(q=>x%q===0&&y%q===0)])),
 actualThirtyCellRegistrationAndCompletenessUnknown:true};
const rules=[-1,1].flatMap(sign=>Array.from({length:N},(_,a)=>[sign,a]));
const value=([s,a],i)=>mod(a+s*i,N);
const withFirst=rules.filter(x=>value(x,0)===0);
if(withFirst.length!==2||withFirst.filter(x=>value(x,15)===15).length!==2||
 withFirst.filter(x=>value(x,1)===1).length!==1)throw Error('orientation constraints');
function dist(S){
 let min=Infinity;
 for(const [i,a] of rules.entries())for(const b of rules.slice(i+1)){
  const d=S.reduce((z,p)=>z+(value(a,p)!==value(b,p)),0);min=Math.min(min,d);
 }
 return min;
}
// Verify on every unordered pair of physical positions, and on a representative
// anchor set for each larger size in both antipodal strata when possible.
for(let i=0;i<N;i++)for(let j=i+1;j<N;j++){
 if(dist([i,j])!==(j-i===N/2?0:1))throw Error('antipodal anchors');
}
for(let k=1;k<=N;k++){
 if(k<=N/2&&dist(Array.from({length:k},(_,i)=>i))!==k-1)throw Error('unpaired anchor distance');
 if(k>=2){
  const S=[0,N/2,...Array.from({length:N},(_,i)=>i).filter(x=>x!==0&&x!==N/2).slice(0,k-2)];
  if(dist(S)!==k-2)throw Error('paired anchor distance');
 }
}
const C813={modelAssumesNumericCyclicNeighborPreservation:true,
 unrestrictedAssignmentsWithoutThatNumericAssumption:factorial(N).toString(),
 unrestrictedStartAndDirectionAssignmentsUnderThatAssumption:rules.length,
 withOneIndependentNumericAnchor:withFirst.length,
 withTwoConsistentIndependentNumericAnchors:{antipodal:2,nonantipodal:1},
 withTwoInconsistentIndependentNumericAnchors:0,
 minimumAnchorDistanceForGivenPositiveAnchorCount:{noAntipodalPair:'k - 1',containsAntipodalPair:'k - 2'},
 guaranteeIndependentAnchorsNeeded:{
  oneKnownErasureAndNoWrongValues:{noAntipodalPair:3,containsAntipodalPair:4},
  oneArbitraryWrongValueNoErasure:{noAntipodalPair:4,containsAntipodalPair:5},
  oneWrongValueAndOneKnownErasure:{noAntipodalPair:5,containsAntipodalPair:6}
 },
 geometricOccupancyAndMeaningOfAnchorNotEstablished:true};
function perms(xs){
 if(!xs.length)return [[]];
 return xs.flatMap((v,i)=>perms(xs.slice(0,i).concat(xs.slice(i+1))).map(t=>[v,...t]));
}
const digits=[2,6,7], maps=perms(digits), rowCounts=[[2,2,2],[1,1,1],[0,0,0]];
const checking=(a,row)=>row.reduce((z,m,i)=>z+m*a[i],0);
if(maps.some(m=>rowCounts.some((r,i)=>checking(m,r)!==[30,15,0][i])))throw Error('sum symmetry');
const toyClassesMaps=maps.flatMap(x=>perms([1,9]).map(y=>[...x,...y]));
const toyRows=[[2,2,2,0,0],[0,0,0,3,3],[1,1,1,1,1]];
if(toyClassesMaps.some(x=>toyRows.some((r,i)=>checking(x,r)!==[30,30,25][i])))throw Error('multi class sum symmetry');
const toyAfter=toyClassesMaps.filter(x=>x[0]===2&&x[1]===6&&x[3]===1).length;
const C814={hypotheticalIdenticalCountColumns:3,
 illustrativeThreePlusTwoClassAssignmentsBeforeAfterMinimalClassAnchors:[toyClassesMaps.length,toyAfter],
 possibleInjectiveValueAssignmentsForTheFixedClassMultiset:maps.length,
 illustrativeFirstRowSum:30,
 residualAssignmentsAfterDistinctSymbolExactValueAnchorsZeroOneTwo:[maps.length,
  maps.filter(a=>a[0]===digits[0]).length,maps.filter(a=>a[0]===digits[0]&&a[1]===digits[1]).length],
 assignmentsWithinIndependentlyKnownDigitClass:'m!',
 errorFreeDirectPerSymbolAnchorsSufficientAndNecessaryToBreakOnlyThatClassPermutation:'m - 1',
 actualManuscriptEqualColumnsOrKnownClassMultisetsUnobserved:true,
 originalSourcesRead:false,independentlyVerifiedManuscriptReadings:0};
for(const x of [{C811},{C813},{C814}])console.log(JSON.stringify(x));
