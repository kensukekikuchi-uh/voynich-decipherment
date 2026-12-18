'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const pins=["593b81da53bdce62ee531032e4e15191811088a8dda0dafadea88c9cf611687b","1f20fe035dac76ac3e97f0f706fabd1ad8acd5e1220e5a36d7b1af647376bb89"];
if(process.argv.length!==4)throw Error('pass C368–370 archived result and method');
const x=process.argv.slice(2).map((q,i)=>{const b=fs.readFileSync(q);if(sha(b)!==pins[i])throw Error('archive drift');return b.toString('utf8')});
const z=JSON.parse(x[0]), tag=z.c369, t=z.c370, modes=['H','V'];
const allHist=tag.classSupportHistogram;
if(z.c368.totalTypedLoci!==30||allHist[0]['4']!==16||allHist[0]['3']!==1||
  allHist[2]['4']!==13||Object.keys(allHist[1]).length)throw Error('different tagged archive');
const C629={numberedTagPositions:30,sameFragmentHasRecordedLettersAfterTag:17,
 noFurtherRecordedTextInNumberedRecordAfterTag:13,nextOwnedFragmentOnly:0,
 laterTextLostIfEveryTagTerminatesRecordedFragmentAtNumberedPositions:17,
 physicalLineOrWordBoundaryNotEstablished:true};
const C630={};
for(const ed of modes){
 const g=tag.byWitness[ed], r=t.witnesses[ed], n=r.exposure['2'][0];
 if(String(g.events)!=='17,0,13'||String(g.distinct)!=='17,0,13'||
   String(Object.keys(r.exposure))!=='2'||r.stats[4]!==0||
   n>g.events[0]||n!==r.exposure['2'][1])throw Error('changed crossing eligibility');
 C630[ed]={sameInternalTagNumberedPositions:g.events[0],eligibleCrossingOccurrences:n,eligibleConcatenationOccurrencesAtFixedOuterBounds:n};
}
const h=C630.H.eligibleCrossingOccurrences, v=C630.V.eligibleCrossingOccurrences;
if(h!==17||v!==16||t.shared[3]!==1||t.shared[4]!==0)throw Error('different shared test opportunities');
C630.shared={sameNumberWithEligibleTwoWordCrossingInBoth:16,HOnlyEligibleCrossingNumbers:1,
 VOnlyEligibleCrossingNumbers:0,differentCleanPhrasesAtTheSharedNumbersNotEstablished:true,
 lowerBoundSameJoinedSpellingAtACorrespondingNumber:1};
const C631={oldSameLengthPredesignatedQueryComparisonsAlsoFailAfterRemovingOneInternalCut:{
 H:t.witnesses.H.stats[3],V:t.witnesses.V.stats[3],sameSharedQueryAndTuple:t.shared[3]},
 newFlatMatchToSameTwoWordQueryRequiresDifferentOrderedPartLengthsButSameTotalLength:true,
 actualFlatMatchCountKnown:false};
const C632={altSingleWordLabelQueryAgainstMergedCandidate:{status:'unassessed',
 candidateOpportunityCountsByVersion:[h,v], distinctMergedLexicalTypesNotKnown:true},
 comparingSingleWordTargetsIsNotTheEarlierTwoWordTargetTest:true};
console.log(JSON.stringify({C629,C630,C631,C632,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
