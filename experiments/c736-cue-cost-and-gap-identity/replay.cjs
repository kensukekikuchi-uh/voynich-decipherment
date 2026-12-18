'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["5433cc5813243235b921e23b167a87fb8384ec06fc64e9c5d9265e8ae87c29b1","f7710f4277f19df3605c5af07ec30589b36a2db1253fcb9ba288c1d104c0cf55","082ba5395b6c1f72edba52464b7ce6468b74a801e4a9fb35b83b007023c17b6a"];
if(process.argv.length!==5)throw Error('pass three pinned aggregate or method results');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');const t=b.toString('utf8');return i===1?t:JSON.parse(t);});
function run(old,method,prev){
const A=old.c433, PANELS=['f68r1','f68r2'], MODES=['strict','bang'], B=['B1','B2'], all=['A1','A2','B1','B2'];
const sum=a=>a.reduce((p,q)=>p+q,0);
function gcd(x,y){return y?gcd(y,x%y):x;}
function frac(n,d){if(!d)return n>0?'unbounded':null;const g=gcd(n,d);return [n/g,d/g];}
const lt=(x,y)=>x==='unbounded'?false:y==='unbounded'?true:x[0]*y[1]<y[0]*x[1];
function costs(C){
 const [tp,fp,fn,tn]=C, positives=tp+fn,neg=fp+tn;
 const lower=tp>0?frac(fp,tp):null,upper=frac(tn,fn);
 return {table:C,equalCostErrors:fp+fn,allNegativeEqualCostErrors:positives,allPositiveEqualCostErrors:neg,
 strictlyBetterThanBothConstantRules:lower&&upper&&lt(lower,upper)?[lower,upper]:null};
}
function intersect(v){
 if(v.some(x=>!x))return null;
 const low=v.map(x=>x[0]).reduce((a,b)=>lt(a,b)?b:a), high=v.map(x=>x[1]).reduce((a,b)=>lt(b,a)?b:a);
 return lt(low,high)?[low,high]:null;
}
const res=[];
const codeChecks=["const rows=[...R.H.keys()].filter(n=>R.F.has(n)),seen=new Set(exclude)","for(const bang of [false,true])","if(a===null||a!==b||a.length<4||seen.has(a))","const E=[...new Set([...T.strict[0],...T.bang[0],...S.flat()])]","look=k+1<stream.length"];
if(codeChecks.some(q=>!method.includes(q)))throw Error('old nested admissions not pinned');
for(const p of PANELS){
 const O=A[p].arms;
 if(JSON.stringify(O.strict)!==JSON.stringify(O.bang))throw Error('changed old aggregate');
 const H=O.strict, ps=prev.C717.boundary.find(x=>x.panel===p&&x.mode==='strict');
 const difference=H.B1[0]-H.B2[0],positiveOnly=H.B1[1]-H.B2[1],loss=H.chunks;
 if(sum(H.B1)!==H.internalGaps||sum(H.B2)!==H.internalGaps||difference+positiveOnly!==ps.positionsWhosePredictionsDiffer||positiveOnly!==0||H.A1[0]+H.A1[1]||H.A2[0]+H.A2[1])throw Error('wrong archived cue count');
 const scores=Object.fromEntries(all.map(f=>[f,costs(H[f])]));
 const trimmed=Object.fromEntries(all.map(f=>{const [a,b,c,d]=H[f];if(d<loss)throw Error('missed final gap');return [f,costs([a,b,c,d-loss])];}));
 res.push({panel:p,modes:MODES,alignedWords:H.agreedWords,alignedChunks:H.chunks,allGaps:H.internalGaps,internalCharacters:H.internalGaps+H.chunks,commonCallableGaps:H.internalGaps-loss,editorialCuts:H.editorialCuts,onlyRemovedFromCommonCallableConfusionCells:'true negatives',scores,trimmed});
}
const allPoint=Object.fromEntries(B.map(f=>[f,intersect(res.map(x=>x.scores[f].strictlyBetterThanBothConstantRules))]));
const commonCallable=Object.fromEntries(B.map(f=>[f,intersect(res.map(x=>x.trimmed[f].strictlyBetterThanBothConstantRules))]));
const pooled=Object.fromEntries(B.map(f=>[f,Object.fromEntries(['scores','trimmed'].map(t=>[t,costs([0,1,2,3].map(i=>sum(res.map(v=>v[t][f].table[i]))))]))]));
if(JSON.stringify(allPoint.B1)!=='[[7,1],[53,4]]'||JSON.stringify(commonCallable.B1)!=='[[7,1],[23,2]]')throw Error('ratio scope');
return {C736:{scoresWithSharedEditorialCutsAsReference:res,fnCostRatioInUnitsOfFp:true,positiveCostsOnly:true},C737:{simultaneousStrictAdvantageOverEachConstantRuleInBothPanels:allPoint,endpointsAreTiesNotStrictWins:true},C738:{pooledArithmeticNotADifferentIndependentValidation:pooled},C739:{strictAdmittedWordCellsAreSubsetOfBangModeAndPreserveNormalizedContent:true,equalCountsThereforeSameAdmittedCellSets:true,sameDeterministicEditorialGapDomainsAndCuePredictions:true,sameR1SingleDifferenceGapAcrossModesInEditorialCoordinates:true,actualPhysicalCoordinatesUnknown:true},C740:{ratioIntervalsAfterLimitingToGapsCallableByBothOneAndTwoCharacterCues:commonCallable,twoCharacterNoCallGapsHaveNoObservedCutOrCuePositiveHere:true,actualPhysicallyIndependentJudgments:0},independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(...previous)));
