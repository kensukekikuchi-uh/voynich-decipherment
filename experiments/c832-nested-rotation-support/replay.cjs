'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
function pinned(file,sha){
 const b=fs.readFileSync(file);
 if(crypto.createHash('sha256').update(b).digest('hex')!==sha)throw Error('predecessor SHA mismatch');
 return String(b);
}
if(process.argv.length!==4)throw Error('use prior anonymous output and method replay');
const old=JSON.parse(pinned(process.argv[2],'b8b0775e51a37b072b22ccf45c2f7d1fda4726f2778a9a7a98d19843a206f439'));
pinned(process.argv[3],'23eb10adfdb09552c08ac1d4c05167503068fb8ffb351a6a2657af5486f4e60c');
if(old.c323.floors['1'].sitting!==1||old.c323.floors['5'].sitting!==1||
 old.c324['1'].nonzero!==6||old.c324['5'].nonzero!==5||old.c324['5'].actual!==5||
 old.c325.by.H[0]!==1||old.c325.by.V[0]!==2)throw Error('rotations and long-Y gate');
const N=old.c324['1'],T=old.c324['5'],a=BigInt(N.numerator),b=BigInt(N.denominator),c=BigInt(T.numerator),d=BigInt(T.denominator);
const gcd=(a,b)=>b?gcd(b,a%b):a;
const num=a*d-b*c,den=b*d,g=gcd(num,den);
if(num/g!==9n||den/g!==1280n)throw Error('one omitted positive summand');
const cap=Number(den/num),minIfSix=3*3*2**4;
if(cap>=minIfSix)throw Error('support bound');
const C832={sittingCandidateHeldFixedByNestedTrainingFloors:true,positivePairCountsInOldArtificialRotations:[6,5],
 probabilityOfSoleOmittedPositiveStandingAndSittingPair:[Number(num/g),Number(den/g)],
 upperBoundOnProductOfLengthsOfDistinctHeldWordTypesContainingSittingCandidate:cap,
 observedDistinctTypesLengthAtLeastThreeEndingInSittingGlyphInEachWitness:[1,2],
 lowerProductIfSixNonSingletonTypes:minIfSix,
 upperBoundOnDistinctWordTypesOfLengthAtLeastTwoContainingSittingCandidate:5,
 upperBoundIncludingOptionalOneLetterSittingGlyphType:6,
 glyphIdentityAndActualWordLengthsNotRead:true};
const W=[];
function gen(xs,prod,long,last){
 if(xs.length===5){if(long>=2&&long<=3)W.push({sortedLengths:xs,product:prod,nTypesAtLeastThree:long,
    commonLongYTypeBetweenWitnesses:long===2?'one':'none'});return;}
 for(let L=last;prod*L**(5-xs.length)<=cap;L++){
   if(L>=3&&long===3)continue;
   gen([...xs,L],prod*L,long+(L>=3),L);
 }
}
gen([],1,0,2);
if(W.length!==5||W.map(x=>x.product).sort((a,b)=>a-b).join(',')!=='72,96,108,120,128')throw Error('length possibilities');
const C834={conditionalOnActuallyHavingFiveNonSingletonTypes:true,possibleLengthMultisets:W,
 actualLengthMultisetIsNotDeterminedByTheArchive:true,
 omittedCandidateHasAtLeastOneRelevantNonYWordTypeBecauseItsConditionalRotationalPassProbabilityIsStrictlyLessThanOne:true,
 noCalibratedPValueOrSoundMeaningFromThisDeduction:true,originalSourcesRead:false,independentlyVerifiedManuscriptReadings:0};
function admissibleAsProductWithTwoFactorsAtLeastThree(m){
 for(let i=3;i*i<=m;i++)if(m%i===0&&m/i>=3)return true;
 return false;
}
let cap2=cap;while(!admissibleAsProductWithTwoFactorsAtLeastThree(cap2))cap2--;
if(cap2!==141)throw Error('stronger product bound');
const numB=9n*(BigInt(cap2)*c)**5n,denB=1280n*(5n*d)**5n,gg=gcd(numB,denB),scale=1000000n;
const C835={upperBoundOnYLengthProductRequiringTwoLengthsAtLeastThree:cap2,
 exactUpperBoundOnSixJointPassesInOldArtificialRotationModel:[String(numB/gg),String(denB/gg)],
 decimalUpperBoundRoundedUp:Number((numB*scale+denB-1n)/denB)/Number(scale),
 method:'shared Y conditioning, disjoint terminal choices per type, arithmetic-geometric mean',
 notAStatisticallyCalibratedPValueForLanguageOrMeaning:true};
for(const o of [{C832},{C834},{C835}])console.log(JSON.stringify(o));

