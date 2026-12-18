'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["4f01f3aad3ff6580511668b9bd855e234fbbd7b835587b00533cfd61cdacb0b0","813845e88226fcc857e80697fb4af939e4b31321daa15e1edbee92c7f47d4b0f","779fbc6be6087f0e49566f20ea9cdd2cc8af00f260d563df128a45c6ed47f504","f2b0924f4452370a493a2382b1fc39b5adcd0a4587f700fd419824a12522226a"];
if(process.argv.length!==6)throw Error('pass C243–246 and C395–397 old output/method pairs');
const read=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('upstream archive drift');return b.toString('utf8')});
const herb=read[0].trim().split('\n').map(x=>JSON.parse(x)), macer=JSON.parse(read[2]), ctl=macer.c396;
const C601=herb.map(([ed,,direct])=>{
 if(direct.length!==2||direct.some(x=>x[0]!==true||x[2]!==0||x[1]!==direct[0][1]))throw Error('changed direct-label cohort');
 return {edition:ed,proposedTargetAdmittedTokens:direct[0][1],specificPlantLabelExactHits:direct[0][2],
  eligibleAdjacentContainerLabelEvidence:'not scored',maximumPlantMinusContainerIfContainerIsEligible:0,
  independentlyVerifiedPlantReferent:false};
});
const W=ctl.rawWindows[0], vectors=ctl.results.incidence, lens=ctl.results.length.contiguous;
const v0=vectors.contiguous.candidateBins_1_2_5_20_100_inf,v1=vectors.spaced.candidateBins_1_2_5_20_100_inf,lens0=lens.candidateBins_1_2_5_20_100_inf;
if(String(v0)!=='13451,170,49,0,0,0'||String(v1)!=='13301,303,62,4,0,0'||
 vectors.contiguous.max!==5||vectors.spaced.max!==6||lens.max!==25||
 String(lens0)!=='2368,2074,4451,4706,71,0'||W!==13670)throw Error('different archived search universe');
const C602={assumesPlantedMutationHasAnAllowedInverse:true,truePositionInFullInclusiveRepairByConstruction:true,
 signatureOnlyUniqueTruePositionCeilings:{contiguous:[v0[0],W],spaced:[v1[0],W]},
 minimumTruePositionsNotUniquelyRankableWithThisSignatureOnly:{contiguous:W-v0[0],spaced:W-v1[0]},
 furtherLossUnderSpacing:v0[0]-v1[0],actualRepairScoresUnobserved:true,
 plantedAlternateTrialsInEarlierFullUniverse:macer.c397.mutations,
 minPlantedTrialsNotUniquelyRankableBecauseOfOriginalCollision:{contiguous:100*(W-v0[0]),spaced:100*(W-v1[0])},
 truePositionsWithOtherChapterExactIncidenceCompetitors:Object.fromEntries(['contiguous','spaced'].map(k=>[k,sumChapter(vectors[k].uniqueSameOtherBoth)]))};
function sumChapter(s){return s[2]+s[3]}
function histogram(q,lo,hi,mustUseMax=false){
 const res=Array.from({length:q+1},()=>[Infinity,-Infinity]);
 const start=mustUseMax?hi:0, m=mustUseMax?1:0;res[start]=[m,m];
 for(let i=start;i<=q;i++)if(res[i][0]!==Infinity){
  for(let s=lo;s<=hi&&s+i<=q;s++){
   const [a,b]=res[i+s];res[i+s]=[Math.min(a,res[i][0]+1),Math.max(b,res[i][1]+1)];
  }
 }
 return res[q];
}
const band=[[1,1],[2,2],[3,5],[6,20],[21,25]], lg=lens0.slice(0,5).map((n,i)=>histogram(n,...band[i],i===4));
const range=v=>[Math.min(...v),Math.max(...v)], sum=s=>s.reduce((a,b)=>a+b,0), fixtures=[], all=[];
for(let n3=0;n3<=16;n3++)for(let n4=0;n4<=12;n4++)for(let n5=1;n5<=9;n5++){
 if(3*n3+4*n4+5*n5!==v0[2])continue;
 all.push([n3,n4,n5]);
 for(let t=0;t<=85;t++){
 const n12=v1[1]-2*t;if(n12<0||n12>v0[0]-v1[0])continue;
 const rem=[0,v0[0]-v1[0]-n12,85-t,n3,n4,n5];
 for(let a=0;a<=Math.min(4,rem[1]);a++)for(let b=0;b<=Math.min(2,rem[2]);b++)
 for(let c=0;c<=Math.min(1,rem[3]);c++)for(let d=0;d<=Math.min(1,rem[4]);d++)if(a+2*b+3*c+4*d===v1[3]){
   const six=[0,a,b,c,d,0];
   const cost=(mode)=>n12+rem.slice(1).reduce((s,n,i)=>{const k=i+1;
    return s+six[k]*(6-k)+(n-six[k])*((mode==='max'?5:Math.max(k,3))-k);
   },0);
   if(sum(rem.slice(1).map((n,i)=>(n-six[i+1])*(i+1)))!==v1[2])throw Error('remaining margin mismatch');
   fixtures.push({oldLargeClassCounts:[n3,n4,n5],oldTwoMemberClassesRemainingAtTwo:t,
    oldSingletonsGoingToTwo:n12,classesGoingToSixByOriginalSize:six.slice(1),minAdded:cost('min'),maxAdded:cost('max')});
 }
 }
}
const C603={contiguousLengthDistinctSignatureBounds:[0,1].map(k=>sum(lg.map(x=>x[k]))),
 contiguousLengthClassCountByCandidateSizeBandBounds:lg,
 contiguousIncidenceDistinctSignatureBounds:range(all.map(x=>v0[0]+v0[1]/2+sum(x))),
 contiguousIncidenceUnorderedPairsWithIdenticalSignatureBounds:range(all.map(([a,b,c])=>v0[1]/2+3*a+6*b+10*c))};
const min=fixtures.reduce((x,y)=>x.minAdded<=y.minAdded?x:y), max=fixtures.reduce((x,y)=>x.maxAdded>=y.maxAdded?x:y);
const C604={trueQueriesAndContiguousCandidatesAreSameUniverse:W,
 originallySingletonSignaturesAcquiringExactlyOneGapCandidate:range(fixtures.map(x=>x.oldSingletonsGoingToTwo)),
 possibleValuesInThatRangeHaveOddParity:true,
 extraGapPathsSharingAnyContiguousTruePositionSignatureBounds:[min.minAdded,max.maxAdded],
 numberOfExtraGapPathsInWidenedUniverse:ctl.rawWindows[1]-W,
 origSizeFiveSignatureGroupsCannotAcquireAnotherGapCandidate:true,
 anonymousMinimumWitness:min,anonymousMaximumWitness:max};
console.log(JSON.stringify({C601,C602,C603,C604,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
