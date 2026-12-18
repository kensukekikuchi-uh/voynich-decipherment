'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["3932231a875995f944d1f7d1fc8eab7522aa7c43acf89ffbffe254e0578d774e","3e01976cc304e703fd81fb23475fa113e8247e5167554c45256dea94a0a275f6"];
if(process.argv.length!==4)throw Error('pass the C605–607 archive result and method');
const old=JSON.parse(process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('prior drift');return b.toString('utf8')})[0]);
const C608=[], C609=[], C610=[];
if(old.C605.length!==6||old.C606.length!==6)throw Error('different ordinal archive dimensions');
function signed(left,right,low){return (right===low?1:0)-(left===low?1:0);}
let lowerSwing=0,candidateSwing=0,possibleLocalStates=0;
for(let L=0;L<3;L++)for(let R=0;R<3;R++)for(let low=0;low<3;low++)for(let n=0;n<3;n++){
 const a=signed(L,R,low), d=(b)=>Math.abs(b-a);
 lowerSwing=Math.max(lowerSwing,d(signed(L,R,n)));
 candidateSwing=Math.max(candidateSwing,d(signed(n,R,low)),d(signed(L,n,low)));
 possibleLocalStates++;
}
if(lowerSwing!==2||candidateSwing!==1)throw Error('different signed outcome rule');
const swing=lowerSwing+2*candidateSwing, touchedGap2=1+2, touchedAll=1+3*2;
for(const [i,c] of old.C605.entries()){
 const all=old.C606[i], key={edition:c.edition,lowerQuireParity:c.lowerQuireParity};
 if(c.edition!==all.edition||c.lowerQuireParity!==all.lowerQuireParity||c.gap!==2||
  c.exactCopyOracleMatchesOutOfEligible[1]-c.exactCopyOracleMatchesOutOfEligible[0]!==c.slotsMatchingNeither)
   throw Error('different aggregate witness');
 const d=all.differentLowerSlotsWithNoAdmittedExactCopyAtLeast;
 C608.push({...key,minimumFractionOfTargetSlotsNeedingAChangeUnderUniversalAdmittedCopyModel:
    [d,all.differentEligibleLowerSlotsAtLeast],observedLiteralCopyModelOnly:true,
    oneGlobalRuleMayModifyManyOccurrences:true});
 C609.push({...key,gap2FixedAlternatives:{oneTokenRevisionCanAffectAtMost:touchedGap2,
   distinctTokenRevisionsNeededToMakeEveryAdmittedLowerSlotMatchAtLeast:Math.ceil(c.slotsMatchingNeither/touchedGap2)},
  gaps1Through3FixedAlternatives:{oneTokenRevisionCanAffectAtMost:touchedAll,
   distinctTokenRevisionsNeededToMakeEveryAdmittedLowerSlotMatchAtLeast:Math.ceil(d/touchedAll)}});
 C610.push({...key,gap2InitialSignedMargin:c.rightMinusLeft,
  maxMarginChangeFromOneFixedAddressTokenRevision:swing,
  distinctRevisionsToRemoveStrictRightOrdinalCountAdvantageAtLeast:Math.ceil(c.rightMinusLeft/swing)});
}
console.log(JSON.stringify({C608,C609,C610,possibleLocalStates,heldCandidateAddresses:true,actualTokenRevisionApplied:false,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
