'use strict';
const joint={0:{1:5,2:2},1:{1:1,2:7}},baseChars=35,full=36,baseTypes=14,poolExact=7;
const classValues=[];
for(let c=1;c<=baseChars;c++)if(7*c+(baseTypes-7)<=baseChars)classValues.push(c);
if(String(classValues)!=='1,2,3,4')throw Error('frequency class capacity');
const maxA=classValues.map(c=>{const other=7*c+1+5*(c===1?2:1);return Math.max(5,Math.floor((full-other-1)/2));});
function bag(a,b,q){
 if(b[q]<1||b.reduce((s,v)=>s+v,0)!==a.reduce((s,v)=>s+v,0)+1)throw Error('not balanced after swap');
 const d=b.map((v,i)=>v-a[i]-Number(i===q));
 const c=d.reduce((s,v)=>s+Math.abs(v),0);
 if(d.reduce((s,v)=>s+v,0)!==0||c%2!==0||c>2*a.reduce((s,v)=>s+v,0))throw Error('invalid swap');
 return {perWordDifferences:d,cost:c};
}
const examples=[bag([2,0,0],[0,2,1],1),bag([1,1,0],[2,1,0],1)];
console.log(JSON.stringify({joint,baseTypes,baseChars,poolExact,classValues,upperTaByClassProof:maxA,keysChangedMinInFiveCases:2,coarseSwapUpperByTypeCount:2*Math.floor((full-(baseTypes-2)-1)/2),strengthenedSwapUpper:2*Math.max(...maxA),examples,historicalKeyOrReadingVerified:false}));
