'use strict';
const anonymousFrozen=[{"edition":"ZL","large":[{"sourceWords":1,"targetWords":77,"sharedTypes":0,"sourceHits":0},{"sourceWords":1,"targetWords":71,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":75,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":65,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":48,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":63,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":82,"sharedTypes":0,"sourceHits":0},{"sourceWords":16,"targetWords":52,"sharedTypes":0,"sourceHits":0},{"sourceWords":7,"targetWords":68,"sharedTypes":0,"sourceHits":0}],"direct":[{"sourcePure":true,"bodyWords":50,"exactOccurrences":0},{"sourcePure":true,"bodyWords":50,"exactOccurrences":0}]},{"edition":"IT","large":[{"sourceWords":1,"targetWords":88,"sharedTypes":0,"sourceHits":0},{"sourceWords":1,"targetWords":90,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":85,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":85,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":56,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":71,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":106,"sharedTypes":0,"sourceHits":0},{"sourceWords":16,"targetWords":62,"sharedTypes":0,"sourceHits":0},{"sourceWords":8,"targetWords":76,"sharedTypes":0,"sourceHits":0}],"direct":[{"sourcePure":true,"bodyWords":61,"exactOccurrences":0},{"sourcePure":true,"bodyWords":61,"exactOccurrences":0}]},{"edition":"RF","large":[{"sourceWords":1,"targetWords":87,"sharedTypes":0,"sourceHits":0},{"sourceWords":1,"targetWords":84,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":84,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":83,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":57,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":68,"sharedTypes":0,"sourceHits":0},{"sourceWords":2,"targetWords":99,"sharedTypes":0,"sourceHits":0},{"sourceWords":17,"targetWords":61,"sharedTypes":0,"sourceHits":0},{"sourceWords":8,"targetWords":76,"sharedTypes":0,"sourceHits":0}],"direct":[{"sourcePure":true,"bodyWords":52,"exactOccurrences":0},{"sourcePure":true,"bodyWords":52,"exactOccurrences":0}]}];
const broadDegreeByPanel=[2,5,1,1];
const edges=[];
for (const [i,deg] of broadDegreeByPanel.entries()) for(let j=0;j<deg;j++) edges.push({sourceGroup:'A',sourcePanel:'A'+i,target:'B'+edges.length,kind:'broad'});
edges.push({sourceGroup:'C',sourcePanel:'C0',target:'E',kind:'direct'},{sourceGroup:'D',sourcePanel:'D0',target:'E',kind:'direct'});
const MIN=(n)=>Array(n).fill(Infinity);
function audit(src,side){
  const S=[...new Set(edges.map(e=>e[src]))],T=[...new Set(edges.map(e=>e.target))],V=[...S,...T];
  const n=edges.length;
  const use=side==='source'?S:side==='target'?T:V;
  const best=MIN(use.length+1), minimizeBoth=[Infinity,Infinity];
  let cover=Infinity,ways=0;
  for(let b=0;b<2**use.length;b++){
    const kept=new Set(use.filter((_,i)=>b&(1<<i)));
    const k=kept.size;
    let fails=edges.filter(e=>!(kept.has(e[src])||kept.has(e.target)));
    best[k]=Math.min(best[k],fails.length);
    if(!fails.length&&k<cover){cover=k;ways=0}
    if(!fails.length&&k===cover)ways++;
    if(fails.filter(e=>e.kind==='broad').length<=1&&fails.filter(e=>e.kind==='direct').length<=1)minimizeBoth[0]=Math.min(minimizeBoth[0],k);
    if(fails.filter(e=>e.kind==='broad').length===0&&fails.filter(e=>e.kind==='direct').length===0)minimizeBoth[1]=Math.min(minimizeBoth[1],k);
  }
  for(let k=1;k<=use.length;k++)best[k]=Math.min(best[k],best[k-1]);
  return {cover,ways,uncoveredByAtMostBudget:best.slice(0,cover+1),budgetForAtMostOneUncoveredPerStratum:minimizeBoth[0]};
}
function components(src){
  const g=new Map();
  const ins=(a,b)=>{if(!g.has(a))g.set(a,new Set());g.get(a).add(b)};
  for(const e of edges){const s='s'+e[src],t='t'+e.target;ins(s,t);ins(t,s)}
  const seen=new Set();const out=[];
  for(const k of g.keys()){
    if(seen.has(k))continue;
    const todo=[k];let sg=0,tg=0;
    while(todo.length){const v=todo.pop();if(seen.has(v))continue;seen.add(v);if(v[0]==='s')sg++;else tg++;todo.push(...g.get(v))}
    out.push([sg,tg]);
  }
  return out;
}
const ok=anonymousFrozen.every(r=>r.large.length===9&&r.direct.length===2&&r.large.every(x=>x.sourceWords>0&&x.targetWords>0&&x.sharedTypes===0&&x.sourceHits===0)&&r.direct.every(x=>x.sourcePure&&x.bodyWords>0&&x.exactOccurrences===0));
if(!ok)throw Error('eligibility or zero evidence differs');
const group=audit('sourceGroup','either'),panel=audit('sourcePanel','either');
const output={
 C1034:{historicalMargins:anonymousFrozen,rawFailuresPerEdition:{broad:9,direct:2},broadPanelDegrees:broadDegreeByPanel,sourceLociPerBroadPanel:[1,2,19,8],directLabelsOnTwoOtherSourceGroups:true,sharedDirectTargetGroup:true,targetTextReusedInTwoDirectTests:true,editionsAreNotIndependentSamples:true},
 C1035:{registeredLeafGroupComponentsSourceTarget:components('sourceGroup'),minimumExemptGroups:group.cover,minimumSets:group.ways,uncoveredFailuresByBudget:group.uncoveredByAtMostBudget,minBudgetToKeepAtMostOneUncoveredInEachStratum:group.budgetForAtMostOneUncoveredPerStratum},
 C1036:{registeredPanelComponentsSourceTarget:components('sourcePanel'),minimumExemptPanels:panel.cover,minimumSets:panel.ways,uncoveredFailuresByBudget:panel.uncoveredByAtMostBudget,minBudgetToKeepAtMostOneUncoveredInEachStratum:panel.budgetForAtMostOneUncoveredPerStratum},
 C1037:{oneSidedMinimumExemptions:{leafSource:audit('sourceGroup','source').cover,leafTarget:audit('sourceGroup','target').cover,panelSource:audit('sourcePanel','source').cover,panelTarget:audit('sourcePanel','target').cover},aBudgetDoesNotSpecifyCorrectingEdits:true},
 C1038:{strataKeptSeparate:true,countsAreNotIndependentTrials:true,candidateLabelsEqualToEachOtherKnown:false,anySemanticReferentDecided:false,validityOfPhysicalRegistrationVerified:false,rawSourcesRead:false}
};
process.stdout.write(JSON.stringify(output)+'\n');
