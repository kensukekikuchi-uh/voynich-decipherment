'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["3fb00f31f62d4bca857ed33aaa1e5b1d299770ad6e896562a4a7dc3b4d15a492","a055a382c506c4a0cacf944720fc92a3a0e635e7ac54437ad51b8df210dc9eb5","54606ee83ca2f9700b6b367d48db03cf4097ca0d05b0b98948cd0a2efbc54990","20d3c8e4d69f5d2005374e05649128fe3a68361eff2b43f9f0542c6fd78c927a","d762ff3c2725e266cd4d7b8eb1134728c28d76c7e33552da43908bf7da632a46"];
if(process.argv.length!==7)throw Error('pass five pinned anonymous results');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');return JSON.parse(b.toString('utf8'));});
function run([sites,prior,ex,margin,outside]){
const span=n=>Array.from({length:n},(_,i)=>i);
function* choose(A,k,start=0,P=[]){if(!k){yield P;return}for(let i=start;i<=A.length-k;i++)yield*choose(A,k-1,i+1,[...P,A[i]])}
const occupancy=Object.values(sites.C501.panels).map(x=>x.siteOccupancyByAdmittedWitnessCount);
const triplesOrQuads=occupancy.map(x=>x[3]+x[4]), affected=prior.C612.requiredIndividualStarDisagreementSitesByPanel.map((x,i)=>x-(i===2?1:0));
if(triplesOrQuads.join()!=='24,18,6'||affected.join()!=='5,10,4'||sites.C505.f68r3.admissibleOnlyPairMasks.join()!=='HV'||sites.C506.pairOrder.join()!=='HU,HV,UV')throw Error('wrong rival-comparison scope');
const allAgree=triplesOrQuads.map((x,i)=>x-affected[i]);
const H=[1,0,0], U=[0,1,0], V=[0,0,1], E=[0,0,0], X=[0,1,2], W=[E,H,U,V,X];
const pairs=[[0,1],[0,2],[1,2]];
const vec=(T,hv)=>pairs.map(([a,b],i)=>T.filter(v=>v[a]!==v[b]).length+(i===1?hv:0));
const sum=a=>a.reduce((x,y)=>x+y,0);
const marks=(a)=>a===E?[]:a===X?[2,3]:[2];
const vecs=new Set(), allowed=[];
for(let s=0;s<5**6;s++){
 let q=s, T=[];for(let j=0;j<6;j++){T.push(W[q%5]); q=Math.floor(q/5);}
 for(let p=0;p<=1;p++){
  const vs=vec(T,p);if(sum(vs)!==sites.C501.panels.f68r3.difference)continue;
  const markOptions=T.map(marks).concat([p?[1]:[]]);
  if(![...choose(span(7),2)].some(([a,b])=>markOptions[a].some(x=>markOptions[b].some(y=>x+y===4))))continue;
  vecs.add(vs.join());
  for(const a of [H,V]){
   if(!T.every(t=>t===a||t===E))continue;
   if(!p||T.filter(t=>t===a).length!==4||!prior.C611.allowedR3DisagreementProfilesUnderEachOneWitnessException.some(r=>r[1].join()===vs.join()))throw Error('invalid true r3 board');
   allowed.push({T,a,p});
  }
 }
}
if([...vecs].sort().join(';')!==sites.C506.disagreementVectors.map(x=>x.join()).sort().join(';'))throw Error('r3 compatibility archive mismatch');
const probe=[];
function check(k){
 let masks=0, masksBoth=0;
 for(const I of choose(span(6),k)){
  const m=new Map();
  for(const {T,a} of allowed){
   const s=I.map(i=>T[i].join()).join(';');if(!m.has(s))m.set(s,new Set());m.get(s).add(a);
  }
  masks++;if([...m.values()].some(t=>t.size===2))masksBoth++;
 }
 return {testedFixedSubsets:masks,subsetsThatMayRetainBoth:masksBoth};
}
for(let k=1;k<=3;k++)probe.push(check(k));
if(probe[1].subsetsThatMayRetainBoth!==15||probe[2].subsetsThatMayRetainBoth!==0)throw Error('sampling discrimination mismatch');
let swapChecks=0;
for(const {T,a,p} of allowed)for(const i of span(6))if(T[i]===a){
 const o=T.map((v,j)=>i===j?(a===H?V:H):v);
 if(!vecs.has(vec(o,p).join())||o.every(v=>v===a||v===E)||o.every(v=>v===(a===H?V:H)||v===E))throw Error('counter-completion');
 // Both comparable multiword sites can be placed among the unchanged outlier triples.
 if(o.filter(v=>v===a).length<2)throw Error('multiword sites');
 swapChecks++;
}
const C696={separateIndividualStarPopulation:63,atLeastThreeVersionsByPanel:triplesOrQuads,nonunanimousAtLeastThreeUnderModelByPanel:affected,remainingHVOnlyNonunanimousUnderModel:1,r3FixedProbe:{worstEnough:3,twoNotEnough:true,probe,uniformWithoutReplacementMissAtK1K2K3:[[1,3],[1,15],[0,1]]},doesNotEstablishGlobalFit:true};
const C697={underModelTwoComparableMultiwordSitesAreBothDifferingTriplesAndTheMultiwordWitnessIsTheException:true,choosingOnlyTriplesWithoutComparableMultiword:{sites:4,nonunanimousUnderModel:2,worstEnough:3,uniformWithoutReplacementMissAtK1K2K3:[[1,2],[1,6],[0,1]]},ifOneOriginalComparableMultiwordWitnessWereAvailableItsIdentityWouldEliminateTheOtherCandidate:true,actualEligibleRoleIdentityLookups:0};
const C698={fullModelVerification:{adaptiveWorstSiteReveals:sum(triplesOrQuads),necessaryAndSufficientOnCompatibleBoardsToRevealAllHighOccupancyDisagreements:sum(affected),adversarialEarlyUnanimousSitesByPanel:allAgree,lowerBoundChangesOneUnobservedHighOccupancyException:true,r3SingleSwapCounterCompletions:swapChecks,nonModeledNamedMultiwordRoleReleaseCouldChangeAuditDesign:true},independentPhysicalTruthNotScored:true};
const allEx=ex.C643, n=allEx[0].excludedEligible;
const singles=allEx.map(x=>x.excludedShapeDivisionCounts[1]);
if(n!==8||singles.join()!=='4,4,4'||!ex.C644.allEightExcludedEligibleInAllThree)throw Error('wrong example cohort');
const noNew=outside.C656, header=margin.C647;
const div=header.anonymousFixtureMatchesWholeFoldAndOutsideReportedCounts.map(x=>x.outsideExcluded.slice(-2));
if(header.commonOutsideNumberOfEditionsPositiveHistogram.join()!=='84,1,1,4'||noNew.commonEligible!==90||noNew.commonAllThreeSingleDivision!==4||div.map(x=>x.join()).join(';')!=='4,1;10,0;8,1')throw Error('wrong common table');
const P=[...choose(span(n),4)].map(x=>new Set(x));
const ints=[...choose(span(3),2)];
const j=new Set(), w=new Set(), maximums=new Set(), perPair=ints.map(()=>new Set());let fixtures=0;
for(const A of P)for(const B of P)for(const C of P){
 const ed=[A,B,C], m=span(n).filter(i=>ed.filter(s=>s.has(i)).length>=2);
 j.add(m.length);
 for(let i=0;i<n;i++)w.add(m.length-(m.includes(i)?1:0));
 const p=ints.map(([x,y])=>[...ed[x]].filter(i=>ed[y].has(i)).length);
 p.forEach((v,i)=>perPair[i].add(v));maximums.add(Math.max(...p));fixtures++;
}
const range=S=>[Math.min(...S),Math.max(...S)];
const possibleOutside=ints.map(()=>new Set());
for(const t of outside.C657.anonymousCompatibleOneAndTwoPositiveMembershipAssignments){
 for(let i=0;i<ints.length;i++){
  possibleOutside[i].add(4);
  if(ints[i].map(j=>allEx[j].edition).join()===t.twoPositiveEditions.join()&&ints[i].every(j=>j!==0)){
   // The observed single RF multiple may be this site or an RF-positive site outside common.
   if(t.positivesOutsideCommon[2]<1)throw Error('needed RF outside opportunity');
   possibleOutside[i].add(5);
  }
 }
}
if(range(j).join()!=='2,6'||range(w).join()!=='1,6'||range(maximums).join()!=='2,4'||possibleOutside.map(x=>range(x).join()).join(';')!=='4,4;4,4;4,5')throw Error('herbal bound verification');
const C699={uniqueCompleteDivisionInAtLeastTwoOfThree:{exampleAssociatedBound:[range(j),8],outsideCommonBound:[[4,5],90],afterAnyOneExampleEvaluationRemoval:[range(w),7],enrichmentLowerBound:[7,36],enrichmentLowerBoundAfterAnyOneEvaluationRemoval:[11,126],anonymousExampleMarginalAllocations:fixtures},newModelFittingOrSemanticValidation:false};
const C700={pairVersionOrder:ints.map(x=>x.map(i=>allEx[i].edition)),exampleQualifiedBoundsByAnyOneFixedPair:perPair.map(range),exampleBestPairRange:range(maximums),outsideCommonUniqueBoundsByFixedPair:possibleOutside.map(range),extraOutsideOpportunityRequiresBothITAndRFAndRFSingleDivision:true,actualPairSpellingOrCutIdentityNotObserved:true};
return {C696,C697,C698,C699,C700,independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(previous)));
