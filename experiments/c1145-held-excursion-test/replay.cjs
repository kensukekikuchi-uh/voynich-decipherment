'use strict';
function* vec(n,labels){if(!n){yield [];return}for(const x of labels)for(const y of vec(n-1,labels))yield [x,...y]}
function runs(v){return v.reduce((n,x,i)=>n+Number(x===1&&(i===0||v[i-1]===0)),0)}
function analytic(z){
 const v=[0,...z,0],obs=v.flatMap((x,i)=>x===2?[]:[[i,x]]);
 let lo=0,hi=0;
 for(let i=0;i+1<obs.length;i++){
  const [j,a]=obs[i],[k,b]=obs[i+1];
  lo+=Number(a===0&&b===1);
  hi+=Math.floor((k-j+b-a)/2);
 }
 let w1=0,best=-Infinity,ending=-Infinity;
 for(const x of z){const gain=x===2?0:x?1:-1;w1+=Number(x===1);ending=Math.max(gain,ending+gain);best=Math.max(best,ending);}
 return {lo,hi,staticDistance:w1,oneDistance:best===-Infinity?null:w1-best};
}
let cases=0,sched=0;
for(let n=0;n<=7;n++)for(const z of vec(n,[0,1,2])){
 const S=new Set(),G=[Infinity,Infinity];
 for(const v of vec(n,[0,1])){
  const d=v.reduce((t,x,i)=>t+Number(z[i]!==2&&z[i]!==x),0),r=runs(v);
  if(!d)S.add(r);
  if(r===0||r===1)G[r]=Math.min(G[r],d);
 }
 const a=analytic(z);
 if(a.lo!==Math.min(...S)||a.hi!==Math.max(...S)||S.size!==a.hi-a.lo+1||a.staticDistance!==G[0]||a.oneDistance!==(G[1]<Infinity?G[1]:null))throw Error("run bounds");
 cases++;
}
for(let n=1;n<=12;n++)for(let L=1;L<=n;L++)for(let r=1;r<=L;r++){
 const R=n%L,minimum=Math.floor(n/L)*r+Math.max(0,R+r-L);
 const certified=Array.from({length:n},(_,i)=>Number(i%L>=L-r));
 if(certified.reduce((a,b)=>a+b,0)!==minimum)throw Error('size');
 const ok=(v)=>Array.from({length:n-L+1},(_,i)=>v.slice(i,i+L).reduce((a,b)=>a+b,0)).every(x=>x>=r);
 if(!ok(certified))throw Error('periodic cover');
 let brute=Infinity;
 for(const v of vec(n,[0,1]))if(ok(v))brute=Math.min(brute,v.reduce((a,b)=>a+b,0));
 if(brute!==minimum)throw Error('sample budget');
 sched++;
}
const out={
 C1145:{observationGate:'independently frozen discrete ordering and baseline endpoints, interior values 0/1/unknown',actualManuscriptSequenceAvailable:false},
 C1146:{exactMinimumRuns:'sum indicators 0 to 1 across consecutive known flags',exactMaximumRuns:'sum floor((unknown gap length + 1 + ending flag - starting flag)/2)',allIntegerRunCountsBetweenBoundsAttainable:true,syntheticPartialSequencesChecked:cases},
 C1147:{distanceToStatic:'number of observed 1 flags',distanceToOneRun:'observed 1 count minus best nonempty contiguous segment gain (+1 observed 1, -1 observed 0, 0 unknown)',unknownFlagsNotTreatedAsObservedBaseline:true},
 C1148:{modelDifference:'zero run vs one contiguous changed run with known minimum length L',requiredQuotaInEachLWindow:'2b+e+1 for b unknown errors and e known erasures on distinct scored positions',whenQuotaExceedsWindowWidthUniformDistinctionImpossible:true},
 C1149:{exactMinimumScoredPositions:'floor(N/L)*r + max(0,N mod L + r - L) when 1<=r<=L<=N',constructUsingLastQuotaResiduesInEachLengthLPeriod:true,syntheticBudgetCasesChecked:sched},
 C1150:{provenanceAndRawWordDecodingNotMeasured:true,interpretationOutsideObservedDiscreteGridNotTested:true,sourceDataRead:false,independentManuscriptReadings:0}
};
process.stdout.write(JSON.stringify(out)+'\n');
