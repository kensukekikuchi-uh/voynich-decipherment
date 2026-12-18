'use strict';
const folds=[{"N":467,"h":697,"g":574},{"N":486,"h":708,"g":579}];
const pooled={N:953,hBothMajorityMinusMinority:452,gBothMajority:393,gBothMinority:193,hBothMinorityBounds:[0,250]};
const q=[1,0,-1];
function score(i,gold){return i===gold?1:0;}
const width=q.map((a,i)=>q.map((b,j)=>Math.abs(a-b)));
const table=[[0,1,1],[1,0,1],[1,0,0]];
const features=[];
for(let i=0;i<3;i++)for(let j=0;j<3;j++)for(let k=0;k<table[i][j];k++){
 const v=[score(i,0)-score(j,0),score(i,2)-score(j,2),0];
 features.push({v,w:Math.max(...v)-Math.min(...v)});
}
const z=2,h=features.filter(x=>Math.max(...x.v)>0).length,g=features.filter(x=>Math.min(...x.v)<0).length;
let possible=new Set([z]);for(const x of features)possible=new Set([...possible].flatMap(y=>x.v.map(v=>y+v)));
if(Math.min(...possible)!==z-g||Math.max(...possible)!==z+h)throw Error('independent interval check');
const folddelta=folds.map(({N,h,g})=>(h-N)-(g-N));
const lowerSites=folddelta.reduce((a,b)=>a+Math.ceil(Math.abs(b)/2),0);
const pooledDelta=folddelta.reduce((a,b)=>a+b,0);
let upper=0;
for(let x=0;x<=250;x++){
 const bothH=452+2*x,bothG=393+193;
 const sharedPlusLo=Math.max(0,452+x+393-953);
 upper=Math.max(upper,bothH+bothG-2*sharedPlusLo);
}
if(folddelta.join()!=='123,129'||lowerSites!==127||pooledDelta!==252||upper!==1254)throw Error('archived bounds');
const out={
 C1285:{contrast:'one fixed H-vs-G double-correctness score',unverifiedGoldChoicesIndependentForSharpness:true,thirdChoiceNeutral:true,actualIndependentGoldUnavailable:true},
 C1286:{partialGoldGapInterval:'[confirmed signed gap minus G-can-sole count, confirmed signed gap plus H-can-sole count]',threeAnonymousNumbersSufficeForOneFixedComparator:true,whenBothDoubleTotalsKnownOnlySameDoubleCountAlsoNeededForEndpoints:true,oppositeDoubleCountAdditionalForPrioritizingWidth:true,interiorElidedValuesPossible:true,artificialInterval:[z-g,z+h]},
 C1287:{unverifiedCellWidths:width,oppositeDoublesWidth:2,singleDoubleVsMixedWidth:1,otherWidth:0},
 C1288:{equalCostWidthPriority:[2,1,0],guaranteedResolutionOfSign:false,absoluteAccuracyAuditDifferent:true},
 C1289:{folds,fullHypotheticalReverseDropsByFold:folddelta,minimumInfluentialSitesUsingBothFolds:lowerSites,pooledOnlyLowerBound:Math.ceil(pooledDelta/2)},
 C1290:{pooled,relativeGoldUncertaintyWidthLowerBound:pooledDelta,pooledSeparateMarginsWidthUpperBound:upper,actualCrossTableUnknown:true},
 C1291:{requiresIndependentFixedPhysicalRegistration:true,adjudicatedGoldMustBeIndependentOfCandidatePredictions:true,scoreOriginalPredictionsNotRefits:true},
 C1292:{originalDataRead:false,oldReplayExecuted:false,actualIndependentManuscriptReadings:0}
};
process.stdout.write(JSON.stringify(out)+'\n');
