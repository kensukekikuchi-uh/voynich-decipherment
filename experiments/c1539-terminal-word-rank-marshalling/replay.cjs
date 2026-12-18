'use strict';
// Frozen anonymous margins only; this is arithmetic, not a record reparse.
function bound(){
 const H=58,V=55,P=77,h=55,v=52;
 const line=[19,8,2],allSameMax=[5,10,5], sizes=[18,7];
 const minShared=h+v-P,maxShared=H+V-P;
 const branches=[24,25].map(f=>{
   const jointly=[f,...sizes],matchedLower=[f-allSameMax[0], ...line.slice(1)];
   const z=jointly.reduce((a,b)=>a+b,0);
   const lower=Math.max(minShared,matchedLower.reduce((a,b)=>a+b,0));
   return {r1Joint:f,jointly,matchedLower,
     terminalSiteMatches:[lower,maxShared],
     terminalSiteDifferences:[z-maxShared,z-lower],
     r2TerminalSiteDifferencesAtLeast:jointly[1]-(maxShared-matchedLower[0]-matchedLower[2])};
 });
 return {allWords:{H,V,union:P,intersection:H+V-P},terminalRequired:{H:h,V:v,union:[h+v-maxShared,h+v-minShared],
  typeIntersection:[minShared,maxShared],eachWitnessNonterminalOnly:[H-h,V-v],pooledNonterminalOnly:[0,P-(h+v-maxShared)]},branches,
  observedDistinctTerminalCounts:null,observedSiteMatches:null};
}
console.log(JSON.stringify(bound()));
