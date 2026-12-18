'use strict';

const analyze = function(){
  const s1=[2041442724173n,49313740750848n],s5=[8473527422593n,246568703754240n],p0=[9n,1280n];
  function gcd(a,b){return b===0n?a:gcd(b,a%b);}
  function reduce([a,b]){const g=gcd(a,b);return [a/g,b/g];}
  const diff=reduce([s1[0]*s5[1]-s5[0]*s1[1],s1[1]*s5[1]]);
  if(diff[0]!==p0[0]||diff[1]!==p0[1])throw Error('expected difference');
  const prime=[2,3,5,7];
  function factRecord(n) {
    const ans=[];
    for(const p of prime){let c=0;while(n%BigInt(p)===0n){c++;n/=BigInt(p);}ans.push(c);}
    if(n!==1n)throw Error('other prime');
    return ans;
  }
  const fac=[s1,s5,p0].map(([a,b])=>{if(gcd(a,b)!==1n)throw Error('non-reduced');return factRecord(b);});
  const req=fac[1], target=req.join(',');
  let bounds=[];
  for(const M of [7,8,12,20,32,64,117]){
    const v=[];
    for(let m=2;m<=M;m++) {
      let t=m;const powers=prime.map(p=>{let c=0;while(t%p===0){t/=p;c++;}return c;});
      if(powers.some(x=>x>0))v.push([m,powers]);
    }
    const base=[0,0,0,0].join(','),seen=new Set([base]),queue=[[base,[]]];
    let answer;
    for(let i=0;i<queue.length;i++) {
      const [key,choices]=queue[i];
      if(key===target){answer=choices;break;}
      const state=key.split(',').map(Number);
      for(const [m,pow] of v){
        const key2=state.map((p,i)=>Math.min(req[i],p+pow[i])).join(',');
        if(!seen.has(key2)){seen.add(key2);queue.push([key2,[...choices,m]]);}
      }
    }
    if(!answer)throw Error('budget infeasible');
    bounds.push({cap:M,minNumberOfTypesInFactorCover:answer.length,abstractLengthWitness:answer});
  }
  const extra=req.reduce((v,x,i)=>v+x*(prime[i]-1),0);
  function maxPowerAtMost(M,p){let a=1,k=0;while(a*p<=M){a*=p;k++;}return k;}
  const perTermCaps=[7,8,12,20,32,64,117].map(M=>({cap:M,atLeastOneTermNeedsAtLeastThisManyFactorsForPrimeTwo:Math.ceil(30/maxPowerAtMost(M,2)),mayBeOtherTermNeedingForPrimeThree:Math.ceil(8/maxPowerAtMost(M,3))}));
  return {
    C1008:{pooledTypes:77,primeBasis:prime,reducedDenominatorPowersFloor1:fac[0],
      reducedDenominatorPowersFloor5:fac[1],reducedDenominatorPowersDroppedPair:fac[2],singleFloor5TermWithDenominatorTwoPowerAtLeast:30,someFloor5TermWithDenominatorThreePowerAtLeast:8,needNotBeTheSameTerm:true},
    C1009:{pooledLengthAtLeastSeven:true,retainedFloor5RelevantTypeLengthMultipleOfSevenRequired:true,
      droppedPairRelevantTypeLengthMultipleOfFiveRequired:true,
      ifGlobalMaximumLessThanThirtyFiveThenTheseTypesDistinct:true},
    C1010:{countingAllPooledSlotsAtLeast:77+extra,extraAboveOneSlotPerPooledTypeAtLeast:extra,
      absoluteLongestTypeLengthKnown:false,
      conditionalIfAllTypesUseTwentySixLowercaseAsciiCharacters:{positivePairsWithDistinctNonfinalRoles:6,
        maximumSingletonTypes:20,minimumTypesLengthAtLeastTwo:57,minimumTotalLength:150}},
    C1011:{integerFactorCoverMinimaUnderHypotheticalCaps:bounds,perPrimeNecessaryFactorCountsForSomeIndividualTerms:perTermCaps,
      abstractWitnessesNotHistoricalOrFullProbabilityReconstructions:true},
    C1012:{sameLiteralTypesRotatedOnce:true,anonymousArtificialNullOnly:true,
      wordIdentityOrPhysicalPlacementEstablished:false,originalDataRead:false,manuscriptReadings:0}
  };
};
process.stdout.write(JSON.stringify(analyze()) + '\n');
