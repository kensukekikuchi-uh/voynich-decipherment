'use strict';

const analyze = function () {
  const domains=[
    {branch:"V",ZL:[330,837,515],IT:[329,815,501],RF:[330,869,505]},
    {branch:"U",ZL:[330,976,548],IT:[330,879,509],RF:[330,885,505]}
  ];
  const f=[1n];for(let i=1;i<=330;i++)f[i]=f[i-1]*BigInt(i);
  const C=(n,e)=>f[n]/(f[e]*f[n-e]);
  const mapByExceptions=(n,e)=>C(n,e)**2n*f[e];
  const size=(n,e,circular)=>mapByExceptions(n,e)*BigInt(circular?Math.max(1,2*(n-e)):1);
  const rows=[];
  for(const {branch,...editions} of domains)
    for(const [edition,[n,main,independent]] of Object.entries(editions))
      for(const [witness,k] of Object.entries({main,independent})){
        const threshold=2n**BigInt(k), b=[];
        for(const circular of [false,true]){
          const hits=[];
          for(let e=0;e<=n;e++) if(size(n,e,circular)<threshold) hits.push(e);
          if(hits.length<1||hits.some((v,i)=>v!==i)) throw Error('nonprefix exception bound');
          b.push(hits.at(-1));
        }
        rows.push({branch,edition,witness,n,k,largestFixedLinearBudgetProvablyInsufficientForSomeOptimum:b[0],
          largestCircularEitherDirectionBudgetProvablyInsufficientForSomeOptimum:b[1]});
      }
  return {
    C957:{exactOrderRuleWithoutExceptions:{fixedLinearDirection:"at most one per fixed orbit",
      cycleUnknownStartEitherDirection:"at most two times number of matched rows"},
      fixedReferenceSetRespected:true,observedHistoricalOrder:false},
    C958:{testedExceptionsInMatchedRowsOnly:true,
      upperLinearCountFormula:"choose(n,e)^2 * e!",
      upperCircularCountMultiplier:"max(1, 2*(n-e))",
      separateWitnessTables:rows,claimHistoricalFeasibleBudget:false},
    C959:{fractionOfFullOrbitPerSignPatternOnDisjointIntragroupPairs:"one over 2^r",
      independentHistoricalSignAnswersAvailable:false,
      requiresPlacedIndicesDistinctAndFixedComparisonOrder:true},
    C960:{namedReferenceMatchesRead:false,restoredManuscriptOrdering:false,
      sourceWitnessPartitionsJoined:false,independentlyVerifiedManuscriptReadings:0,originalDataRead:false}
  };
};
const method = function(){
  function sameHistogram(a,b){
    if(a.length!==b.length) return false;
    const m=new Map();
    for(const x of a)m.set(x,(m.get(x)||0)+1);
    for(const x of b)m.set(x,(m.get(x)||0)-1);
    return [...m.values()].every(x=>x===0);
  }
  function lcs(a,b){
    let dp=new Uint16Array(b.length+1);
    for(const x of a){
      let diag=0;
      for(let j=1;j<=b.length;j++) {
        const previous=dp[j];
        dp[j]=x===b[j-1]?diag+1:Math.max(previous,dp[j-1]);
        diag=previous;
      }
    }
    return dp[b.length];
  }
  function cyclicLists(b){if(!b.length)return [[]];
    return [b,b.slice().reverse()].flatMap(s=>Array.from({length:s.length},(_,r)=>s.slice(r).concat(s.slice(0,r))));
  }
  function lcsReport(a,b){
    if(!sameHistogram(a,b)) return null;
    return [a.length-lcs(a,b),a.length-Math.max(...cyclicLists(b).map(s=>lcs(a,s)))];
  }
  const fixtures=[
    [[0,1,0,1],[0,0,1,1]],
    [[0,1,2,0],[0,0,1,2]],
    [[0,1,2,3],[3,2,1,0]],
    [[0,1],[1,1]]
  ];
  function subseqPermutation(a,b){ // Independent brute force using actual right-rank assignments.
    let maximum=0;
    const go=(seen,full)=>{
      if(full.length===a.length){
        let lis=0;
        for(let mask=0;mask<(1<<full.length);mask++){
          let length=0,last=-1,ok=true;
          for(let j=0;j<full.length;j++) if(mask>>j&1){
            if(last>=full[j]){ok=false;break;}
            last=full[j];length++;
          }
          if(ok)lis=Math.max(lis,length);
        }
        maximum=Math.max(maximum,lis);return;
      }
      for(let i=0;i<b.length;i++) if(!seen.has(i)&&b[i]===a[full.length])
        go(new Set([...seen,i]),[...full,i]);
    };
    go(new Set(),[]);
    return maximum;
  }
  let matchChecks=0;
  for(let n=1;n<=5;n++) {
    const lists=Array.from({length:1<<n},(_,m)=>Array.from({length:n},(__,i)=>m>>i&1));
    for(const a of lists) for(const b of lists) if(sameHistogram(a,b)){
      matchChecks++;
      const observed=lcsReport(a,b);
      if(n-subseqPermutation(a,b)!==observed[0]||
        n-Math.max(...cyclicLists(b).map(s=>subseqPermutation(a,s)))!==observed[1]) throw Error('tiny alignment disagreement');
    }
  }
  return {
    C961:{fixedLinearMinimumFormula:"n - LCS(A,B)",increasingPairsExtendWithinClasses:true,
      circularMinimumUsesRotationsAndReversalOfReferenceSequence:true},
    C962:{artificialBinarySequencePairChecks:matchChecks,exhaustiveOverTheseSmallPairs:true,
      artificialFixtureResultsLinearAndCircular:fixtures.map(([a,b])=>lcsReport(a,b)),
      archivedHistoricalClassIDSequencesAvailable:false},
    C963:{requiredAdditionalProjection:"two independently ordered anonymous group ID sequences for the same fixed orbit",
      uniqueSingletonIDsRequired:true,matchingHistogramRequired:true,
      originalDataRead:false,independentlyVerifiedManuscriptReadings:0}
  };
};
process.stdout.write(JSON.stringify({...analyze(),...method()}) + '\n');
