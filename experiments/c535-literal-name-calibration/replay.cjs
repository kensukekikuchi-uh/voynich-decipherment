'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
if(process.argv.length!==4)throw Error('usage: pass prior C383 expected and method');
const a=fs.readFileSync(process.argv[2]),b=fs.readFileSync(process.argv[3]);
if(sha(a)!=='ddcb17c86805d9494ba9e64ff28e257e4490e544c937ce3527d41d40946cb0ab'||sha(b)!=='959c84a6bc8177554d5c52dbc5260165c3a168c59aa5580cae205f7fbac916ab')throw Error('wrong prior archive');
const {c383:C}=JSON.parse(a.toString('utf8')),F=C.exactFound,M=C.exactMissing,N=F+M;
function confusion(tp,fp){return {TP:tp,FP:fp,FN:F-tp,TN:M-fp,correct:[tp+M-fp,N]}}
function of(i,k){return confusion(F-C.found[k][i][2],M-C.missing[k][i][2])}
const own=of(2,'own'),other=of(2,'other');
if(own.TP!==F)throw Error('literal occurrence must cover its triplets');
const C535={literalExactReference:{found:F,missing:M},ownAndOtherByWindowSize:[0,1,2].map(i=>({n:i+1,own:of(i,'own'),other:of(i,'other')})),
 alwaysPredictPresent:confusion(F,M)};
const lo=Math.max(0,own.FP+other.FP-M),hi=Math.min(own.FP,other.FP);
const C536={unknownAbsentTitlesCompleteInBoth:[lo,hi],
 ANDCorrectCountBounds:[other.TP+M-hi,other.TP+M-lo],
 ORCorrectCountBounds:[F+M-(own.FP+other.FP-lo),F+M-(own.FP+other.FP-hi)],
 ANDVersusOwnCorrectCountDelta:[other.TP-F+own.FP-hi,other.TP-F+own.FP-lo],
 TruthLabelsSameForBothPools:true};
const x=C.found.other[2],y=C.missing.other[2];
const reduce=(n,d)=>{let a=Math.abs(n),b=d;while(b)[a,b]=[b,a%b];return[n/a,d/a]};
const delta=(an,ad,bn,bd)=>reduce(bn*ad-an*bd,ad*bd);
const C537={otherPoolMissingPositionRates:[[x[3],x[1]],[y[3],y[1]]],
 otherPoolTitlesWithAnyGapRates:[[x[2],x[0]],[y[2],y[0]]],
 positionRateAbsentMinusPresent:delta(x[3],x[1],y[3],y[1]),
 titleRateAbsentMinusPresent:delta(x[2],x[0],y[2],y[0]),
 positionsPerTitleWithAnyGap:[[x[3],x[2]],[y[3],y[2]]],
 averageNormalizedTitleLength:[[C.found.own[0][1],F],[C.missing.own[0][1],M]]};
const C538={unionInventoryTP:F,unionInventoryFN:0,
 unionInventoryFalsePositivesBounds:[Math.max(own.FP,other.FP),M],
 unionInventoryCorrectCountBounds:[F,F+M-Math.max(own.FP,other.FP)],
 guaranteedCorrectCountLossVersusOwn:own.correct[0]-(F+M-Math.max(own.FP,other.FP)),
 knownActualUnionPredictionVector:false};
console.log(JSON.stringify({C535,C536,C537,C538,editionIsKnownLatinControl:true,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
