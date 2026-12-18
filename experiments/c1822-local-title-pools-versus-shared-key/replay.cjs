'use strict';
const pairRows=[[8,0],[8,1],[8,1],[12,6],[12,4],[12,4]];
const localBig=pairRows.filter(x=>x[0]>=12),cross=pairRows.filter(x=>x[0]===8);
const n=(z,i)=>z.reduce((s,x)=>s+x[i],0);
const A=[[0,1],[0,2],[0,3]],B=[[0,1],[1,2],[0,2]];
function signature(a,idx){
 const r=idx.map(i=>a[i]), keys=[...new Set(r.flat())];
 return keys.map(x=>r.map(w=>w.filter(j=>j===x).length).join(',')).sort().join(';');
}
const toyPairs=[[0,1],[0,2],[1,2]].map(q=>signature(A,q)===signature(B,q)),toyTriple=signature(A,[0,1,2])===signature(B,[0,1,2]);
const editPatterns=[];
for(let u=0;u<=3;u++)for(let v=0;v<=u;v++)for(let w=0;w<=v;w++)for(let z=0;z<=w;z++)if(u+v+w+z===3&&v>0)editPatterns.push([u,v,w,z]);
if(!toyPairs.every(Boolean)||toyTriple||localBig.length!==3||cross.filter(x=>x[1]===0).length!==1)throw Error('inconsistent');
console.log(JSON.stringify({impliedBigPoolsSameSize:4,smallPoolDisjointSize:2,localBig:{eligible:n(localBig,0),fit:n(localBig,1)},cross:{eligible:n(cross,0),fit:n(cross,1)},completePairwiseTriangles:2,sameIdPairConsistentUpperByEligibleTriangle:[2,1],sameIdPairConsistentUpperAcrossFourTriples:3,archivedExactTriples:0,toyPairs,toyTriple,bestFourAssignments:7,bestEditAllocationOuter:editPatterns,actualLabelTitleOrReadingVerified:false}));
