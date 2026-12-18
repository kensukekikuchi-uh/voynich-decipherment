'use strict';

const analyze = function() {
  const cap=[29,24,10], keep=[26,19,7], N=52;
  function union(st,mask){
    const xs=new Set();
    for(let i=0;i<cap.length;i++)if(mask>>i&1)for(let j=st[i];j<st[i]+cap[i];j++)xs.add(j);
    return xs.size;
  }
  function maxFit(st){
    let m=N;
    for(let g=1;g<8;g++){
      const elsewhere=keep.reduce((s,k,i)=>s+((g>>i&1)?0:k),0);
      m=Math.min(m,elsewhere+union(st,g));
    }
    return m;
  }
  const offsets=[],minimumWidthZeroExceptionStarts=[];
  for(let d=0;d<=23;d++){
    let best=0;
    for(let a=0;a<=d;a++)for(let b=0;b<=d;b++)for(let c=0;c<=d;c++) {
      if(Math.min(a,b,c)!==0)continue;
      const got=maxFit([a,b,c]);
      best=Math.max(best,got);
      if(d===23&&got===N)minimumWidthZeroExceptionStarts.push([a,b,c]);
    }
    if(N-best!==23-d)throw Error('offset enumeration');
    offsets.push([d,N-best]);
  }
  if(minimumWidthZeroExceptionStarts.length!==10)throw Error('minimum width witness count');
  const oneCodeUnion=[Math.max(...keep),Math.max(...cap)];
  const pairwise=[[0,1],[0,2],[1,2]].map(([a,b])=>[Math.max(0,keep[a]+keep[b]-Math.max(cap[a],cap[b])),Math.min(keep[a],keep[b])]);
  const actualTripleBounds=[Math.max(0,keep[2]-(cap[0]-keep[0])-(cap[1]-keep[1])),keep[2]];
  const explicitWitness={longStart:23,secondStart:0,thirdStart:17,
    longRetain:[26,51],secondRetain:[0,18],thirdRetain:[19,25]};
  if(maxFit([explicitWitness.longStart,explicitWitness.secondStart,explicitWitness.thirdStart])!==52)throw Error('matching witness');
  return {
    C1013:{observedDistinctCompleteRecordedLabels:N,admitted:keep,individualNumberedPositions:cap,
      allOnOneLeaf:true,actualNumericalAssignmentObserved:false},
    C1014:{pairwiseOrdinalIntersectionRanges:pairwise,allThreeSeparatePairwiseLowerBoundsSimultaneouslyAttainable:false,
      commonOfAllThreeBounds:actualTripleBounds,unionRange:oneCodeUnion,
      jointUnionAndTripleBounds:[26,27,28,29].map(u=>({union:u,triple:[Math.max(0,28-u),7]})),
      equalOrdinalUnequalSpellingPairCountRange:[23,33]},
    C1015:{minimumExceptionsOneSpellingPerRestartedOrdinalRange:[N-oneCodeUnion[1],N-oneCodeUnion[0]],
      minimumExceptionsTwoSpellingsPerRestartedOrdinalRange:actualTripleBounds},
    C1016:{offsetAllowedWidthAndMinimumPossibleExceptions:offsets,minimumWidthZeroExceptionStarts,aboveWidth23CanKeepZero:true,
      existenceWitnessAtWidth23:explicitWitness,actualStartsObserved:false},
    C1017:{fixedLiteralOrdinalModelOnly:true,continuousOffsetsOrSeparablePrefixNotRejected:true},
    C1018:{originalDataRead:false,manuscriptReadings:0}
  };
};
process.stdout.write(JSON.stringify(analyze()) + '\n');
