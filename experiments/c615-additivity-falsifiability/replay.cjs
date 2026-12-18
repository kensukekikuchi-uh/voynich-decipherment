'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["dcab9680cd2753466672e4a09c404c98d0c5b8ff6698dc8e9e705447b57ed9c9","fc3309a391e531ae35226d6cbd6029a13e811c0b1e39892da515c89f4d55dd40","f297e19d1fed1ca38d9fec93d50fd748929a47d6085153843f95d4441b200ad4","ef64f1be0260097791d178dac3f788b5ea4703971bb1f159e8e95df47a74e3b1"];
if(process.argv.length!==6)throw Error('pass both C257–258 and C590–591 archive output/method pairs');
const v=process.argv.slice(2).map((q,i)=>{const b=fs.readFileSync(q);if(sha(b)!==pins[i])throw Error('wrong predecessor');return b.toString('utf8')});
const rows=v[0].trim().split('\n').map(JSON.parse), ext=JSON.parse(v[2]).C590;
const [edition, totals, [cells,n,occupied,comps,lists]]=rows[0];
if(rows.some(x=>x[1][0]!==totals[0]||JSON.stringify(x[2])!==JSON.stringify(rows[0][2])))
 throw Error('diagram design differs by edition');
const V=[...comps.join('')], edges=lists.flatMap(([p,k])=>[...k].map(q=>[p[0],p[1],q]));
const supported=(a,b)=>lists.some(([p])=>p.includes(a)&&p.includes(b));
for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)for(let k=j+1;k<n;k++)
 if(supported(V[i],V[j])&&supported(V[j],V[k])&&supported(V[i],V[k]))throw Error('a mixed cell may have more than two classes');
const axes=n+cells-comps.length, two=occupied-cells;
const C615={editions:rows.map(x=>x[0]),admittedFaces:totals[0],cells,occupiedClassCellCombinations:occupied,
 additiveDesignRank:axes,classAndCellComponents:comps.length,maximumClassesInOneCell:2,
 twoClassCells:two,oneClassCells:cells-two,faceLevelResidualDegreesOfFreedomIfAllHaveOneFeature:totals[0]-axes,
 withinOccupiedCombinationFreedomIfValuesMeasured:totals[0]-occupied,betweenOccupiedMeansAdditivityRestrictions:occupied-axes};
function graph(E){
 const v=Object.fromEntries(V.map(x=>[x,x]));
 for(const [a,b] of E){const r=v[b],s=v[a];for(const x of V)if(v[x]===r)v[x]=s}
 const components=new Set(Object.values(v)).size;
 return {components,checkCount:E.length-V.length+components,HTconnected:v.H===v.T};
}
const C616={allObservedSupports:graph(edges),cycleUsesCrossQuireParallelHTEdges:['A','H'],
 whileDroppingEitherDirectHTSupportKeepsContrastButRemovesItsCheck:['A','H'].map(q=>({q,...graph(edges.filter(e=>e[2]!==q))})),
 actualScalarDifferencesMeasured:false};
const C617=[];
for(const [name,changes,t] of [
 ['one-known-erasure', ext.oneKnownErasure.illustrativeAddedSupports,1],
 ['one-unknown-error', ext.oneUnknownError.illustrativeAddedSupports,2]
]){
 const E=[...edges,...changes], Q=[...new Set(E.map(e=>e[2]))], dist={};let total=0, checks=[];
 // Each example has no cycle in any one block on its own.
 if(Q.some(q=>graph(E.filter(e=>e[2]===q)).checkCount!==0))throw Error('not a strictly cross-block cycle argument');
 for(let r=0;r<1<<Q.length;r++)if(r.toString(2).replace(/0/g,'').length<=t){
   const g=graph(E.filter(e=>!(r&(1<<Q.indexOf(e[2])))));
   if(g.components!==1)throw Error('illustrative robustness not attained');
   checks.push(g.checkCount);dist[g.checkCount]=(dist[g.checkCount]||0)+1;total++;
 }
 C617.push({illustrativeDesign:name,blockRemovalCap:t,deletionScenarios:total,
    algebraicallyIndependentCycleRestrictionsAcrossScenarios:dist,minSurvivingChecks:Math.min(...checks),
    allRemainingCyclesUseAtLeastTwoBlocks:true,physicalFeatureValuesVerified:false});
}
console.log(JSON.stringify({C615,C616,C617,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
