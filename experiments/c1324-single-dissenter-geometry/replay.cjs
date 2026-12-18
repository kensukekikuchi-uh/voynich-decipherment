'use strict';
const x=[{"pairCounts":[0,5,4],"profiles":[[5,1,1]],"possiblePairOnlyFlags":[1]},{"pairCounts":[1,4,4],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[1,5,3],"profiles":[[5,1,1]],"possiblePairOnlyFlags":[1]},{"pairCounts":[2,3,4],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[2,4,3],"profiles":[[4,1,0],[4,3,1],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[2,5,2],"profiles":[[5,1,1]],"possiblePairOnlyFlags":[1]},{"pairCounts":[3,2,4],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[3,3,3],"profiles":[[3,3,0],[4,1,0],[4,3,1],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[3,4,2],"profiles":[[4,1,0],[4,3,1],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[3,5,1],"profiles":[[5,1,1]],"possiblePairOnlyFlags":[1]},{"pairCounts":[4,1,4],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[4,2,3],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[4,3,2],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[4,4,1],"profiles":[[4,1,0],[5,1,1]],"possiblePairOnlyFlags":[0,1]},{"pairCounts":[4,5,0],"profiles":[[5,1,1]],"possiblePairOnlyFlags":[1]}];
const all=[];
for(const a of x)for(const [D,M,d2] of a.profiles){
 const [hu,hv,uv]=a.pairCounts,Y=M-d2;
 const lone=[(hu+hv-uv-Y-d2)/2,(hu+uv-hv-Y+d2)/2,(hv+uv-hu-Y-d2)/2];
 if(lone.some(n=>!Number.isInteger(n)||n<0)||lone.reduce((a,b)=>a+b,0)!==D-M)throw Error('incidence inversion');
 all.push({p:a.pairCounts,D,M,d2,Y,lone});
}
const unique=a=>[...new Set(a.map(v=>v.join(',')))].sort().map(x=>x.split(',').map(Number));
const allIncident=unique(all.filter(o=>o.p.includes(0)).map(x=>x.p));
const fourSame=all.filter(o=>o.lone.includes(4));
const threeOnly=unique(fourSame.map(x=>x.p));
const all3WithoutDistinct=unique(all.filter(o=>o.Y===0).map(o=>o.p));
const loneBounds=[0,1,2].map(j=>[Math.min(...all.map(a=>a.lone[j])),Math.max(...all.map(a=>a.lone[j]))]);
const possibleY=[...new Set(all.map(r=>r.Y))].sort((a,b)=>a-b);
if(JSON.stringify(allIncident)!=='[[0,5,4],[4,5,0]]'||JSON.stringify(threeOnly)!=='[[0,5,4],[4,1,4],[4,5,0]]'||fourSame.some(v=>v.d2!==1||v.Y!==0)||all3WithoutDistinct.length!==15||possibleY.join()!=='0,1,2,3')throw Error('old vector diagnosis');
const comp={};
for(const o of all){const k=[o.D,o.M,o.d2].join();comp[k]??=new Set();comp[k].add(o.lone.join());}
const profiles=Object.fromEntries(Object.entries(comp).sort().map(([k,v])=>[k,v.size]));
const bestRemovalProfile={};
for(const o of x){const k=Math.min(...o.pairCounts);bestRemovalProfile[k]=(bestRemovalProfile[k]??0)+1;}
if(Object.values(profiles).join()!=='1,10,3,15'||Object.values(bestRemovalProfile).join()!=='2,5,7,1')throw Error('joint refinements');
const out={
 C1324:{scope:'fixed r3 individual-star editorial cohort; six triples and one HV pair only',oldFeasiblePairVectorCount:x.length,actualVectorUnobserved:true},
 C1325:{vectorOrder:['HU','HV','UV'],vectorsWithAllDisagreementPairsIncidentToOneVersion:allIncident,possibleSuchVersion:['V','H'],cannotIncidentAllToU:true,otherVectorsLeaveSomeDifferenceAfterAnySingleRemoval:x.length-allIncident.length},
 C1326:{projectionsWithFourTripleDisagreementsAllLoneSameWitness:fourSame.map(({p,lone,d2,Y})=>({p,lone,d2,Y})),loneCountBoundsH_U_V:loneBounds,allowedLoneCountAllocationsByJointProfile:profiles},
 C1327:{tripleOnlySingleLoneWitnessPossibleVectors:threeOnly,tripleOnlyUCase:[4,1,4],UCaseStillHasHVPairDisagreement:true,UCaseDoesNotForceSingleLoneWitness:true},
 C1328:{allDistinctTripleSitePossibleCounts:possibleY,noAllDistinctTriplesCompatibleWithEveryOldPairVector:true,residualBestDropPairDifferenceHistogram:bestRemovalProfile},
 C1329:{intrinsicPairOnlyDisagreementCannotAttributeTruth:true,distinguishTripleAndPairOnlyOpportunity:true},
 C1330:{actualLoneWitnessConfigurationUnobserved:true,independentPhysicalRegistrationStillRequired:true},
 C1331:{originalDataRead:false,oldReplayExecuted:false,verifiedManuscriptReadings:0}
};
process.stdout.write(JSON.stringify(out)+'\n');
