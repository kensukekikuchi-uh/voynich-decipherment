"use strict";
function run(){
const input=[{n:[89,182,196],h:[184,224,289]},{n:[104,185,197],h:[191,235,282]}];
function audit({n:[z,i,r],h:[zi,zr,ir]}){
 function cap(n,x,y){return [Math.max(0,x+y-n),Math.min(x,y)];}
 const feasible=(sum,first,second)=>[Math.max(0,sum-second),Math.min(sum,first)];
 const d=[feasible(zi,z,i),feasible(zr,z,r),feasible(ir,i,r)];
 const keys=['repairsBothMinorityZ','repairsSplitI','spoilsBothMajorityR','newDoubleMajority','doubleMajorityNet','bothMajorityStatusChanged','doubleMajorityTotal'];
 const ans=Object.fromEntries(keys.map(k=>[k,[Infinity,-Infinity]]));let assignments=0,paired=[];
 function update(k,lo,hi){ans[k][0]=Math.min(ans[k][0],lo);ans[k][1]=Math.max(ans[k][1],hi);}
 for(let x=d[0][0];x<=d[0][1];x++)for(let y=d[1][0];y<=d[1][1];y++)for(let t=d[2][0];t<=d[2][1];t++){
  const a=cap(z,x,y),b=cap(i,zi-x,t),c=cap(r,zr-y,ir-t),u=[r-c[1],r-c[0]];
  assignments++;update(keys[0],...a);update(keys[1],...b);update(keys[2],...u);
  update(keys[3],a[0]+b[0],a[1]+b[1]);update(keys[4],a[0]+b[0]-u[1],a[1]+b[1]-u[0]);
  update(keys[5],a[0]+b[0]+u[0],a[1]+b[1]+u[1]);update(keys[6],a[0]+b[0]+c[0],a[1]+b[1]+c[1]);
  if(a[0]===0&&u[0]===0){let e=b[0],f=b[1];if(!paired.length)paired=[e,f];else{paired[0]=Math.min(paired[0],e);paired[1]=Math.max(paired[1],f);}}
 }
 return {assignments,ans,splitImprovementsWhenNoZGainOrRLoss:paired};
}
const folds=input.map(audit);let pooled={};for(const k of Object.keys(folds[0].ans))pooled[k]=folds[0].ans[k].map((v,j)=>v+folds[1].ans[k][j]);
return {folds,pooled,physicalTruthObserved:false};
}
console.log(JSON.stringify(run()));
