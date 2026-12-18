'use strict';
const small=[[[1,-2],[2,1],[7,1]],[[1,1],[2,-2],[3,1]],[[0,1],[1,-2],[6,2],[12,-1],[15,-1],[16,1]]];
const score=(x,b)=>b.reduce((z,[n,u])=>z+u*Math.log2(x+n),0);
function prefixes(b){let s=0;return b.map(([n,u])=>s+=u).slice(0,-1);}
const signs=b=>[0.1,1,10,100].map(x=>Math.sign(score(x,b)));
function recover(alpha,b){
 const n=b.at(-1)[0],A=alpha.map(x=>[...b.slice(0,-1).map(([k,u])=>Math.log2((x+k)/(x+n))),score(x,b)]);
 const m=A.length;
 for(let i=0;i<m;i++){
  let k=i; for(let j=i+1;j<m;j++)if(Math.abs(A[j][i])>Math.abs(A[k][i]))k=j;
  [A[i],A[k]]=[A[k],A[i]];
  const p=A[i][i];if(p===0)throw Error('dependent');
  for(let j=i;j<=m;j++)A[i][j]/=p;
  for(let j=0;j<m;j++)if(j!==i){
   const c=A[j][i];for(let k=i;k<=m;k++)A[j][k]-=c*A[i][k];
  }
 }
 const u=A.map(r=>r.at(-1));return [...u,-u.reduce((a,b)=>a+b,0)];
}
const alpha=[0.07,0.23,1.1,5.7,64],b=small[2],u=recover(alpha,b);
if(!u.every((x,j)=>Math.abs(x-b[j][1])<1e-7))throw Error('synthetic recovery was not accurate');
const out={
 C1400:{prefixesOfSufficientPositiveExample:prefixes(small[0]),positiveGrid:signs(small[0]),mixedPrefixesWithoutSignReversal:prefixes(small[1]),mixedGrid:signs(small[1])},
 C1401:{assumptions:'positive alpha, distinct known nonnegative bins, real weights that sum to zero',analyticUpperBoundOnDistinctZeros:'m-2 (if curve not identically zero)',mOneCurveAlwaysZero:true},
 C1402:{syntheticBins:b.map(x=>x[0]),evaluationAlpha:alpha,matchedKnownCoefficientsToTolerance:u.every((x,j)=>Math.abs(x-b[j][1])<1e-7)},
 C1403:{actualBinSupportKnown:false,trainingLettersDeterminedFromBins:false,unroundedHistoricalCurveReleased:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));
