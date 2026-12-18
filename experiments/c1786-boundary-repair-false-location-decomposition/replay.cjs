'use strict';
const x=[
 {words:2,E:[10,991,791],N:[62,850,695,9],S:[6,3835,2100],M:[1,15286,4222]},
 {words:3,E:[72,9,9],N:[3,4,3,0],S:[66,25,24],M:[34,157,148]}
];
const out=x.map(({words,E,N,S,M})=>{
 const nCompression=N[1]-N[2], sCompression=S[1]-S[2];
 const onlyNConsumes=words===3&&N[3]===0&&nCompression===1&&sCompression===1;
 const chapterBase=S[2]-E[2]-N[2];
 return {words,newAmbiguous:[E[0]-S[0],S[0]-M[0]],newFalsePositionsInSBeyondEOrN:S[1]-E[1]-N[1],newFalsePositionsInMBeyondS:M[1]-S[1],newFalseChaptersInSBeyondEOrN:onlyNConsumes?[chapterBase,chapterBase]:[chapterBase,chapterBase+Math.min(E[2],N[2])],onlyNConsumesChapterCompression:onlyNConsumes,NReachesTrueChapterWithoutTruePositionQueries:N[3]};
});
if(out[0].newFalsePositionsInSBeyondEOrN!==1994||out[1].newFalsePositionsInSBeyondEOrN!==12||out[1].newFalseChaptersInSBeyondEOrN.join(',')!=='12,12')throw Error('incorrect disjoint result');
console.log(JSON.stringify({out,actualHistoricalCandidateOrReadingVerified:false}));
