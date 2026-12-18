"use strict";
const run = function run(){
 const rows=[
 ["strict","single",2,16,3,3,3],
 ["strict","single",3,12,7,8,7],
 ["strict","multi",2,13,0,0,0],
 ["strict","multi",3,9,3,2,2],
 ["fragments","single",2,16,3,3,3],
 ["fragments","single",3,12,5,6,5],
 ["fragments","multi",2,13,0,0,0],
 ["fragments","multi",3,9,0,1,0]
 ];
 return {sets:rows.map(([pool,words,n,positions,H,V,bothAbsent])=>{
   if(bothAbsent>Math.min(H,V)||H+V-bothAbsent>positions)throw Error('inconsistent');
   return {pool,words,n,positions,absentOnlyH:H-bothAbsent,absentOnlyV:V-bothAbsent,absentBoth:bothAbsent,presentBoth:positions-H-V+bothAbsent};
 }),fragmentVOnlyTrigramTokens:2,fragmentVOnlyTrigramTypes:[1,2],fragmentVOnlyTrigramsWithBothAdjacentBigramsInV:2,multiStrictVsFragmentTrigramDifferencePlacesDistinct:true,multiStrictVsFragmentTrigramDifferenceTypesDistinct:true,actualSpellingOrReadingVerified:false};
};
console.log(JSON.stringify(run()));
