'use strict';
const poses=[
 {name:'cancelAcrossWords',d:[[1,0,0,0],[-1,1,0,0]]},
 {name:'noCrossCancellation',d:[[1,0,0,0],[0,1,-1,0]]},
 {name:'allResidualInSlotWord',d:[[1,1,-1,0],[0,0,0,0]]}
];
const pos=x=>x.reduce((s,v)=>s+Math.max(0,v),0), n=x=>x.reduce((s,v)=>s+v,0);
const summarize=({name,d})=>{
 const blankFixed=d.reduce((s,w)=>s+pos(w),0);
 if(blankFixed!==2||n(d[0])!==1||d.slice(1).some(w=>n(w)!==0)||d.some(w=>w.at(-1)!==0))throw Error('bad synthetic residual');
 const pooled=d[0].map((_,i)=>d.reduce((s,w)=>s+w[i],0));
 const fixed=d[0].map((_,j)=>pos(d[0].map((v,i)=>v-Number(i===j)))+d.slice(1).reduce((s,w)=>s+pos(w),0));
 const pool=d[0].map((_,j)=>pos(pooled.map((v,i)=>v-Number(i===j))));
 return {name,blankFixed,blankPooled:pos(pooled),fixed,pool,jointRobust:Math.max(...fixed)===2&&Math.max(...pool)===1};
};
const ans=poses.map(summarize);
if(String(ans.map(x=>x.jointRobust))!=='true,false,false'||ans[0].fixed[1]!==2||ans[0].pool[1]!==0)throw Error('wrong predicate');
const demo=[[1,-1], [0,0], [0,0], [-1,1], [0,0]];
let minCuts=Infinity;
for(let mask=0;mask<(1<<(demo.length-1));mask++){
 let acc=[0,0],good=true;
 for(let i=0;i<demo.length;i++){
  acc=acc.map((x,j)=>x+demo[i][j]);
  if(i===demo.length-1||!(mask&(1<<i))){if(acc.some(x=>x))good=false;acc=[0,0];}
 }if(good)minCuts=Math.min(minCuts,mask.toString(2).replaceAll('0','').length);
}
if(minCuts!==3)throw Error('opposite word residuals did not require full intervening span');
console.log(JSON.stringify({syntheticSeparatedResidualsMinCuts:minCuts,priorBlankOptima:{fixed:2,pooled:1},syntheticResidualChecks:ans,actualAcrossObjectiveKeyBitKnown:false,actualIndependentReadingVerified:false}));
