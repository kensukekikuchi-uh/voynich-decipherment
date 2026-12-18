'use strict';

const analyze = function() {
  const K=5, vals=[0,1,2,3];
  const deficit=(n,q)=>Math.max(0,q-n);
  const join=(a)=>a.join(',');
  const unpack=x=>x.split(',').map(Number);
  const range=(a)=>[Math.min(...a),Math.max(...a)];
  const gen=(kind)=>{
    const rows=new Set();
    const yr=kind==="R"?[...vals]:[1,2,3];
    const ysets=kind==="HV"?yr.flatMap(a=>yr.map(b=>[a,b])):yr.map(a=>[a]);
    for(const ys of ysets) {
      if(kind==="HV" && ys[1]<2) continue; // two Y-ending V types already in C325
      let st=new Set([join([0,ys.reduce((s,n)=>s+deficit(n,1),0),ys.reduce((s,n)=>s+deficit(n,3),0)])]);
      const xsets=kind==="HV"?vals.flatMap(a=>vals.map(b=>[a,b])):vals.map(a=>[a]);
      for(let i=0;i<K;i++){
        const next=new Set();
        for(const old of st){
          const [m,c1,c3]=unpack(old);
          for(const xs of xsets) {
            if(kind==="R"&&ys[0]>0&&xs[0]>0) continue;
            if(kind!=="R"&&ys.every(y=>y>=3)&&xs.every(x=>x>=3)) continue;
            const missing=Number(xs.some(x=>x===0));
            if(kind!=="R"&&m+missing>1)continue;
            const v1=xs.reduce((s,n)=>s+deficit(n,1),c1);
            const v3=xs.reduce((s,n)=>s+deficit(n,3),c3);
            next.add(join([m+missing,v1,v3]));
          }
        }
        st=next;
      }
      for(const z of st){const [m,a,b]=unpack(z);
        rows.add(join([kind==="R"?Number(ys[0]>0):1,a,b]));
      }
    }
    return Array.from(rows,unpack);
  }
  const h=gen("HV"),u=gen("U"),r=gen("R");
  const totals=new Set();
  for(const [,x,y] of h)for(const [,a,b] of u)for(const [,c,d] of r)totals.add(join([x+a+c,y+b+d]));
  const all=Array.from(totals,unpack);
  const score=rows=>({floor1:range(rows.map(a=>a[1])),floor3:range(rows.map(a=>a[2]))});
  return {
    C979:{frozenOrderedPairs:7,distinctStandingRoles:7,sharedSittingRole:1,globalDistinctContradictions:2,remainingWithoutContradiction:5,
      contradictionIdentitiesOrPairwiseIntersectionsKnown:false,
      observedSittingRoleAtForbiddenNonfinalPositionInAdmittedSamples:false},
    C980:{perAdditionalWitnessGroup:{CF:{floor1:[0,0],floor3:[0,0]},HV:score(h),U:score(u),R:score(r)},
      pooledAcrossNeededWitnessGroups:{floor1:range(all.map(a=>a[0])),floor3:range(all.map(a=>a[1]))},
      accountingUnit:"missing distinct-word attestation counted separately for each role and witness"},
    C981:{ifRHasFinalSittingRole:{allSevenStandingRolesUnobservedInR:true,deficitsForFiveLivePairs:score(r.filter(a=>a[0]===1))},
      ifRHasNoFinalSittingRole:{whichStandingRolesAttestedUnknown:true,deficitsForFiveLivePairs:score(r.filter(a=>a[0]===0))},
      actualRBranchKnown:false},
    C982:{numberOfJointAbstractDeficitValuePairs:all.length,actualDeficitsOrPhysicalGlyphsKnown:false},
    C983:{floor1PairsCompletelyObservedOutsideRRange:[3,5],
      floor3PairsCompletelyObservedOutsideR:0,
      floor3CouldBeBlockedByCommonSittingRoleAlone:true,
      fiveCandidateLevelFailuresAreNotNecessarilyFiveDifferentGlyphRoles:true},
    C984:{positionOnlyAndAdmittedEditorialTypes:true,witnessesIndependentlyRepresentingSeparateManuscripts:false,
      actualReadingOrAlternationPredicted:false,originalDataRead:false,manuscriptReadings:0}
  };
};
process.stdout.write(JSON.stringify(analyze()) + '\n');
