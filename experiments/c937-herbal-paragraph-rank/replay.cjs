'use strict';

const analyze = function() {
  const n=11,m=9;
  const pairs=(a,b)=>Array.from({length:a-1},(_,i)=>
    Array.from({length:b-1},(__,j)=>[i+1,j+1])).flat();
  const ratios=pairs(n,m).map(([k,j])=>{
    const left=k*(m-j),right=j*(n-k);
    return {k,j,absDifferenceNumerator:Math.abs(k*m-j*n),
      oddsRatio:[Math.max(left,right),Math.min(left,right)]};
  });
  const gcd=(a,b)=>b===0?a:gcd(b,a%b);
  const reduce=([a,b])=>[a/gcd(a,b),b/gcd(a,b)];
  const cmp=([a,b],[c,d])=>a*d-c*b;
  const delta=Math.min(...ratios.map(x=>x.absDifferenceNumerator));
  const min=ratios.map(x=>x.oddsRatio).sort(cmp)[0];
  const [a,b]=reduce(min);
  const minimumOddsPairs=ratios.filter(x=>cmp(x.oddsRatio,min)===0).map(x=>[x.k,x.j]);
  const boundaryCount=(p,q)=>pairs(p,q).filter(([u,v])=>u*q===v*p);
  const countPerturbations=[[n-1,m],[n+1,m],[n,m-1],[n,m+1]].map(([p,q])=>({p,q,equalities:boundaryCount(p,q)}));
  if(ratios.length!==80||delta!==1||a!==25||b!==24||minimumOddsPairs.length!==2||
     countPerturbations.filter(x=>x.equalities.length>0).length!==1) throw Error('ordinal check disagreement');
  return {
    C937:{rowTotals:[n,m],cataloguedParagraphCountPerPanel:[2,2],possibleInternalOrdinalPairs:ratios.length,
      forwardExactMatches:boundaryCount(n,m).length,
      reflectedExactMatches:pairs(n,m).filter(([u,v])=>u*m===(m-v)*n).length,
      minimumRankFractionGap:[delta,n*m],minimumRankFractionGapPairs:ratios.filter(x=>x.absDifferenceNumerator===delta).map(x=>[x.k,x.j])},
    C938:{independentNormalizedBoundaryErrorSumSufficientToPermitRealEqualityAtSomeOrdinalPair:[delta,n*m],
      fixedExactParagraphBreakRanksKnown:false,physicalBoundariesMeasured:false},
    C939:{minimumCommonWithinPanelMaxToMinRowHeightRatioSquared:[a,b],minimumOddsPairs,
      approximateCommonRatio:+Math.sqrt(a/b).toFixed(9),minimumRatioOnOnlyVariablePanel:[a,b]},
    C940:{amendingOneCountByOne:countPerturbations,modelAllowanceNotCountCorrection:true},
    C941:{independentPhysicalIntervalCheckDesigned:true,independentPhysicalIntervalChecksPerformed:0},
    anyPhysicalOrContentTemplateConfirmed:false,independentlyVerifiedManuscriptReadings:0,originalDataRead:false
  };
};
process.stdout.write(JSON.stringify(analyze()) + '\n');
