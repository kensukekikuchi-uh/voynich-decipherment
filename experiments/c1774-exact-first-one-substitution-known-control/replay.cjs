'use strict';
const L=[32,11,2,32,18],H=[31,15,7,24,54],HmissL=[1,2,7,24,12];
const surplus=HmissL[4]-HmissL[1]-HmissL[2];
const shapes=[], joint=new Set();
for(let x=0;x<=2;x++){
 const oldWrong=L[2]-x,newWrong=HmissL[2]-oldWrong;
 const noL=[HmissL[0],HmissL[1]-x,newWrong,HmissL[3]];
 if(noL.reduce((a,b)=>a+b,0)!==L[3])throw Error('transition counts');
 const local=[];
 for(let u=0;u<=newWrong;u++)for(let v=0;v<=oldWrong;v++){
   // One extra candidate makes a wrong-only query non-singleton. Spare extras fit in the H-both cases.
   if(u+v>surplus)continue;
   const newSingleWrong=newWrong-u;
   const hSingleWrong=newSingleWrong+oldWrong-v;
   const keepExactWrong=L[2]+newSingleWrong;
   local.push(newSingleWrong);
   joint.add(JSON.stringify([hSingleWrong,keepExactWrong]));
 }
 shapes.push({x,fromLiteralEmpty:noL,newSingleWrongRange:[Math.min(...local),Math.max(...local)]});
}
const J=[...joint].map(JSON.parse).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
const range=x=>[Math.min(...x),Math.max(...x)];
console.log(JSON.stringify({knownQueries:77,L,H,HmissL,newEdgesTrueAndWrong:[(H[0]+H[1])-(L[0]+L[1]),H[4]-L[4]],LUniqueOwnBecomesAmbiguous:L[0]-(H[0]-HmissL[0]),shapes,policies:{literalOnly:[L[0],L[2]],HOnly:[H[0],range(J.map(x=>x[0]))],exactFirst:[L[0]+HmissL[0],range(J.map(x=>x[1]))]},jointWrongSingletonCounts_HThenExactFirst:J,manuscriptReadingVerified:false}));
