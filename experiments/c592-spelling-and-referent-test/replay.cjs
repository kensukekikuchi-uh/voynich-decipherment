'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["31266ac4a4cf40fb66cd6b0d89038ae9ae4d543cba6926ddd6be6db55d2d7057","e6f070a495c9572878dd556d06559a20a753fc6eb21c461fc3416fe1d3b91b0f"];
if(process.argv.length!==4)throw Error('pass the older C285–288 aggregate and audit report');
const inp=process.argv.slice(2).map((p,j)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[j])throw Error('old archive drift');return b.toString('utf8')});
const old=JSON.parse(inp[0]);
const a=old.located;
if(String(a.H)!=='1,0'||String(a.U)!=='1,0'||String(a.V)!=='1,1'||
 old.targetVariantForms!==2||old.differentByOneAtEnd!==2||String(old.vBaseRate.fiveLetterOther)!=='8,8')
 throw Error('different archived conditional contrast');
const C592={historicalRecordedForms:old.targetVariantForms,terminalDifferencesFromFrozenVariant:old.differentByOneAtEnd,
 commonLeadingPositionsInCompleteRecordedForms:4,
 conditioningOnComparableIndependentlyReadTerminalPosition:true,
 candidateTruthNotAssumedToBeWithinRecordedForms:true,cases:[]};
const forms=['H/U-side','V-side'];
for(const tail of [...forms,'different-known-terminal','unavailable']){
 for(const rest of ['same-length-and-shared-leading-part-matches','remaining-part-or-length-contradicts','unavailable']){
  const v=forms.filter(f=>rest!=='remaining-part-or-length-contradicts'&&(tail==='unavailable'||tail===f));
  C592.cases.push({tail,rest,notRuledOut:v,candidateVerified:rest==='same-length-and-shared-leading-part-matches'&&tail!=='unavailable'&&v.length===1?v[0]:null});
 }
}
const gap='unknown-or-unavailable', C593={status:'unscored',verifiedIndependentEligibleRolePairs:0,
 numberOfDistinctControlOccurrencesForOnePairedContrast:2,
 exactMatchFlagPerEligibleControl:['same-labeled-group','same-labeled-parent'],
 outcomes:[],disagreementWithStrictStableModelNotClaimAboutSpecificLanguage:true};
const strict=[['group-only',[1,0]],['parent-only',[0,1]]];
for(const x of [0,1,gap])for(const y of [0,1,gap]){
 const flags=[x,y];
 C593.outcomes.push({observed:flags,compatibleStrictModels:strict.filter(([,pred])=>flags.every((v,i)=>v===gap||v===pred[i])).map(([k])=>k),
  completeTwoSidedAdjudication:!flags.includes(gap)});
}
console.log(JSON.stringify({C592,C593,sourceSpellingDisplayed:false,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
