'use strict';
const base=[3,3,1,1,...Array(59).fill(0)];
const rows=[];
for(let k=1;k<=3;k++){
 const targetAfterOne=2,erasurePossible=k<=targetAfterOne,changesForErasure=erasurePossible?base.reduce((z,c)=>z+Math.max(0,c-(k-1)),0):null;
 const replacementPossible=k<=targetAfterOne&&k>=2,changesForReplacement=replacementPossible?base.reduce((z,c)=>z+Math.max(0,c-(k-2)),0):null;
 rows.push({k,minCellDowngradesKnownErasure:changesForErasure,minCellDowngradesUnknownReplacement:changesForReplacement});
}
function maxRange(bits,s,e,fn){
 let y=bits.reduce((a,b)=>a+b,0),n=bits.length;
 return fn(
  Math.min(n,y+e),
  Math.max(0,y-s-e)
 );
}
function brute(bits,s,e){
 let lo=Infinity,hi=-Infinity;const N=bits.length;
 function run(i,r,q,t){
   if(i===N){lo=Math.min(lo,t);hi=Math.max(hi,t);return;}
   run(i+1,r,q,t+bits[i]);
   if(r<s)run(i+1,r+1,q,t);
   if(q<e)run(i+1,r,q+1,t+1-bits[i]);
 }
 run(0,0,0,0);return [hi,lo];
}
const sim=[];
for(let h=0;h<=6;h++)for(let s=0;s<=2;s++)for(let e=0;e<=2;e++){
 const target=Array(3+h).fill(1),falseBest=[1,1,1,...Array(h).fill(0)];
 const [hi]=brute(falseBest,s,e),[,lo]=brute(target,s,e);
 if(hi!==maxRange(falseBest,s,e,x=>x)||lo!==maxRange(target,s,e,(_,x)=>x))throw Error('incorrect extreme');
 if((lo>hi)!==(h>s+2*e))throw Error('incorrect minimum');
 sim.push({h,s,e,hi,lo});
}
const out={
 C1404:{target:[1,1,1,null],r1UnanimousControl:[1,1,1,null],RNotIndependentRegistration:true,oldControlCompoundPositiveCounts:[3,3,1,1],otherControlsWithNoCompoundPositive:59,otherControlsUnadmittedAmongAllThree:55},
 C1405:{rows,countUnit:'one compound-positive cell',faultUnit:'one entire witness column',oldStatusesDoNotImplyTrueLabels:true},
 C1406:{forK2AndKnownErasure:{minCellDowngrades:4,minWitnessColumnsChanged:2},forK2AndUnknownReplacement:{minCellDowngrades:8,minWitnessColumnsChanged:3}},
 C1407:{newIdealRegisteredWitnessesRequired:'h > s + 2e',unknownOneNeeds:3,knownOneMissingNeeds:2,finiteCasesVerified:sim.length},
 C1408:{originalManuscriptEditsPerformed:false,independentNewObservationsAvailable:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));
