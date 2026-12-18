'use strict';

const analyze = function(){
  function gcd(a,b){return b===0n?a:gcd(b,a%b);}
  function yproducts(M){
    const best=new Set();
    function go(lo,l,q,large){
      if(large>=2)best.add(q);
      if(l===5)return;
      for(let a=lo;a<=M&&a*q<=141;a++)if(large+Number(a>=3)<=3)go(a,l+1,a*q,large+Number(a>=3));
    }
    go(2,0,1,0);return [...best].sort((a,b)=>b-a);
  }
  function maxFactors(M,n,d){
    let a=1n,b=1n,h=0;
    while(a*d>=b*n){a*=BigInt(M-1);b*=BigInt(M);h++;}
    return h-1;
  }
  function allowable(M,Q){
    const n0=9n*BigInt(Q),d0=1280n,g=gcd(n0,d0),n=n0/g,d=d0/g;
    const factors=[];
    for(let den=2;den<=M;den++)for(let loss=1;loss<den;loss++){
      const a=BigInt(den-loss),b=BigInt(den);
      if(a*d<n*b)break;
      if(gcd(a,b)===1n)factors.push([a,b]);
    }
    factors.sort(([a,b],[x,y])=>{
      const cross=x*b-a*y;
      return cross<0n?-1:cross>0n?1:0;
    });
    const maxh=maxFactors(M,n,d);
    function visit(a,b,i,h) {
      if(a===b)return [];
      if(h<1||i===factors.length)return null;
      const [limA,limB]=factors[i];
      if(b<=BigInt(M)&&a*limB<=b*limA)return [[Number(b-a),Number(b)]];
      if(h===1)return null;
      for(let j=i;j<factors.length;j++){
        const [x,y]=factors[j];
        if(x*b<a*y)break;
        const A=a*y,B=b*x,dg=gcd(A,B);
        const remainder=visit(A/dg,B/dg,j,h-1);
        if(remainder!==null)return [[Number(y-x),Number(y)],...remainder];
      }
      return null;
    }
    return {factors:visit(n,d,0,maxh),maxh};
  }
  const M=[5,8,12,20,32,64,116,117];
  const rows=M.map(m=>{
    const t=yproducts(m).filter(Q=>9*Q*m<=1280*(m-1));
    const simple=t.filter(Q=>9*Q*m*m<=1280*(m-1)*(m-1)||1280n/gcd(1280n,BigInt(1280-9*Q))<=BigInt(m));
    for(const Q of simple){
      const solution=allowable(m,Q).factors;
      if(solution!==null)return {hypotheticalM:m,oneFactorScreenUpperQ:simple[0],
        abstractFactorModelUpperQ:Q,modelWitnessLossFractions:solution};
    }
    throw Error('expected an abstract feasible Q');
  });
  const a=allowable(363,141),b=allowable(364,141);
  if(a.factors!==null||b.factors===null||a.maxh!==3||b.maxh!==3||
    !yproducts(364).includes(141)||rows.map(x=>x.abstractFactorModelUpperQ).join(',')!=='80,80,128,128,128,140,140,140')
      throw Error('exact factor search');
  return {
    C985:{oldP:[9,1280],oldPooledYLengthProductUpper:141,
      conditionMinimumLengthForEachContributingYFreeType:"ceil(1280/(1280-9*Q))",
      forQ141MinimumPerContributingLengthFromOneFactorBound:117},
    C986:{hypotheticalLengthCaps:rows,modelWitnessPairsMeanCountRemovedAndLength:true},
    C987:{q141ConditionalRatio:[1269,1280],exactAbstractMinimumLengthCap:364,
      testedLengthCaps:[363,364],moreThanThreeFactorsPossibleAtTheseCaps:false,
      at364ModelWitnessLossFractions:b.factors},
    C988:{allLengthFactorsAreSyntheticAndNeedNotRealizeEarlierFullMarginals:true,
      countDistinctLiteralTypesNotIndependentSourceSamples:true,
      actualMaximumHeldTypeLengthKnown:false},
    C989:{oldArtificialRotationMeasureNotCalibratedPValue:true,
      maximumHeldTypeLengthAloneCanTightenConditionalBoundsWithoutRevealingSpellings:true,originalDataRead:false,manuscriptReadings:0}
  };
};
process.stdout.write(JSON.stringify(analyze()) + '\n');
