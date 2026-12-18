'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
if(process.argv.length!==3)throw Error('pass pinned aggregate only');
const b=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(b).digest('hex')!=='47975839009d528db593287019c1c2a7011d0693734b7a069d0635fc4f1a9382')throw Error('wrong archive input');
function run(prev){
const origin=prev.C723;
if(origin.possibleLongestParsedEligibleRunInEitherVersion.join()!=='10,11'||!origin.eachHistoricalVersionHasTwoEligibleTenWordWindowsInOneSameNumberedRow||!origin.firstTenWordWindowEqualityNotDetermined||!origin.ifFirstWindowsDifferBothWindowListsHaveSameTypesInReverseOrder)throw Error('prior scope');
const max=1<<11, windowMask=(1<<10)-1;
let supported=0,firstWordEqualN=0,lastWordEqualN=0,firstSequencesDiffer=0,fullEqualN=0,fullButFirstTenAndDifferentTail=0;
for(let h=0;h<max;h++)for(let v=0;v<max;v++){
 const ha=h&windowMask,hb=h>>1,va=v&windowMask,vb=v>>1;
 if((ha!==va&&ha!==vb)||(va!==ha&&va!==hb))continue;
 supported++;
 const firstWordEqual=(h&1)===(v&1),lastWordEqual=(h>>10)===(v>>10);
 const firstSequenceEqual=ha===va,wholeEqual=h===v;
 if(firstWordEqual!==firstSequenceEqual||lastWordEqual!==wholeEqual)throw Error('anonymized boundary equivalence');
 if(firstWordEqual)firstWordEqualN++;
 if(lastWordEqual)lastWordEqualN++;
 if(!firstSequenceEqual)firstSequencesDiffer++;
 if(wholeEqual)fullEqualN++;
 if(firstSequenceEqual&&!wholeEqual)fullButFirstTenAndDifferentTail++;
}
const results={supported,firstWordEqualN,lastWordEqualN,firstSequencesDiffer,fullEqualN,fullButFirstTenAndDifferentTail};
if(supported!==4098||firstSequencesDiffer!==2||lastWordEqualN!==2048||fullEqualN!==2048)throw Error('wrong small audit');
const rows=[];
for(const h of ['one-11','two-10','unavailable'])for(const v of ['one-11','two-10','unavailable'])for(const last of ['equal','different','unavailable']){
 const status=(h==='two-10'||v==='two-10')?'no eligible eleven-word pair':h!=='one-11'||v!=='one-11'?'unobserved':last==='equal'?'literal eleven-word pair confirmed':last==='different'?'literal eleven-word pair rejected':'unobserved';
 rows.push({firstRunState:h,secondRunState:v,terminalComparison:last,logicalOutcome:status});
}
return {C734:{exactElevenWordLiteralMatchAfterBothParsedElevenRunsIndependentlyEstablished:'equivalent to equality of the two final words',firstTenWordLiteralEqualityUnderSameCondition:'equivalent to equality of the two starting words',arbitraryTokenAlphabetSupportedByOverlappingWindowProof:true,artificialBinaryCompleteEnumeration:results,actualTerminalEqualityUnknown:true},
C735:{runStructureAndTerminalStateDecisionGrid:rows,exhaustiveAtThisNumberOnlyUnderOriginalAdmissibility:true,noneAreActualAdjudications:true},independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(JSON.parse(b.toString('utf8')))));
