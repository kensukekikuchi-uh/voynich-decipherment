'use strict';
// Anonymous disagreement-partition arithmetic and one artificial case only.
function syntheticR3(){
 const tri=[
   [['a'],['c','a'],['b']],
   [['d'],['d'],['e','f']],
   [['g'],['g'],['h']],
   [['i'],['i'],['j']],
   [['k'],['k'],['k']],
   [['l'],['l'],['l']]
 ];
 const G=[...tri,[['m'],['m']],[['p','q']],[['r','s']],[]];
 let pairs=0,diff=0,multiComparables=0,dottedDiff=0,HVDiff=0,HVTermDiff=0;
 for(const q of G){
   if(q.length>=2&&q.some(t=>t.length>1))multiComparables++;
   if(q.length>=2){HVDiff+=Number(q[0].join('.')!==q[1].join('.'));HVTermDiff+=Number(q[0].at(-1)!==q[1].at(-1));}
   for(let i=0;i<q.length;i++)for(let j=i+1;j<q.length;j++){
     pairs++;const dd=q[i].join('')!==q[j].join('');diff+=Number(dd);
     if(dd&&(q[i].length>1||q[j].length>1))dottedDiff++;
   }
 }
 return {pairs,diff,multiComparables,dottedDiff,HVDiff,HVTermDiff};
}
function check(){
 function tri(n,total,HVpair){
  const rows=[];
  for(let z=0;z<=n;z++)for(let u=0;u+z<=n;u++)for(const e of [0,1]){
   if(3*z+2*u+e!==total)continue;
   rows.push({allDistinctTriples:z,twoDistinctTriples:u,disagreeDouble:e,allDifferenceSites:z+u+e,hvDifferenceLower:HVpair?z+e:z});
  }return rows;
 }
 const r1=tri(24,10,false),r3=tri(6,9,true),r2=[];
 for(let a=0;a<=18;a++)for(let b=0;a+b<=18;b++)if(3*a+4*b===30)r2.push({aThreePairs:a,bFourPairs:b,differenceSites:a+b});
 const multiCases=[{multiPairSite:false,affectedTriplePairCounts:[2,2],requiresTriplyDistinct:false},
  {multiPairSite:true,affectedTriplePairCounts:[3],requiresTriplyDistinct:true}];
 return {r1,r3,r1DoubleOnlyWithAtMostTwoSpellingPerSite:r1.filter(a=>!a.allDistinctTriples).map(a=>a.disagreeDouble),
  r3DoubleOnlyWithAtMostTwoSpellingPerSite:r3.filter(a=>!a.allDistinctTriples).map(a=>a.disagreeDouble),
  r2AtMostTwoSpellingPerSite:r2,r3ConditionalMultiwordCases:multiCases,syntheticR3:syntheticR3(),
  exactHistoricalHVDifferenceCount:null,actualSpellingsMapped:false};
}
console.log(JSON.stringify(check()));
