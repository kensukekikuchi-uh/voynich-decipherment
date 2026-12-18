'use strict';
const pop=n=>{let c=0;for(;n;n&=n-1)c++;return c};
function intervals(N,L,exact){
 const out=[];
 for(let a=0;a<N;a++)for(let b=a+L;b<=N;b++){if(exact&&b-a!==L)break;out.push(((1<<(b-a))-1)<<a);}
 return out;
}
function distance(A,S){
 let out=Infinity;
 for(let i=1;i<A.length;i++)for(let j=0;j<i;j++)out=Math.min(out,pop((A[i]^A[j])&S));
 return out;
}
let cases=0;
for(let N=1;N<=11;N++)for(let L=1;L<=N;L++){
 const V=intervals(N,L,false),F=intervals(N,L,true),E=Array.from({length:N},(_,i)=>i).filter(i=>i<N-L||i>=L).reduce((a,i)=>a|(1<<i),0);
 const ED=distance(F,(1<<N)-1);
 if(ED!==(L<N?2:Infinity))throw Error('exact neighboring distance');
 for(let S=0;S<1<<N;S++){
  if((distance(V,S)>=1)!==((S&E)===E))throw Error('variable length');
  const minimal=F.filter(x=>!(x&S)).length;
  let cover=true;
  for(let i=0;i<N-L;i++)if(!(S&((1<<i)|(1<<(i+L)))))cover=false;
  const d=distance(F,S);
  if((d>=1)!==(cover&&minimal<=1))throw Error('exact layout');
  if((distance([0,...F],S)>=1)!==(cover&&minimal===0))throw Error('add baseline');
  if((d>=2)!==((S&E)===E))throw Error('one erasure fixed exact length');
  cases++;
 }
}
const output={
 C1151:{taskIsExactLocalizationConditionalOnRunExistence:true,orderAndGridIndependentlyFrozen:true,priorDetectionNotLocalization:true},
 C1152:{variableLengthAtLeastLCore:'indices [N-L+1,L] if nonempty',allAndOnlyOutsideCoreNeedSampling:true,minimumScoredPositions:'min(N,2(N-L))',oneArbitraryErrorOrOneKnownErasurePrecludesUniformLocalizationWhenLBelowN:true},
 C1153:{fixedLengthZeroErrorCriterion:'vertex cover of all {i,i+L} plus at most one length L window with no observation',ifBaselineAlsoAllowedRequireEveryFixedLengthWindowObserved:true},
 C1154:{fixedLengthOneKnownErasureCriterionWhenRunKnownPresent:'observe both endpoints of all {i,i+L} edges',ifTwoOrMoreLocationsOneUnknownErrorOrTwoKnownErasuresImpossible:true},
 C1155:{degenerateLengthNRunKnownAlreadyLocated:true,syntheticLayoutsChecked:cases,independentOrderOrStateObserved:false},
 C1156:{manuscriptSourceDataRead:false,manuscriptReadingVerified:0}
};
process.stdout.write(JSON.stringify(output)+'\n');
