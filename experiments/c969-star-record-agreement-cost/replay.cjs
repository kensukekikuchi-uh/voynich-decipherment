'use strict';

const analyze = function () {
  const settings=[
    {panel:"r1",byK:[[2,1],[3,24]],diff:10,multiSites:0,multiPairs:0},
    {panel:"r2",byK:[[4,18]],diff:30,multiSites:0,multiPairs:0},
    {panel:"r3",byK:[[2,1],[3,6]],diff:9,multiSites:2,multiPairs:4}
  ];
  const pair=n=>n*(n-1)/2;
  function shapes(k){
    const out=[];
    function go(left,last,a){
      if(left===0){out.push(a);return;}
      for(let j=Math.min(left,last);j>=1;j--)go(left-j,j,[...a,j]);
    }
    go(k,k,[]);return out;
  }
  const possibleMax=(ss)=>[Math.min(...ss),Math.max(...ss)];
  const panels=settings.map(({panel,byK,diff,multiSites,multiPairs})=>{
    let dp=new Set(["0/0/0/0/0"]);
    for(const [k,times] of byK)for(let t=0;t<times;t++){
      const next=new Set();
      for(const p of shapes(k)) for(let m=0;m<=p.filter(n=>n===1).length;m++){
        const md=pair(k)-pair(k-m), d=pair(k)-p.reduce((x,n)=>x+pair(n),0);
        for(const state of dp) {
          const [dd,ms,mp,c,a]=state.split('/').map(Number);
          const x=dd+d,y=ms+Number(m>0),z=mp+md;
          if(x<=diff&&y<=multiSites&&z<=multiPairs)
            next.add([x,y,z,c+k-p[0],a+Number(p[0]===1)].join('/'));
        }
      }
      dp=next;
    }
    const joint=[...dp].map(x=>x.split('/').map(Number)).filter(([d,s,p])=>d===diff&&s===multiSites&&p===multiPairs).map(row=>row.slice(3));
    const sort=a=>[...new Set(a)].sort((x,y)=>x-y);
    return {panel,comparable:byK.reduce((s,[k,t])=>s+t,0),recordCount:byK.reduce((s,[k,t])=>s+k*t,0),
      attainableFreeChangeCounts:sort(joint.map(([c])=>c)),
      attainableAllDistinctSiteCounts:sort(joint.map(([,a])=>a)),
      jointFreeChangesAndAllDistinctSites:joint.sort(([a,b],[x,y])=>a-x||b-y)};
  });
  // Labeled r3: H, U and V at six sites and H,V at one. Equality vectors drawn over these labels.
  const pos=[];
  for(const groups of [[0,0,0],[0,0,1],[0,1,0],[1,0,0],[0,1,2]]) {
    const singleton=groups.map(g=>groups.filter(x=>x===g).length===1);
    const max=Math.max(...groups.map(g=>groups.filter(y=>y===g).length));
    const d=[Number(groups[0]!==groups[1]),Number(groups[0]!==groups[2]),Number(groups[1]!==groups[2])];
    for(let m=0;m<=singleton.filter(Boolean).length;m++)
      pos.push({d,mp:pair(3)-pair(3-m),ms:Number(m>0),cost:3-max});
  }
  let all=new Set();
  for(const d of [0,1])for(const m of (d?[0,1,2]:[0])){
    all.add([0,d,0,Number(m>0),pair(2)-pair(2-m),d,d].join('/'));
  }
  for(let i=0;i<6;i++){
    const next=new Set();
    for(const state of all) {
      const [hu,hv,uv,ms,mp,c,hvOnly]=state.split('/').map(Number);
      for(const p of pos){
        const du=hu+p.d[0],dv=hv+p.d[1],dw=uv+p.d[2],s=ms+p.ms,m=mp+p.mp;
        if(du+dv+dw<=9&&s<=2&&m<=4)next.add([du,dv,dw,s,m,c+p.cost,hvOnly].join('/'));
      }
    }
    all=next;
  }
  const r3=[...all].map(x=>x.split('/').map(Number)).filter(([a,b,c,s,m])=>a+b+c===9&&s===2&&m===4);
  const r3Vectors=[...new Set(r3.map(a=>a.slice(0,3).join(',')))].sort();
  if(r3Vectors.length!==15) throw Error('old vector set');
  const anchored=r3.map(([hu,hv,uv,ms,mp,free,hvOnly])=>{
    const h=hu+hv, v=hv+uv, u=hu+uv+hvOnly;
    return {h,v,u,moreH:h-free,moreV:v-free,moreU:u-free,free};
  });
  const sums=panels.reduce((acc,p)=>[...new Set(acc.flatMap(a=>p.attainableFreeChangeCounts.map(b=>a+b)))],[0]).sort((a,b)=>a-b);
  return {
    C969:{panels,totalComparableRecords:panels.reduce((x,r)=>x+r.recordCount,0),totalComparablePositions:50,observedDifferingPairCount:49},
    C970:{totalAttainableFreeChanges:sums,wholeRecordReconciliationFractionNumerators:possibleMax(sums),denominator:166,strictPanelOrderInMinimumCostPerComparableRecord:["r1","r2","r3"]},
    C971:{r3ExistingDisagreementVectorCount:r3Vectors.length,
      fixedHWholeRecordChangesRange:possibleMax(anchored.map(x=>x.h)),
      fixedVWholeRecordChangesRange:possibleMax(anchored.map(x=>x.v)),
      fixedUWherePresentAndOptimizeHVOnlyRange:possibleMax(anchored.map(x=>x.u)),
      extraComparedWithFreeConsensus:{H:possibleMax(anchored.map(x=>x.moreH)),V:possibleMax(anchored.map(x=>x.moreV)),U:possibleMax(anchored.map(x=>x.moreU))},
      bestHOrVInEachCompleteAnonymousArrangement:{total:possibleMax(anchored.map(x=>Math.min(x.h,x.v))),excess:possibleMax(anchored.map(x=>Math.min(x.moreH,x.moreV)))},
      bestOfAllThreeInEachCompleteAnonymousArrangement:{total:possibleMax(anchored.map(x=>Math.min(x.h,x.v,x.u))),excess:possibleMax(anchored.map(x=>Math.min(x.moreH,x.moreV,x.moreU)))}},
    C972:{allDistinctSiteCountRanges:panels.map(x=>possibleMax(x.attainableAllDistinctSiteCounts)),
      allDistinctSitesTotalRange:[panels.reduce((s,x)=>s+Math.min(...x.attainableAllDistinctSiteCounts),0),panels.reduce((s,x)=>s+Math.max(...x.attainableAllDistinctSiteCounts),0)],
      deletionOnlyCanKeepAtLeastTwoAtAllSitesInAnyCompatibleCompletion:false},
    C973:{actualChangesOrMisreadingsIdentified:false,realEditBudgetMeasured:false,wholeAdmittedRecordNotSingleGlyph:true,manuscriptReadings:0},
    C974:{forSiteOccupancyTwoOrThreeIdentity:"2 * whole-record cost = differing pairs + indicator(all spellings distinct)",
      additiveOverComparableSitesOnly:true,sourceRecordsRead:false}
  };
};
process.stdout.write(JSON.stringify(analyze()) + '\n');
