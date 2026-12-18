'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
function frozen(i,h){const b=fs.readFileSync(process.argv[i]);if(sha(b)!==h)throw Error('different archived witness');return b.toString('utf8');}
if(process.argv.length!==8)throw Error('pass each archived expected output followed by its method: C554–560, C285–288, C295–297');
const w=JSON.parse(frozen(2,'d11ebdc7a0c51f976c0efe216940e92ce698faa5c2cffa3a0ec91a3da514e1e5'));
frozen(3,'979bd4f9288e1c252709648f467fd48a1a736e33ed1be691d273803ae9b40411');
const ed=['ZL','RF'];
const rows=ed.map(e=>{
 const seg=w.C558[e], b=w.C559[e], j=w.C554[e];
 const W=seg.literalAWholeTokenIntervals,S=seg.literalATwoConsecutiveTokenIntervals,B=b.amongSplitIntervals[0];
 if(S!==b.amongSplitIntervals[1]||B!==b.allIntervalsPrecededByBRate[0]||W+S!==4||
    B!==j.reverseCombinedHits||j.forwardJoinedSubstringHits!==0)throw Error('different admitted comparison');
 return [...Array(W).fill(0),...Array(S-B).fill(1),...Array(B).fill(3)];
});
const [Z,R]=rows, T=Array.from({length:5},()=>new Map());
function walk(i,used,k,D,B,DB,S,sgn){
 if(i===Z.length){const key=[D,B,DB,S,sgn].join(',');T[k].set(key,(T[k].get(key)??0)+1);return}
 walk(i+1,used,k,D,B,DB,S,sgn);
 for(let j=0;j<R.length;j++)if(!(used>>j&1)){
  const d=(Z[i]^R[j])&1,b=((Z[i]^R[j])>>1)&1;
  walk(i+1,used|1<<j,k+1,D+d,B+b,DB+d*b,S+((Z[i]&R[j])>>1),sgn+(R[j]>>1)-(Z[i]>>1));
 }
}
walk(0,0,0,0,0,0,0,0);
const range=c=>[Math.min(...c),Math.max(...c)];
const C579=T.map((t,k)=>{
 const v=[...t.keys()].map(x=>x.split(',').map(Number)), g=i=>range(v.map(x=>x[i]));
 return {hypotheticalPairedIntervals:k,numberOfPartialMatchingsIncludingDistinctAbstractRows:[...t.values()].reduce((a,b)=>a+b,0),
  boundaryStateMismatches:g(0),recordedPredecessorFlagMismatches:g(1),
  bothMismatchesAtSamePair:g(2),pairsWithFlagTrueInBoth:g(3),rfMinusZlPredecessorFlag:g(4)};
});
const C580={completePairingOnly:[...T[4].keys()].sort().map(x=>x.split(',').slice(0,3).map(Number)),
 tupleLegend:['boundaryStateMismatches','recordedPredecessorFlagMismatches','bothMismatchesAtSamePair'],
 minimumNumberOfPairsThatForcesAnEditorialBoundaryStateDifference:C579.find(x=>x.boundaryStateMismatches[0]>0).hypotheticalPairedIntervals,
 genuinePhysicalCorrespondenceUnverified:true};
const C581={status:'unscored',eligibleDistinctPhysicalPairsConfirmed:0,eligiblePhysicalPairExistenceUnknown:true,requiresIndependentSameOffsetGapJudgments:true};

const ark=JSON.parse(frozen(4,'31266ac4a4cf40fb66cd6b0d89038ae9ae4d543cba6926ddd6be6db55d2d7057')), m1=frozen(5,'82136283995492ed25a53dedc5ada92ef80e09cd123dc4c97c356cecd5920bac');
const ag=JSON.parse(frozen(6,'53945df92cebc17c08084724d9f3b5ff6c84f3d6ad0a9006bc060e67f8d0a426')), m2=frozen(7,'ad3eb2d86c4b91850effdb8849da9ded658e30832233ccb1109ab96f4a685e26');
const dig='4db934ff185bdc1b2adca1403a7273c505410d34f28d4c1e5e62f5123abc9700';
if([m1,m2].some(s=>!s.includes(dig)))throw Error('different archived canonical witness');
const panel=ark.panels.f68r3, g=ag.c296c297.report.f68r3;
const ed3=['H','U','V'], elig=ed3.map(k=>panel[k][1]);
if(Object.keys(panel).sort().join(',')!=='H,U,V'||ed3.some(k=>panel[k][0]!==g.sites[0])||
   g.pairs[2]!==0||String(elig)!=='9,6,7')throw Error('different star scope');
const [siteTotal, multiples]=g.sites, [pairTotal,,,different]=g.pairs;
const tri=(pairTotal-multiples)/2,double=multiples-tri;
if(double!==1||tri!==6||elig[1]!==tri)throw Error('unexpected admission attribution');
const single=elig.map((n,i)=>n-tri-(i!==1?double:0));
const none=siteTotal-multiples-single.reduce((x,y)=>x+y,0);
if(none!==1||String(single)!=='2,0,0')throw Error('unexpected single-witness counts');
const patterns=[];
for(let allDiff=0;allDiff<=tri;allDiff++)for(let twoAgree=0;twoAgree<=tri-allDiff;twoAgree++)for(const differentDouble of [0,1])
 if(3*allDiff+2*twoAgree+differentDouble===different)
  patterns.push([allDiff,twoAgree,tri-allDiff-twoAgree,differentDouble]);
const rankQueries=range(patterns.map(x=>x[0]+x[1]));
const C582={physicalSitePositions:siteTotal,threeEligible:tri,twoEligible:double,twoEligibleWitnesses:['H','V'],
 oneEligible:single[0],singleEligibleWitness:'H',noneEligible:none,rawPairComparisons:pairTotal};
const C583={samePositionsCommonToAllThree:tri,distinctStringDisagreementPositions:rankQueries,patterns,
 patternLegend:['allThreeDifferent','exactlyTwoAgree','allThreeAgree','differentAtPairOnlyPosition']};
const C584={adjudicationsNecessaryAndSufficientInWorstCaseForRelativeRank:rankQueries,
 adjudicationsForAbsoluteAccuracyWithinTheCommonSixInWorstCase:tri,
 requiresIndependentlyResolvedTruthIncludingDefiniteNonmatchNotJustUnclear:true,verifiedTruthAtPositions:0};
console.log(JSON.stringify({C579,C580,C581,C582,C583,C584,independentlyVerifiedManuscriptReadings:0,originalDataRead:false}));
