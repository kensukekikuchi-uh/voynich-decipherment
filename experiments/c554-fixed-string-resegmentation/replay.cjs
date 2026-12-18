'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["eb45a12429ec4cb59ba891e446f123ef063aac5877847bf56f3dbf42662afb5b","36506c3e79054eca50eba5b9df11a2075f9bef38b5539bd9045689ed853f2b88","242ea9064c12e3a0d3c1d0671b1aa0f95408ff71de32819dff99f2558beb5d6f","6c2cc340c1ece5bd885aba0a70193946e2f9cbecfa2f9b415117a8426dfbf834"];
if(process.argv.length!==6)throw Error('usage: pass prior C256 and C259–261 expected/method pairs');
const v=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('wrong prior pinned archive');return b});
const rows=i=>v[i].toString('utf8').trim().split('\n').map(s=>JSON.parse(s));
const R=rows(0),S=rows(2),sum=x=>x.reduce((a,b)=>a+b,0);
const C554={},C555={},C556={},C558={},C559={},C560={};
for(const [i,[ed,shapes,actual,raw,filters]] of S.entries()){
 const [e,locus,data]=R[i];if(ed!==e)throw Error('different editions');
 if(!shapes){if(data!==null)throw Error('older scope divergence');C554[ed]={status:'unscored',usableQuery:false};continue;}
 if(locus!==1||!data||data[2][0]||data[3][0])throw Error('old exact adjacent scope');
 const [F,B]=shapes,f=sum(F[0].map(x=>x[1])),b=sum(B[0].map(x=>x[1]));
 if(f!==0||F[1]!==0||!b||B[0].length!==1||B[0][0][0]!=='1,1,1,0,1')throw Error('changed alignment flags');
 C554[ed]={forwardJoinedSubstringHits:f,canFixForwardByResegmentationInsideAdmittedRun:false,reverseCombinedHits:b,numericFaceOrPanelIdsWithReverse:B[1]};
 C555[ed]={reverseHitTokenCount:3,minimumWithinHitMergesToGetTwoReverseTokens:1,oldReverseDirectAdjacentHits:data[3][0]};
 const [d,e0,h]=actual,[whole,direct,all,controlsWithHit]=raw;
 if(d!==e0||direct||!h||h!==b||controlsWithHit||filters.some(x=>x[1]!==0)||data[0][0]!==whole)throw Error('different singleton or split count scope');
 C556[ed]={untargetedControlTypes:all,anySplitOpportunityControlTypes:filters[0][0],exactOpportunityMatchedControlTypes:filters[2][0],
  queryInclusiveDescriptiveRanks:[all,filters[0][0],filters[2][0]].map(n=>n?[1,n+1]:null)};
 const n=whole+d;
 C558[ed]={literalAWholeTokenIntervals:whole,literalATwoConsecutiveTokenIntervals:d,
    oneOrTwoTokenIntervals:n,whatIsCounted:'admitted transcript-run intervals, not physical marks'};
 C559[ed]={allIntervalsPrecededByBRate:[h,n],amongSplitIntervals:[h,d],
   amongIntervalsWithAdmittedPredecessorRateBounds:[[h,n],[h,e0]]};
 C560[ed]={minimumSubstitutionsToTransformFixedReverseStringIntoForwardLowerBound:2,
   exactMinimumWithinFixedHitUsingSeparateWholeTokenBlockSwapAndMerge:2};
}
const ids=Object.values(C554).map(x=>x.numericFaceOrPanelIdsWithReverse??0);
const joined=Object.values(C556).map(x=>x.anySplitOpportunityControlTypes);
const C557={usableEditionCount:joined.length,
 looseOpportunityDistinctControlTypeBounds:[Math.max(...joined),sum(joined)],
 numericFaceOrPanelIdUnionBounds:[Math.max(...ids),sum(ids)],sharedPhysicalSitesVerified:false};
console.log(JSON.stringify({C554,C555,C556,C557,C558,C559,C560,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
