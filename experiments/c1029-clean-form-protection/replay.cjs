'use strict';
const input={"c312":{"CH":[3,3,0,0,0,0],"CV":[2,2,0,0,0,0]},"allFittingRunCounts":{"2":22},"contested":2};
const invariant=(ok,name)=>{if(!ok)throw Error(name)};
function drop(w,i){return w.slice(0,i)+w.slice(i+1)}
function partial(w,i){return w.slice(0,i)+'!'+w.slice(i+1)}
function inRun(w,i,j){return [...w.slice(Math.min(i,j),Math.max(i,j)+1)].every(x=>x===w[i])}
function words(n){return n?words(n-1).flatMap(w=>[...'abc'].map(c=>w+c)):['']}
const tests={substitutions:0,historicalInputs:false,mergeTests:0};
for(let n=1;n<=7;n++)for(const w of words(n)){
 for(let i=0;i<n;i++)for(let k=0;k<n;k++)for(const c of 'abc'){
  if(w[k]===c)continue;
  const mutant=w.slice(0,k)+c+w.slice(k+1);
  const observed=[...mutant].some((_,j)=>drop(mutant,j)===drop(w,i));
  invariant(observed===inRun(w,i,k),'one-substitution identity');
  tests.substitutions++;
 }
 for(let i=0;i<n;i++)for(let j=0;j<n;j++){
  const p=partial(w,i),q=partial(w,j);
  const both=p.replace('!',q[i]);
  invariant((p===q)===(i===j),'same offset');
  invariant((both.includes('!')&&i===j)||(both===w&&i!==j),'joint fill');
  invariant((drop(p,i)===drop(q,j))===inRun(w,i,j),'stripped vs aligned equality');
  tests.mergeTests++;
 }
}
const n=input.contested;
invariant(n===2&&input.c312.CH[3]===0&&input.c312.CV[3]===0&&JSON.stringify(input.allFittingRunCounts)==='{"2":22}','archived summary');
function possibleLoss(r){return Array.from({length:r+1},(_,i)=>i)}
const loss=possibleLoss(n);
const out={
 C1029:{contestedCleanCAndFAtBothAnchors:n,CHAndCVFitAnyMask:[input.c312.CH[3],input.c312.CV[3]],allFittingRunCounts:input.allFittingRunCounts,maskFitIsDeletionSubsequenceAtTheseOneMarkAnchors:true},
 C1030:{ifCDiffersFromFByExactlyOneSubstitution:'substituted coordinate outside the union of the F runs containing the H and V fitted slots',runUnionSizeIfSameOrDifferent:[2,4],actualDistanceOrCoordinateKnown:false,syntheticCasesCheckedByReplay:tests.substitutions},
 C1031:{ifSameActualOffset:'same marked pattern; one coordinate unspecified',ifDifferentActualOffsets:'known coordinates jointly determine F under the old fixed alignment',equalityAfterStrippingBangEquivalentToSameFRunNotSameOffset:true,actualOffsetRelationKnown:false,syntheticCasesCheckedByReplay:tests.mergeTests},
 C1032:{overwriteCWithFChangesExactly:n,possibleHistoricalCorrectOldFormsLost:loss,historicalLossScored:false,keepBothCleanAlternativesAvoidsDroppingEitherExistingForm:true},
 C1033:{futureAuditOnlyOnAffectedOldCleanForms:['independently verified correct','independently verified wrong','unresolved'],rejectZeroDamageIfVerifiedCorrectCountPositive:true,certifyZeroDamageInThisFrozenSetOnlyIfAllOverwrittenOldFormsIndependentlyWrong:true,historicalInputsReadAtRuntime:false,independentManuscriptReadingCount:0}
};
process.stdout.write(JSON.stringify(out)+'\n');
