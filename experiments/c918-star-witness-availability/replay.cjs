'use strict';

const analyze = function () {
  // Anonymous constants transcribed from the three pinned aggregate/README inputs.
  const byPanel = [
    {panel:1, controls:29, jointEligible:4, hist:[3,0,0,1]},
    {panel:2, controls:24, jointEligible:3, hist:[1,1,0,1]},
    {panel:3, controls:10, jointEligible:1, hist:[0,1,0,0]}
  ];
  const original = {perArmEligible:[8,8,8],intersection:8};
  const results = {};
  results.C918 = {otherSiteDenominator:63, perArmEligible:original.perArmEligible, intersection:original.intersection,
    outsideAll:55, eligibleAllAndNoPositive:4, minimumChangedEligibilityCellsByThreshold:[1,2,3]};
  const fronts = [1,2,3].map(k=>({k,oneArmNewlyPass:k===1,oneArmSuppressOldUnanimous:k===3}));
  results.C919 = {thresholds:fronts,
    atUnchangedK1OldSingletonPositivesAlreadyPassing:2};
  results.C920={costBothRivals:[6,4,2],costPerNewlyPassing:[1,2,3],combinedCostsAtR1:[7,6,5],combinedCostsAtR2:[8,8,8]};
  // At any given changed site, iterate the smallest arm sets that can achieve that site's direction.
  const pop=n=>(n&1)+((n>>1)&1)+((n>>2)&1);
  const brute=[1,2,3].map(k=>{
    let best=4,both=4,integrated=4;
    for(let loss=1;loss<8;loss++) for(let gain=1;gain<8;gain++)
      if(pop(loss)===4-k&&pop(gain)===k){
        best=Math.min(best,pop(loss|gain));
        both=Math.min(both,pop(loss&gain));
      }
    for(let loss=1;loss<8;loss++) for(let gain=1;gain<8;gain++)
      if(pop(loss)===4-k&&pop(gain)===k&&pop(loss|gain)===best)
        integrated=Math.min(integrated,pop(loss&gain));
    return {minimumDistinctArms:best,minimumArmsChangingBothDirections:both,
      minimumBothDirectionsAtMinimumDistinctArms:integrated};
  });
  results.C921={thresholds:brute,minimumDistinctAppliedForNewCountAtLeastOne:true};
  // The entire sheet includes one named target and two unanimous controls in different panels.
  // Positions here have no historical coordinates or source pairings.
  const r2 = [{hPositive:3,hEligible:3},{hPositive:1,hEligible:3},{hPositive:0,hEligible:3},
     ...Array.from({length:21},()=>({hPositive:0,hEligible:0}))];
  const remaining = [{hPositive:3,hEligible:3},{hPositive:3,hEligible:3},{hPositive:1,hEligible:3},
    ...Array.from({length:3},()=>({hPositive:0,hEligible:3})),
    ...Array.from({length:34},()=>({hPositive:0,hEligible:0}))];
  const vectorCounts={}, normalizedTopCounts={}, r2RivalNormalizedCounts={}, normalizedROnlyTie= {count:0};
  let configurations=0, k3IdentityStable=0, k2Added=0, k4Unique=0, r2StrictlyAboveTargetRawCount=0;
  let k2AndK4=0, targetAlwaysTopNormalized=0;
  for(let p=0;p<24;p++) for(let i=0;i<24;i++) for(let j=i+1;j<24;j++) {
    if([i,j].includes(p)) continue;
    configurations++;
    const votes=r2.map(({hPositive,hEligible},v)=>[hPositive+Number(v===p),hEligible+Number([p,i,j].includes(v))]);
    const all=[...votes,...remaining.map(({hPositive,hEligible})=>[hPositive,hEligible])];
    const vct=[1,2,3,4].map(k=>all.filter(([yes])=>yes>=k).length);
    const key=vct.join(',');
    vectorCounts[key]=(vectorCounts[key]||0)+1;
    if(all.flatMap(([yes],ix)=>yes>=3?[ix]:[]).join(',')==='0,24,25') k3IdentityStable++;
    if(vct[1]===4) k2Added++;
    if(vct[3]===1) k4Unique++;
    if(vct[1]===4&&vct[3]===1) k2AndK4++;
    if(votes[0][0]>3) r2StrictlyAboveTargetRawCount++;
    if(all.slice(24,26).every(([n,d])=>n===d&&d===3)) targetAlwaysTopNormalized++;
    if(p>=3&&votes[p].join('/')==='1/1') normalizedROnlyTie.count++;
    const top=all.filter(([n,d])=>d>0&&n===d).length;
    normalizedTopCounts[top]=(normalizedTopCounts[top]||0)+1;
    const r2ratio=votes[0].join('/');
    r2RivalNormalizedCounts[r2ratio]=(r2RivalNormalizedCounts[r2ratio]||0)+1;
  }
  const r2R={availableOnOtherPanels:false,availableAtTarget:false,broadAdmitted:20,broadOtherPositions:24,eligibleFive:3,positiveFive:1};
  results.C922={panels:byPanel,r2R,k2CanAddExactlyOneWhen:'R-positive at the old r2 one-positive site',
    k3SameSitesInAll: k3IdentityStable===configurations,k4MayPassOnly:'the old r2 three-positive site',bothK2AdditionAndK4Pass:k2AndK4};
  results.C923={r2RawMayStrictlyOutrankTarget:r2StrictlyAboveTargetRawCount>0,possibleR2Raw:[3,4],targetRaw:3,r1RivalRaw:3,verifiedBetterReading:false};
  results.C924={targetAndR1RivalAlwaysTieAtThreeOfThree:targetAlwaysTopNormalized===configurations,
    r2RivalRatios:Object.keys(r2RivalNormalizedCounts).sort(),ROnlyOneOfOneMayTie:normalizedROnlyTie.count>0};
  results.C925={configurations,thresholdVectors:Object.fromEntries(Object.entries(vectorCounts).sort()),
    k2Added,k3IdentityStable,k4Unique,normalizedTopCounts,r2RivalNormalizedCounts:Object.fromEntries(Object.entries(r2RivalNormalizedCounts).sort()),
    normalizedROnlyTie:normalizedROnlyTie.count,observedJointPlacement:false,probabilityModel:false,
    manuscriptReadings:0,originalDataRead:false};
  if (configurations!==6072||k3IdentityStable!==6072||k2Added!==253||k4Unique!==253||
      vectorCounts['5,3,3,1']!==253||vectorCounts['5,4,3,0']!==253||vectorCounts['6,3,3,0']!==5566) throw new Error('aggregate enumeration disagreement');
  return results;
};
process.stdout.write(JSON.stringify(analyze()) + '\n');
