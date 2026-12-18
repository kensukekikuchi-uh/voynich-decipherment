'use strict';
const groups=['AH','AT','JH','JT','BTB','BTT','CTC','CTT','HPH','HPP',...Array.from({length:16},(_,i)=>'single'+i)];
const sideKeys=[['AH','AT'],['JH','JT']];
function summary(z){
 const o={};
 for(const g of groups){
  const p=z[g]??[];
  o[g]={n:p.length,lo:p.slice().sort((a,b)=>b.l-a.l).slice(0,2),hi:p.slice().sort((a,b)=>a.r-b.r).slice(0,2)};
 }
 return o;
}
const wild=()=>[-Infinity,Infinity];
function raw(z,omit){
 const out={};
 for(const g of groups){
  const p=(z[g]??[]).filter(x=>x.id!==omit);
  const iv=p.length?[Math.max(...p.map(x=>x.l)),Math.min(...p.map(x=>x.r))]:wild();
  out[g]={iv,scored:p.length>0};
 }
 return out;
}
function summarized(o,omit){
 const out={};
 for(const g of groups){
  const x=o[g],l=x.lo.find(r=>r.id!==omit),r=x.hi.find(z=>z.id!==omit);
  out[g]={iv:l&&r?[l.l,r.r]:wild(),scored:!!(l&&r)};
 }
 return out;
}
function assess(z) {
 const hs=sideKeys.filter(([a,b])=>z[a].scored&&z[b].scored).length;
 if(groups.some(g=>z[g].iv[0]>z[g].iv[1]))return {valid:false,hs};
 const D=sideKeys.map(([a,b])=>[z[a].iv[0]-z[b].iv[1],z[a].iv[1]-z[b].iv[0]]);
 const lo=Math.max(...D.map(x=>x[0])), hi=Math.min(...D.map(x=>x[1]));
 const valid=lo<=hi;
 return valid?{valid,hs,interval:[lo,hi]}:{valid,hs};
}
function options(z,simplified){
 const u=summary(z);
 const ids=simplified?[...new Set(groups.flatMap(g=>[u[g].lo[0]?.id,u[g].hi[0]?.id]).filter(Boolean))]:groups.flatMap(g=>(z[g]??[]).map(x=>x.id));
 const configs=[null,...ids].map(k=>assess(simplified?summarized(u,k):raw(z,k)));
 return {count:ids.length+1,patterns:[...new Set(configs.map(x=>JSON.stringify(x)))].sort(),configs};
}
function cert(z){
 const u=summary(z),r=summarized(u,null),base=assess(r);
 if(base.valid)return {base,ids:[]};
 const broken=groups.filter(g=>r[g].iv[0]>r[g].iv[1]);
 if(broken.length>1)return {base,ids:[]};
 if(broken.length===1){
  const o=u[broken[0]];
  return {base,ids:[...new Set([o.lo[0].id,o.hi[0].id])]};
 }
 const iv=sideKeys.map(([a,b])=>[r[a].iv[0]-r[b].iv[1],r[a].iv[1]-r[b].iv[0]]);
 const before=iv[0][1]<iv[1][0]?0:1;
 const after=1-before;
 const [h1,t1]=sideKeys[before],[h2,t2]=sideKeys[after];
 return {base,ids:[...new Set([u[h1].hi[0].id,u[t1].lo[0].id,u[h2].lo[0].id,u[t2].hi[0].id])]};
}
const fixture=(q)=>Object.fromEntries(Object.entries(q).map(([g,rows])=>[g,rows.map(([l,r],i)=>({l,r,id:g+i}))]));
const disjoint=fixture({AH:[[4,4]],AT:[[1,1]],JH:[[5,5]],JT:[[1,1]]});
const nonconvex=fixture({AH:[[0,0],[2,2]],AT:[[0,0]],JH:[[0,2]],JT:[[0,0]]});
const D=options(disjoint,true), N=options(nonconvex,true);
const rng=(()=>{let k=46219;return n=>{k=(Math.imul(k,1664525)+1013904223)>>>0;return (k>>>8)%n}})();
let comparisons=0,admissible=0,certChecks=0;
for(let i=0;i<350;i++){
 const d={};for(let j=0;j<groups.length;j++){
  const g=groups[j], n=rng(5), base=rng(5);
  d[g]=Array.from({length:n},(_,k)=>{
   const start=i%2?base-rng(4):rng(10),end=i%2?base+rng(4):start+rng(3);
   return {id:g+k,l:start,r:end};
  });
 }
 const all=options(d,false),reduced=options(d,true);
 if(JSON.stringify(all.patterns)!==JSON.stringify(reduced.patterns))throw Error('summary lost outcome');
 const cc=cert(d);
 const certValid=cc.base.valid||cc.ids.some(id=>assess(summarized(summary(d),id)).valid);
 if(certValid!==all.configs.some(x=>x.valid)||cc.ids.length>4)throw Error('baseline failure certificate');
 if(!cc.base.valid&&cc.ids.length){
  const good=[...new Set(cc.ids.map(id=>assess(summarized(summary(d),id))).filter(x=>x.valid).map(x=>JSON.stringify(x)))].sort();
  const expected=[...new Set(all.configs.filter(x=>x.valid).map(x=>JSON.stringify(x)))].sort();
  if(JSON.stringify(good)!==JSON.stringify(expected))throw Error('cert missed a feasible range after a failed baseline');
 }
 certChecks+=cc.ids.length+1;
 comparisons+=all.count;if(reduced.configs.some(x=>x.valid))admissible++;
}
const cap={genericIncludingNoRemoval:1+2*groups.length,atLeastSingletonTGroupsFromFixedMargins:2,metadataUpperIncludingNoRemoval:1+2*groups.length-2};
const output={
 C1112:{withinFaceIntervalsFrozen:true,groups:groups.length,mixedCells:5,onlyBetweenCellCycle:1,featureValuesMeasured:false},
 C1113:{groupInterval:'[greatest lower endpoint,least upper endpoint]',mixedCellDifference:'[lower A minus upper B,upper A minus lower B]',conditionalAdditiveFeasibleIffNonemptyGroupsAndOverlappingHTContrastIntervals:true},
 C1114:{allowedGrossErrorsAtMost:1,compressedExtrema:['two greatest lower endpoints','two least upper endpoints','anonymous per-group face IDs','group size'],distinctCandidateDeletionCap:cap},
 C1115:{ifObservedGroupLosesLastFaceItsConstraintGone:true,ifHTSupportRemovedNoTwoCellCycleCheck:true,syntheticDisjointNoRemoval:D.configs[0],syntheticDisjointCanPassOnlyWithSupportLoss:D.configs.filter(x=>x.valid).every(x=>x.hs<2)},
 C1116:{maxExistenceChecksUsingFailedBaselineCertificate:5,syntheticChecksWithCertificate:certChecks,conditionalHTFeasibleResultIsUnionNotConvexHull:true,syntheticUnionWithAGap:N.configs.filter(x=>x.valid).map(x=>x.interval),noIntervalUnionAssumedToHaveAllIntermediateValues:true},
 C1117:{newVerificationSyntheticCases:350,syntheticDirectDeletionChoices:comparisons,syntheticModelsCompatibleWithSomeRemoval:admissible,originalMetadataOnly:true},
 C1118:{actualEndpointOrToleranceSetAvailable:false,independentManuscriptReadings:0,originalDataRead:false}
};
process.stdout.write(JSON.stringify(output)+'\n');
