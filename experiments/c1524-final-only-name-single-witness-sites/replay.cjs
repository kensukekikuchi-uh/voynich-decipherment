'use strict';
// New artificial arithmetic; no historical inputs are read.
function yCases(){
 const L=[29,24,10],o=['123','132','213','231','312','321'], b=21,span=63,rows=[];
 const types=['210','120','111'];
 for(const order of o){
   const per=Array.from({length:b},()=>[0,0,0]);let pos=0;
   for(const q of order){const j=Number(q)-1;for(let i=0;i<L[j];i++)per[pos++%b][j]++;}
   const total=new Array(3).fill(0), admit=new Array(3).fill(0), anyByStart=new Array(379).fill(0), dist={};
   for(let a=0;a<b;a++)for(let c=a+1;c<b;c++){
     if(per[a].map((x,i)=>x+per[c][i]).join('')!=='231')continue;
     for(let y=0;y<b;y++)if(y!==a&&y!==c){
       const j=types.indexOf(per[y].join(''));if(j<0)throw Error('profile');
       ++total[j];let z=0;
       for(let s=0;s<=b*b-span;s++){
         let highY=false;
         for(let n=0;n<span&&!highY;n++){
           const x=n%b;if(x!==a&&x!==c&&Math.floor((s+n)/b)===(s+y)%b)highY=true;
         }
         if(!highY){++admit[j];++z;++anyByStart[s];}
       }
       dist[z]=(dist[z]||0)+1;
     }
   }
   rows.push({order,phasesByYPositionType:total,startsAndPhaseByYPositionType:admit,startExtrema:[Math.min(...anyByStart),Math.max(...anyByStart)],startsWithNoFit:anyByStart.filter(s=>!s).length,perPairAbsoluteStartsHistogram:dist});
 }
 return rows;
}
console.log(JSON.stringify({rows:yCases(),actualStartOrGlyphVerified:false}));
