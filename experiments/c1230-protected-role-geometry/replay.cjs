'use strict';
function* permutations(a){
 if(!a.length){yield [];return;}
 for(let i=0;i<a.length;i++)for(const tail of permutations(a.filter((_,j)=>i!==j)))yield [a[i],...tail];
}
function permDistance(a,b,P){return a.reduce((n,v,i)=>n+ +(P[v]!==b[i]),0);}
function residual(a,b,AO,AP,u,v,P){
 let locked=0,left=0,right=0,both=0;
 a.forEach((z,i)=>{
  if(P[z]===b[i])return;
  if(AO[i]&&AP[i])both++;
  else if(AO[i])left++;
  else if(AP[i])right++;
  else locked++;
 });
 const usedO=Math.min(left,u), usedA=Math.min(right,v);
 const usedBoth=Math.min(both,u+v-usedO-usedA);
 return {nominal:locked+left+right+both,locked,left,right,both,residual:locked+left+right+both-usedO-usedA-usedBoth};
}
function formula(a,b,q,AO,AP,u,v){
 return Math.min(...[...permutations(Array.from({length:q},(_,i)=>i))].map(P=>residual(a,b,AO,AP,u,v,P).residual));
}
function neighbors(a,q,A,u){
 const all=[];
 function dfs(i,r,x){
  if(i===a.length){all.push(x);return}
  dfs(i+1,r,[...x,a[i]]);
  if(A[i]&&r)for(let v=0;v<q;v++)if(v!==a[i])dfs(i+1,r-1,[...x,v]);
 }
 dfs(0,u,[]);return all;
}
function brute(a,b,q,AO,AP,u,v){
 let d=a.length;const Ps=[...permutations(Array.from({length:q},(_,i)=>i))];
 for(const x of neighbors(a,q,AO,u))for(const y of neighbors(b,q,AP,v))for(const P of Ps)d=Math.min(d,permDistance(x,y,P));
 return d;
}
let checks=0;
for(const q of [2,3])for(let s=0;s<36;s++){
 const n=3+s%3, a=Array.from({length:n},(_,j)=>(s+j*(s%5+1))%q), b=Array.from({length:n},(_,j)=>(Math.floor(s/2)+j*j)%q);
 const AO=a.map((_,i)=>(s+i)%3>0),AP=b.map((_,i)=>(s+i*2+2)%4<2),u=s%3,v=Math.floor(s/3)%3;
 if(brute(a,b,q,AO,AP,u,v)!==formula(a,b,q,AO,AP,u,v))throw Error('small independent roster enumeration');
 checks++;
}
const a=[0,0,1,1],b=[0,1,0,1],AO=[false,true,true,false],AP=[true,false,false,true];
const P=[[0,1],[1,0]], details=P.map(p=>residual(a,b,AO,AP,1,1,p));
const moreOne=[...AO];moreOne[1]=false;
const one=formula(a,b,2,AO,AP,1,1);
if(one!==1||formula(a,b,2,moreOne,AP,1,1)!==1||details.some(o=>o.nominal!==2))throw Error('protected roster witness');
const occA=[0,0,1],occB=[0,1,0], editA=[false,false,true],editB=[false,true,false];
const occRelaxed=formula(occA,occB,2,editA,editB,1,1);
let occRequired=3;
for(const x of neighbors(occA,2,editA,1).filter(x=>new Set(x).size===2))for(const y of neighbors(occB,2,editB,1).filter(y=>new Set(y).size===2))for(const p of P)occRequired=Math.min(occRequired,permDistance(x,y,p));
if(occRelaxed!==0||occRequired!==1)throw Error('occupancy caveat witness');
const out={
 C1230:{prospectiveFixedPositionCohort:true,equalSizeClassPalettes:true,requiredOccupancy:false,independentRoleEditAvailability:true,geometryReassignmentNotLabelMisidentification:true},
 C1231:{forFixedBijectionEachRepairableDisagreementNeedsAtLeastOneEligibleRoleReassignment:true,oneReassignmentSufficesForThatDisagreement:true},
 C1232:{exactResidualMinimizedAcrossAllRelativeBijections:true,independentSmallNumericalChecks:checks},
 C1233:{unprotectedExactResidual:'max(0, nominal distance minus both geometry budgets)',sameQuantityGeneralLowerBoundOnly:true,syntheticResidualWithoutVsWithOccupiedClasses:[occRelaxed,occRequired]},
 C1234:{syntheticNominalDistance:2,syntheticGeometryBudgets:[1,1],coarseLowerBound:0,exactResidual:one,perBijectionCapacity:details,independentlyProtectingOneFurtherEligibleRoleInExampleChangesDistance:false},
 C1235:{labelRobustnessThreshold:'geometry residual > label erasures + 2 * label substitutions',exampleWithNoAdditionalLabelErrorsStillSeparates:true,exampleCanNeverGuaranteeOneLabelSubstitutionWithThesePositionsAlone:true},
 C1236:{measurementsOnHistoricalMaterial:0,originalDataRead:false,independentManuscriptReadings:0}
};
process.stdout.write(JSON.stringify(out)+'\n');
