'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["dcab9680cd2753466672e4a09c404c98d0c5b8ff6698dc8e9e705447b57ed9c9","fc3309a391e531ae35226d6cbd6029a13e811c0b1e39892da515c89f4d55dd40","1f43ebd458acd0c49cb23b25043a2895385e576598f837081f8c1ef38fa8a47d","f72f224cc4c61f04e5b551c11c528d4e40dbb4771d26bbc5630b0a8ed6171bdc","385127c5bb163ec82609b0e01713530653375140798776336198660ec2c0a362","2ea317bd132f462aacf38dc1f8f6fb525e16061c7137e36134318004e6983adc"];
if(process.argv.length!==8)throw Error('usage: pass the prior C257, C268 and C272 expected/method file pairs');
const inputs=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('wrong predecessor');return b});
const rows=x=>x.toString('utf8').trim().split('\n').map(s=>JSON.parse(s));
const data=rows(inputs[0]),o=rows(inputs[2])[0],label=rows(inputs[4]);
const eds=data.map(r=>r[0]), pop=x=>x.toString(2).replace(/0/g,'').length;
if(data.some(r=>JSON.stringify(r[2])!==JSON.stringify(data[0][2])))throw Error('unexpected edition design differences');
const [,tot,q,robustOld]=data[0], types=[...q[3].join('')].sort(), edg=q[4].map(([p,qs])=>[[...p],[...qs]]),
  groups=[...new Set(edg.flatMap(e=>e[1]))].sort(), all=(1<<groups.length)-1;
function linked(a,b,S){
  const seen=new Set([a]); let change=true;
  while(change){change=false;
    for(const [[u,v],Q] of edg)if(Q.some(g=>S&(1<<groups.indexOf(g)))&&seen.has(u)!==seen.has(v)){seen.add(u);seen.add(v);change=true}
  }
  return seen.has(b);
}
const target=[...q[3].find(s=>s.length>1)];
let k=100,minsets=[];
for(let S=0;S<=all;S++)if(target.every(x=>linked(x,target[0],S))){
  const n=pop(S),l=groups.filter((g,i)=>S&(1<<i));
  if(n<k){k=n;minsets=[]}
  if(n===k)minsets.push(l);
}
const C520={commonDesignEditions:eds,targetComponent:target,isolatedClasses:types.filter(x=>!target.includes(x)),
  minimumQuireSupportCountForAllNonisolatedTypes:k,minimumQuireSets:minsets};
const contrastDist={};
for(const [i,a] of types.entries())for(const b of types.slice(i+1)){
  let dist=groups.length;
  for(let removed=0;removed<=all;removed++)if(!linked(a,b,all^removed))dist=Math.min(dist,pop(removed));
  contrastDist[a+b]=dist;
}
const by=(v)=>Object.keys(contrastDist).filter(k=>contrastDist[k]>=v);
const C521={declaredQuireContrastDistances:contrastDist,oneKnownQuireErasureDistinguishable:by(2),
  oneUnknownQuireValueErrorUniformlyCorrectable:by(3),
  noisyOrInteractiveIllustrationInferenceAssessed:false};
if(String(C521.oneKnownQuireErasureDistinguishable)!==String(robustOld))throw Error('canonical missing-quire result changed');
const C522={ZL:{beforeTraining:tot[1],afterTraining:tot[2],uniqueHeldFaces:tot[3],uniqueHeldQuires:tot[4]},otherAlignedEditions:data.slice(1).map(r=>[r[0],r[1][2]])};
const shapes=new Set(),mmax=new Set(),afterOne=new Set();
for(let a=1;a<=3;a++){
 const E=[];for(let i=0;i<a;i++)for(let j=a;j<4;j++)E.push([i,j]);
 for(let b=0;b<(1<<E.length);b++){
    if(pop(b)!==3)continue;const K=E.filter((_,j)=>b&(1<<j)), deg=Array(4).fill(0);
    for(const [i,j] of K){deg[i]++;deg[j]++}
    if(deg.includes(0))continue;
    shapes.add(deg.slice().sort((a,b)=>b-a).join(','));
    mmax.add(K.some(([i,j])=>K.some(([u,v])=>u!==i&&u!==j&&v!==i&&v!==j))?2:1);
    afterOne.add(3-Math.max(...deg));
 }
}
C522.feasibleHeldDegreeSequences=[...shapes].sort();
C522.possibleMaxFaceDisjointPairCounts=[...mmax].sort();
C522.possibleWorstCaseRemainingPairsAfterOneHeldFaceDeletion=[...afterOne].sort();
C522.afterDroppingOnlyEligiblePTrainingQuire=0;
if(o.versions.some((v,i)=>v.total!==label[i][1][1][0]+2)||o.hist[3]!==o.both||label.some(x=>x[1][1][3]))throw Error('outside-example scope differs');
const outLabel=Object.fromEntries(label.map(([ed,v])=>[ed,{faces:v[1][0],facesEnteringLp:v[1][1],pureLpTokens:v[1][2],admittedPairs:v[1][3]}]));
const C523={strictCompleteOpeningsInAllThreeOutsideExamples:o.hist[3],
 completeOpeningsAfterAtMostTwoExtraExcludedFacesBounds:[o.hist[3]-2,o.hist[3]],outLabel,
 folioCountBoundsAfterAlsoRemovingOneExcludedFolio:[o.posthocLeafDiagnostic.remainingDistinctFolioNumbers-1,o.posthocLeafDiagnostic.remainingDistinctFolioNumbers],
 labelTestZeroExposureNotFailedReadings:true};
console.log(JSON.stringify({C520,C521,C522,C523,independentlyVerifiedManuscriptReadings:0,originalDataRead:false}));
