'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["7a32586b5707f3d5a168ba5ea22a1be48ff2badc24c7fbe399c75bd87ea94e9e","edae19408de181fa988ca64efec6a54730cf151bac721701faca7d9313e5df74","8574330dd40e0c472e9b05e3465ee04a9dd01fb317d2e4682d41ce1bde94a156","83a90e0c953fa3deb24ccf5e1bdb766f60cfac20c160eb854d6ebec179d44a35"];
if(process.argv.length!==6)throw Error('usage: pass C385 and C415 expected/method pairs');
const v=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('old pinned archive differs');return b});
const [a,,b]=v.map((x,i)=>i%2?null:JSON.parse(x.toString('utf8')));
const ans=a.c385.ans;
if(!ans[76].exhaustive||!ans[152].exhaustive||ans[76].fullCompatible!==0||ans[152].fullCompatible!==1)throw Error('prefix uniqueness gate');
const C543={firstCompatiblePrefixWidthBounds:[77,152],literalExactTuplesAtFirstSuccess:1,
 possibleEarlierNoFitsVerifiedAt:76,knownExactFirstSuccessfulWidth:false,prefixHashRuleUsesOnlyReferenceType:true,cutoffOfFirstSuccessIsPostSelection:true};
const {mapsPerBag,symbolClasses,distinctSupportedMaps,distinctBagTuples}=a.c386_387.trainSummary;
const S=b.c415.active,U=b.c415.arms.strict.inactive;
if(S!==11||U!==5||b.c415.arms.bang.inactive!==U||symbolClasses!==8)throw Error('anonymous active symbol inventory gate');
const fac=n=>n<2?1:n*fac(n-1);
function partitions(n,g,max=n){
 if(!g)return n===0?[[]]:[];
 if(n<g)return [];
 return Array.from({length:Math.min(max,n-g+1)},(_,i)=>i+1).flatMap(j=>partitions(n-j,g-1,j).map(v=>[j,...v]));
}
const shape=partitions(S,symbolClasses).filter(z=>z.reduce((t,j)=>t*fac(j),1)===Number(mapsPerBag));
if(shape.length!==1)throw Error('unexpected multiplicity profile');
const C544={conditionalSameFourEntries:true,active:S,signatureClasses:symbolClasses,classSizes:shape[0],
 activeMapsPerBag:+mapsPerBag,fullPoolDistinctBags:distinctBagTuples,fullPoolDistinctActiveMaps:Number(distinctSupportedMaps),
 fixedTargetImageSize:S,individualActiveAssignmentsForEliminatingWithinBagAmbiguity:S-symbolClasses};
function falling(n,k){let r=1;for(let j=0;j<k;j++)r*=n-j;return r}
const C545=[26,24].map(L=>({allowedTargetAlphabetSize:L,targetLettersOutsideActiveImage:L-S,
 withNoFixedInactiveMappings:Number(mapsPerBag)*falling(L-S,U),
 withFourCorrectInactiveMappings:Number(mapsPerBag)*falling(L-S-4,U-4),
 withAllFiveCorrectInactiveMappings:Number(mapsPerBag)}));
const C546={anyFixedInactiveMappingsLeaveEitherAllOrNonePerTargetBag:true,
 canPruneBetweenBagsWithoutDistinguishingWithinBag:true,
 minimumIndividualKnownAssignmentsGivenAConfirmedBagTuple:S-symbolClasses+U,
 appliesOnlyToIndividualAssignmentsNotMixedFamilyAnswerBags:true,
 authenticBagOrCharacterValuesObtained:false};
console.log(JSON.stringify({C543,C544,C545,C546,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
