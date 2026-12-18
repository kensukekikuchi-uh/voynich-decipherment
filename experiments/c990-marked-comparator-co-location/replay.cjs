'use strict';

const analyze = function () {
  const edges=["V>H","U>H","H>V","H>U","R>H","H>R","V>R","U>R","U>V"];
  const observed=[4,3,1,1,1,1,1,1,1];
  const defs=[{panel:"r1",versions:"HUV",sites:3,pairs:6,hasFit:true},
    {panel:"r2",versions:"HRUV",sites:3,pairs:7,hasFit:true},
    {panel:"r3",versions:"HUV",sites:1,pairs:1,hasFit:false}];
  function patterns(versions) {
    const out=[];
    function walk(i,marked,clean){
      if(i===versions.length){
        if(!marked.length||!clean.length)return;
        const local=[];
        for(const m of marked)for(const c of clean) {
          const id=edges.indexOf(m+">"+c);
          if(id<0)return;
          local.push(id);
        }
        out.push({marked,clean,local,display:marked+">"+clean});return;
      }
      const w=versions[i];
      walk(i+1,marked,clean);walk(i+1,marked+w,clean);walk(i+1,marked,clean+w);
    }
    walk(0,"","");
    return out;
  }
  function aggregates(def) {
    const p=patterns(def.versions), valid=[];
    function walk(min,labels,v,total,hasFit){
      if(labels.length===def.sites){
        if(total===def.pairs&&(!def.hasFit||hasFit))valid.push({labels,arcs:v});
        return;
      }
      for(let i=min;i<p.length;i++){
        const x=p[i],c=total+x.local.length;
        if(c>def.pairs)continue;
        const v2=v.slice();
        for(const a of x.local)v2[a]++;
        if(v2.some((count,j)=>count>observed[j]))continue;
        walk(i,[...labels,x],v2,c,hasFit||x.local.includes(0));
      }
    }
    walk(0,[],observed.map(()=>0),0,false);
    return valid;
  }
  const [a,b,c]=defs.map(aggregates);
  const byPanel=defs.map(()=>new Set()), hits=defs.map(()=>new Set());
  const shapes=defs.map(()=>new Set());
  const r2fitTypes=new Set();
  let combinations=0;
  for(const r1 of a)for(const r2 of b)for(const r3 of c) {
    const all=[r1,r2,r3];
    if(!r1.arcs.every((x,j)=>x+r2.arcs[j]+r3.arcs[j]===observed[j]))continue;
    combinations++;
    for(let panel=0;panel<3;panel++) {
      const labels=all[panel].labels;
      byPanel[panel].add(labels.map(x=>x.display).sort().join('|'));
      shapes[panel].add(labels.map(x=>x.local.length).sort((a,b)=>a-b).join(','));
      if(defs[panel].hasFit) for(const x of labels)if(x.local.includes(0)) {
        hits[panel].add(x.display);
        if(panel===1)r2fitTypes.add(x.marked.length+x.clean.length);
      }
    }
  }
  const out={
    C990:{fixedPositionsCountExcludesGroupAndCurve:63,panelTotals:defs.map(({panel,sites,pairs})=>({panel,sites,pairs})),
      admissibleDirectionCounts:Object.fromEntries(edges.map((e,i)=>[e,observed[i]])),
      oneSlotFitsInPanels:["r1","r2"],theirCommonDirection:"V>H"},
    C991:{r1AllThreeUsableAtEveryMixedSite:true,
      possibleR1FitRoles:[...hits[0]].sort(),r1FitHasAnAdditionalMarkedURecord:true,
      r1UComparedWithHButFailsOwnOneSlotAgreement:true},
    C992:{anonymousPatternMultisetsAcrossPanels:combinations,
      patternCountsAcrossPanels:byPanel.map(s=>s.size),possibleMixedPairCountShapesByPanel:shapes.map(s=>[...s].sort()),
      possibleR2FitRoles:[...hits[1]].sort(),
      possibleR2EligibleCountsAtFit:[...r2fitTypes].sort(),
      possibleR3SinglePairRoles:[...byPanel[2]].sort()},
    C993:{otherCompatibleUnmarkedWitnessAtEitherFit:false,
      coLocatedCleanAtR2FitIfPresentCanOnlyBeR:true,RInSuchCaseWouldNotCorroborateKnownLetters:true,
      findingUsesFixedAdmissionAndNamedWitnessDirection:true},
    C994:{observedInkOrSameMissingPositionConfirmed:false,
      positionsAndWordsRecovered:false,independentManuscriptReadings:0,originalDataRead:false}
  };
  if(combinations<1||hits[0].size!==1||!hits[0].has("UV>H"))throw Error('pattern disagreement');
  return out;
};
const f75 = function(){
  const labels="CFHV",edge=["CF","CH","CV","FH","FV","HV"];
  const residual=[0,1,3,0,2,0,0,2,0,1,1,0]; // a pair gives [equal-length, unequal-length]
  function parts(n){
    const out=[];
    function go(p,m){
      if(p.length===n){out.push(p);return;}
      for(let i=0;i<=m+1;i++)go([...p,i],Math.max(m,i));
    }
    go([0],0);return out;
  }
  const vectors=new Set();
  function patterns(i,M,C){
    if(i===labels.length){
      if(M.length===0||C.length===0)return;
      const ref=[...M,...C].sort();
      for(const z of parts(ref.length)){
        const v=Array(12).fill(0);
        for(const m of M)for(const c of C) {
          const e=edge.indexOf([m,c].sort().join('')), diff=Number(z[ref.indexOf(m)]!==z[ref.indexOf(c)]);
          v[e*2+diff]++;
        }
        if(v.every((x,j)=>x<=residual[j]))vectors.add(v.join(','));
      }
      return;
    }
    const a=labels[i];
    patterns(i+1,M,C);
    patterns(i+1,M+a,C);
    patterns(i+1,M,C+a);
  }
  patterns(0,"","");
  const vv=[...vectors].sort().map(v=>v.split(',').map(Number));
  const extras=[
    {role:"ineligible for mixed comparison",v:Array(12).fill(0)},
    {role:"marked, unequal length against F",v:[0,1,0,0,0,0,0,0,0,0,0,0]},
    {role:"clean, equal length nonfits with H and V",v:[0,0,1,0,1,0,0,0,0,0,0,0]}
  ];
  const possible=[];
  for(let a=0;a<3;a++)for(let b=a;b<3;b++){
    const req=residual.map((x,i)=>x-extras[a].v[i]-extras[b].v[i]);
    if(req.some(x=>x<0))continue;
    const allowed=[];
    for(let i=0;i<vv.length;i++)for(let j=i;j<vv.length;j++)for(let k=j;k<vv.length;k++)
      if(req.every((x,t)=>x===vv[i][t]+vv[j][t]+vv[k][t])&&
         [vv[i],vv[j],vv[k]].filter(v=>v.some((x,j)=>j%2===0&&x>0)).length===1){
        allowed.push([i,j,k].map(z=>vv[z].reduce((s,n)=>s+n,0)).sort((p,q)=>p-q).join(','));
      }
    if(allowed.length)possible.push({roles:[extras[a].role,extras[b].role],
      extraFailedPairsAtFittingSites:extras[a].v.concat(extras[b].v).reduce((s,x)=>s+x,0),
      possiblePairCountShapesAtTheOtherThreeSites:[...new Set(allowed)].sort()});
  }
  return {
    C995:{f75FittingAnchors:8,anchorsWithHAndVMarkedAndFOnlyCompatibleCleanComparator:8,
      anchorsAlsoWithCMarkedAndOneSlotFit:6,thoseSixHaveAllFourWitnessesInTheirMarkedCleanPattern:true,
      conditionalFNotIndependentlyCertified:true},
    C996:{remainingFittingAnchorsWithCCleanAndEqualLength:2,
      cleanCNonfitsAtBoth:true,
      totalEqualLengthAnchors:9,equalLengthAnchorsWithFit:8},
    C997:{possibleCRolesAtTheTwoRemainingAnchors:possible,isolatedResidualPairCountsEqualThenUnequal:residual,
      equalLengthPairsAtTheOneNonfitEqualLengthAnchor:["CH","HV"],
      CAndFDisagreeOutsideEachComparedMarkedRecordSlotAtThoseTwoFittingAnchors:true,
      actualPositionsOrSpellingsNotRead:true},
    C998:{physicalAnchorRecovered:false,physicalGlyphDeciphered:false,originalSourceRead:false}
  };
};
process.stdout.write(JSON.stringify({...analyze(),...f75()}) + '\n');
