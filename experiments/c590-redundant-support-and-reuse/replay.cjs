'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["398e5b5388e4ece2638025372121dbba5ecf2efe94077bc5c059286493017a07","cc810dfb0fc252d5ae24c7310b1dac7e0d1439a3878fe4623213167abc6d10c9","ba1048300ab7b056fabde4af8290db2b1356a203b4b8f7dd76a8791569f5d605","bd7dce46dba14effc7e0689dd3c48c572a9f928c5a0a2cd8e74f035aaa099a1f"];
if(process.argv.length!==6)throw Error('pass archived C520 output and README, then C524 output and method');
const inputs=process.argv.slice(2).map((p,i)=>{const bytes=fs.readFileSync(p);if(sha(bytes)!==pins[i])throw Error('prior archive drift');return bytes.toString('utf8')});
const before=JSON.parse(inputs[0]), controls=JSON.parse(inputs[2]).report;
const E=[['B','T','M'],['C','T','N'],['H','P','O'],['H','T','A'],['H','T','H']];
const V=['B','C','H','P','S','T'], pop=n=>n.toString(2).replace(/0/g,'').length;
function data(edges){
 const blocks=[...new Set(edges.map(e=>e[2]))];
 function links(removed){
  const state=Object.fromEntries(V.map(v=>[v,v]));
  for(const [a,b,g] of edges)if(!(removed&(1<<blocks.indexOf(g)))){
    const p=state[b], q=state[a];for(const x of V)if(state[x]===p)state[x]=q;
  }
  return state;
 }
 const cuts=[];
 for(let n=0;n<(1<<blocks.length);n++)cuts.push(links(n));
 function distance(a,b){return Math.min(...cuts.flatMap((r,k)=>r[a]!==r[b]?[pop(k)]:[]))}
 function property(maxLoss){const checked=cuts.filter((_,n)=>pop(n)<=maxLoss);return [checked.length,checked.filter(row=>new Set(Object.values(row)).size!==1).length]}
 return {blocks,property,distance};
}
const base=data(E);
for(const [i,a] of V.entries())for(const b of V.slice(i+1)){
  if(base.distance(a,b)!==before.C521.declaredQuireContrastDistances[a+b])throw Error('archive graph mismatch');
}
const C590={};
for(const [tag,k,extra] of [
 ['oneKnownErasure',2,[['S','B','X'],['P','B','X'],['S','C','Y']]],
 ['oneUnknownError',3,[['S','B','X'],['C','P','X'],['S','C','Y'],['B','P','Y'],['S','P','Z']]]
]){
 const en=base.blocks.length, num=data([...E,...extra]), lowerEndpoints=k+3*(k-1), minE=Math.ceil(lowerEndpoints/2), [n,f]=num.property(k-1);
 if(f||num.blocks.length-en!==k||extra.length!==minE)throw Error('support bound not attained');
 C590[tag]={minimumNewBlocks:k,minimumNewPairwiseSupports:minE,forcedNewEndpoints:lowerEndpoints,
  illustrativeAddedSupports:extra,deletionSetsChecked:n,disconnectedDeletionSets:f};
}
const fixtures={
 ZL:[[[82,20],[48,16],[62,8],[57,10],[79,18],[49,19]],[[36,29]]],
 IT:[[[54,2],[64,23],[80,25],[90,11]],[[64,19],[80,40]]],
 RF:[[[51,3],[63,30],[75,18],[90,11]],[[63,14],[75,44]]]
};
const id={ZL:[0,0,1,0,0],IT:[0,1,0,0,1],RF:[0,1,0,0,1]}, C591={};
const total=w=>w.reduce((a,b)=>a+b,0);
for(const name of Object.keys(fixtures)){
 const q=controls[name].C524;
 const P=q.panelWordCountWindows, n=q.referenceCountByTarget, cap=q.eligibleReferenceFaceCap;
 const [a,b,d,c]=n;
 const has=(i,l)=>l>=P[i][0]&&l<=P[i][1];
 const eq=(i,j)=>P[i][0]<=P[j][0]&&P[i][1]>=P[j][1];
 let lower, branches;
 if(name==='ZL'){
  for(let l=0;l<=Math.max(...P.map(x=>x[1]));l++){
   const [A,B,D,C]=[0,1,2,3].map(i=>has(i,l));
   if((B&&!A&&!C)||(A&&C&&!B)||(C&&!A&&!D))throw Error('length inclusion absent');
  }
  const sameD=Math.ceil((b+Math.max(0,c-d))/2);
  const otherD=Math.ceil((b+Math.max(0,a+c+d-cap))/2);
  const mixed=a+b+c-cap;
  lower=Math.min(sameD,otherD,mixed);branches={threeSameCurrierDAlsoSame:sameD,threeSameCurrierDSeparate:otherD,threeNotSameCurrier:mixed};
 }else{
  if(!eq(0,1))throw Error('nested reference windows required');
  const same=b,disjoint=c-(cap-a-b);
  lower=Math.min(same,disjoint);branches={firstTwoSameCurrier:same,firstTwoDifferentCurrier:disjoint};
 }
 const g=fixtures[name], z=id[name], capF=total(g.flat().map(x=>x[1]));
 const count=(i,j)=>z[i]!==z[j]?0:total(g[z[i]].flatMap(([l,nn])=>has(i,l)&&has(j,l)?[nn]:[]));
 const actual=n.map((_,i)=>count(i,i)), co=[[0,1],[0,3],[1,3]].map(([i,j])=>count(i,j));
 if(capF>cap||String(actual)!==String(n)||Math.max(...co)!==lower)throw Error('sharp fixture failed');
 C591[name]={comparedTargetOrdinals:[1,2,4],lowerBoundForLargestPairIntersection:lower,caseLowerBounds:branches,
  anonymousConstructionSupportsAllFiveCounts:actual,anonymousConstructionDistinctFaces:capF,anonymousConstructionPairShares:co};
}
console.log(JSON.stringify({C590,C591,actualNewSupportMeasured:false,actualControlPairIdentified:false,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
