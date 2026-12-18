"use strict";
function run(){
 const records=[];
 function walk(a,f,minG,minH,rows){
  if(!a){if(!f)records.push(rows);return;}
  for(let g=minG;g<=a;g++)for(let h=g===minG?minH:0;g*(g-1+h)<=f;h++){
   if(g===1&&h===0)continue;
   walk(a-g,f-g*(g-1+h),g,h,[...rows,[g,h]]);
  }
 }
 walk(5,9,1,0,[]);
 const table=records.map(rows=>{let gold=0,nongoldDistinct=0,nongoldEdges=0,allDestinations=0;
 for(const [g,h] of rows){
  if(g+h>77)throw Error('chapter bound');
  gold+=g*(g-1);nongoldDistinct+=h;nongoldEdges+=g*h;allDestinations+=(g>1?g:0)+h;
 }
 return {gold,nongoldDistinct,nongoldEdges,allDestinations};
 });
 function unique(key){return [...new Set(table.map(t=>t[key]))].sort((a,b)=>a-b);}
 const pair=[...new Set(table.map(t=>JSON.stringify([t.gold,t.nongoldDistinct])))].map(JSON.parse).sort(([a,b],[x,y])=>a-x||b-y);
 return {compatibleGroupMultisets:records.length,goldDirectedFalseEdges:unique('gold'),nonGoldDistinctFalseStarts:unique('nongoldDistinct'),nonGoldFalseEdges:unique('nongoldEdges'),distinctFalseDestinationStarts:unique('allDestinations'),jointGoldEdgesAndNonGoldStarts:pair,actualStartsObserved:false};
}
console.log(JSON.stringify(run()));
