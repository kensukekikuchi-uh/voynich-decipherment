'use strict';

const analyze = function(){
  // By edition: admissible, single-division pass, multiple-division pass.
  const totals=[[91,4,1],[120,10,0],[118,8,1]];
  const common=90, tripleStrict=4;
  const pairs=[[0,1],[0,2],[1,2]];
  const join=(a)=>a.join(',');
  const set=()=>new Set();
  const strictZL=set(),looseZL=set(),joint=set(),jointCoverage=set();
  const rankByJoin={};
  const sharedPassDistributions=set();
  let sharedSingletonDoubleChoices=0;
  for(let s=0;s<3;s++) for(const d of pairs) {
    const pos=[0,1,2].map(w=>tripleStrict+Number(s===w)+Number(d.includes(w)));
    if(pos[0]>5) continue;
    sharedSingletonDoubleChoices++;
    sharedPassDistributions.add(join(pos));
    const eZ=5-pos[0];
    const rfExtras=[-1,...(s===2?[0]:[]),...(d.includes(2)?[1]:[])];
    // The one additional ZL-eligible site can be seen by neither or exactly one other edition.
    for(const eW of [-1,1,2]) for(const eP of (eW===-1?[0]:[0,1])) for(const rm of rfExtras) {
      // Choose where RF's only multiple-division pass lies: common singleton, common double,
      // the ZL extra site, or the rest of RF's eligible pool.
      for(const extraRMulti of (rm===-1&&eW===2&&eP?[0,1]:[0])) {
        const iEl=totals[1][0]-common-Number(eW===1), rEl=totals[2][0]-common-Number(eW===2);
        const iPos=totals[1][1]-pos[1]-Number(eW===1&&eP);
        const rPos=totals[2][1]+1-pos[2]-Number(eW===2&&eP);
        const rMulti=Number(rm===-1&&!extraRMulti), rSingle=rPos-rMulti;
        if(iPos<0||iPos>iEl||rPos<0||rPos>rEl||rSingle<0) continue;
        const ziN=common+Number(eW===1),zrN=common+Number(eW===2);
        const ziL=tripleStrict+Number(d.includes(0)&&d.includes(1))+Number(eW===1&&eP&&eZ);
        const zrL=tripleStrict+Number(d.includes(0)&&d.includes(2))+Number(eW===2&&eP&&eZ);
        strictZL.add(join([ziN,zrN]));
        looseZL.add(join([ziL,zrL]));
        joint.add(join([ziN,zrN,ziL,zrL]));
        const commonIRMax=tripleStrict+Number(d.includes(1)&&d.includes(2)&&rm!==1);
        for(let t=0;t<=Math.min(iEl,rEl);t++) {
          const size=common+t, upper=commonIRMax+Math.min(t,iPos,rSingle);
          rankByJoin[size]=Math.max(rankByJoin[size]||0,upper);
          for(let m=tripleStrict;m<=upper;m++) jointCoverage.add(join([size,m]));
        }
      }
    }
  }
  const bounds=(arr)=>[Math.min(...arr),Math.max(...arr)];
  const unjoin=s=>s.split(',').map(Number);
  const coverage=[...jointCoverage].map(unjoin);
  const maxima=[90,91,92,93,118].map(n=>[n,rankByJoin[n]]);
  const output={
    C930:{common,strictBothSameFour:true,strictCountByZLPair:[4,4],possibleJointEligibleDenominatorsForZLPairs:[...strictZL].sort().map(unjoin),
     entireOutsideCohortClaimedSameAcrossEditions:false},
    C931:{positivePairCountsInZLPairOrder:[...looseZL].sort().map(unjoin),strictAndCompleteCoverageAreDistinguished:true,
      alternativeCountBeyondFourAtMostOne:true,exactSpellingPlusAnyDivisionPairs:[[4,4],[4,5]],ITRFExactSpellingPlusAnyDivisionEqualsStrict:true,possibleJointDenominatorsAndCompleteCounts:[...joint].sort().map(unjoin)},
    C932:{ITRFJointEligibleBounds:bounds(coverage.map(([n])=>n)),ITRFStrictSameSpellingUniqueBounds:bounds(coverage.map(([,n])=>n)),
       exactSharedNinetyITRFStrictBounds:[4,rankByJoin[90]],ITRFUpperByExtraOpportunityExamples:maxima,
       hypotheticalCommonUniverse121PairAvailabilityBounds:[117,118],hypotheticalUniverseVerified:false},
    C933:{anonymousSingletonDoubleVersionChoices:sharedSingletonDoubleChoices,anonymousDistinctCommonPositiveMarginVectors:sharedPassDistributions.size,jointITRFAvailabilityAndStrictCountPairs:coverage.length,
      confirmedNewReading:false,actualITRFAdditionalIdentitiesKnown:false,originalDataRead:false}
  };
  const exact=Object.keys(rankByJoin).every(n=>rankByJoin[n]===Math.min(8,5+Number(n)-90));
  if(!exact||coverage.length!==139||sharedSingletonDoubleChoices!==7||sharedPassDistributions.size!==5) throw Error('joint envelope mismatch');
  return output;
};
process.stdout.write(JSON.stringify(analyze()) + '\n');
