'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["3fb00f31f62d4bca857ed33aaa1e5b1d299770ad6e896562a4a7dc3b4d15a492","d82ec110faefc8d1048a4d35678a6cf07cdbb0239e5b2ee5fdadaad2d0dc2cfa","31266ac4a4cf40fb66cd6b0d89038ae9ae4d543cba6926ddd6be6db55d2d7057","82136283995492ed25a53dedc5ada92ef80e09cd123dc4c97c356cecd5920bac","fa0e640ec8b5a29b5f2774a0b4e0a8e0a99af9dead8d18a04fedf9378e81f4b5","67e75b20281c980fcd162d713fdb242a635d14b896c856c655ad665ed8a09c8c"];
if(process.argv.length!==8)throw Error('pass frozen C501–506 and C285–288 outputs/methods, then C319–321 output and C295–297 method report');
const inps=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(sha(b)!==pins[i])throw Error('prior canonical witness drift');return b.toString('utf8')});
const notes=JSON.parse(inps[0]), main=notes.C501, subj=JSON.parse(inps[2]), mark=JSON.parse(inps[4]);
const [p1,p2,p3]=['f68r1','f68r2','f68r3'].map(k=>main.panels[k]), ord=notes.C506.pairOrder, Vwise=notes.C506.disagreementVectors;
const witness=['H','R','U','V'];
if(String(ord)!=='HU,HV,UV'||main.counts.sites!==63||p1.difference!==10||p2.difference!==30||p3.difference!==9||
  String(p1.siteOccupancyByAdmittedWitnessCount)!=='1,3,1,24,0'||
  String(p2.siteOccupancyByAdmittedWitnessCount)!=='0,6,0,0,18'||
  String(p3.siteOccupancyByAdmittedWitnessCount)!=='1,2,1,6,0')
 throw Error('frozen panel test differs');
const a=subj.located;
if(String(a.H)!=='1,0'||String(a.U)!=='1,0'||String(a.V)!=='1,1'||
 !mark.c321['U>R']||mark.c321['U>R'][0]!==1)throw Error('different separate target rule');
const fault=Vwise.flatMap(v=>witness.filter(bad=>ord.every((p,i)=>p.includes(bad)||v[i]===0))
  .map(w=>[w,v]));
const compatible=[...new Set(fault.map(([w])=>w))];
if(String([...compatible].sort())!=='H,V')throw Error('single-exception vote gate differs');
const C611={individualStarNumberedPositions:main.counts.sites,
 comparable:main.counts.comparable,allowExactlyOneGlobalWitnessToBeAnException:true,
 notEvidenceOfIndividualTruth:true,compatibleExcludedWitnessChoicesInAnonymousTables:[...compatible].sort(),
 allowedR3DisagreementProfilesUnderEachOneWitnessException:fault.sort((a,b)=>a[0].localeCompare(b[0]))};
if(p1.difference%2!==0||p2.difference%3!==0||p3.difference%2!==1)throw Error('wrong one-witness counts');
const trig=p1.difference/2, quad=p2.difference/3,r3tri=(p3.difference-1)/2;
const C612={requiredIndividualStarDisagreementSitesByPanel:[trig,quad,r3tri+1],
 requiredIndividualStarDisagreementSites:trig+quad+r3tri+1,
 requiredSitesWithoutMajority:1,requiredSitesWithSameMajorityUnderAnySingleVersionDeletion:24-trig+18+6-r3tri,
 afterSeparatelyAddingKnownNearbyGroupLabelCompatibleExceptionalWitnesses:compatible.filter(a=>a==='V'),
 curveLabelNotIncluded:true,bothExceptionalWitnessChoicesCanFitSameObservedDisagreementTable:false};
const C613=[];
for(const bad of witness){
 const i=ord.findIndex(x=>!x.includes(bad));
 const r1=bad==='R'?[p1.difference,p1.difference]:[0,Math.floor(p1.difference/2)];
 const r2=[0,Math.floor(p2.difference*2/3)];
 const r3=bad==='R'?[p3.difference,p3.difference]:notes.C506.disagreementCountBounds[i];
 C613.push({removeWitness:bad,
  remainingUnequalPairCountBoundsByPanel:[r1,r2,r3],
  remainingUnequalPairCountBounds:[0,1].map(i=>r1[i]+r2[i]+r3[i])});
}
const C614={panel:'f68r2',qualifyingSitesWithAllFour:18,
 RUUnequalCountBoundsFromGlobalMarginals:[0,Math.floor(p2.difference/3)],
 anyOneRUDisagreementAtSameOriginallyEligibleSiteWouldRefuteBothRemainingIndividualStarExceptions:true,
 r3MultiwordComparisonSitesMustBeDisagreeingTriplesWithMultiwordInExceptionalWitnessUnderThisModel:2,
 includingGroupForcesThatMultiwordWitnessToBeV:true,
 noNewAdjudication:true,previousMarkedWitnessPairComparisonIsNotEvidenceOfSuchACleanComparison:true};
console.log(JSON.stringify({C611,C612,C613,C614,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
