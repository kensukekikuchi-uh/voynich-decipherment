'use strict';
const classTotals={"B":19,"C":2,"H":127,"P":16,"S":24,"T":6};
const si=['B','C','H','P','S','T'];
function* Tcounts(maxn=classTotals.T){
 for(let b=1;b<=maxn;b++)for(let c=1;c<=maxn;c++)for(let a=1;a<=maxn;a++)for(let h=1;h<=maxn;h++)if(b+c+a+h<=maxn)yield [b,c,a,h];
}
const e=(b,c,p,a,h)=>[['B','T',b],['C','T',c],['H','P',p],['H','T',a],['H','T',h]];
function cut(uv,edges){
 const [u,v]=uv,it=si.indexOf(u),iv=si.indexOf(v);
 let least=Infinity;
 for(let m=0;m<1<<si.length;m++){
  if(((m>>it)&1)===((m>>iv)&1))continue;
  const w=edges.reduce((s,[i,j,n])=>s+n*Number(((m>>si.indexOf(i))&1)!==((m>>si.indexOf(j))&1)),0);
  least=Math.min(least,w);
 }
 return least;
}
let checks=0,bCrossMax=0,cCrossMax=0,bhtObjects=new Set(),possibleStablePairs=new Set();
for(const [bt,ct,a,h] of Tcounts()){
 for(let b=1;b<=bt;b++)for(let c=1;c<=Math.min(ct,classTotals.C);c++)for(let p=1;p<=4;p++)for(let x=1;x<=a;x++)for(let y=1;y<=h;y++){
  const ed=e(b,c,p,x,y);checks++;
  for(let i=0;i<si.length;i++)for(let j=i+1;j<si.length;j++){
   const d=cut([si[i],si[j]],ed);
   if(d>=3)possibleStablePairs.add(si[i]+si[j]);
  }
  const bh=cut(['B','H'],ed),bp=cut(['B','P'],ed),cc=cut(['C','T'],ed);
  if(bh!==Math.min(b,x+y)||bp!==Math.min(b,x+y,p)||cc!==c)throw Error('cut inconsistency');
  bCrossMax=Math.max(bCrossMax,bh,bp);
  cCrossMax=Math.max(cCrossMax,cc);
  const B=cut(['B','T'],ed)>=3,H=cut(['H','T'],ed)>=3;
  bhtObjects.add(Number(B)+':'+Number(H));
 }
}
const minT=(needC)=>{let n=0;for(;;n++){const x=[...Tcounts(n)].some(([b,c,a,h])=>b>=3&&c>=(needC?3:1)&&a+h>=3);if(x)return n}};
const out={
 C1107:{fixedTwoClassCellGraph:e(1,1,1,1,1).map(z=>z.slice(0,2)),cellWeights:'minimum scored class group size',contrastDistance:'minimum capacity of a cut separating the two classes',artificialCapacityChecks:checks},
 C1108:{unknownOneFaceFaultDistanceThreshold:3,possibleStableBTAndHTFlags:[...bhtObjects].sort().map(s=>s.split(':').map(Number)),stableBTAndHTSimultaneous:false,classTEligibleUpperBound:classTotals.T},
 C1109:{BToHOrPFaceDistanceUpperBound:bCrossMax,CToConnectedClassesFaceDistanceUpperBound:cCrossMax,SContrastDistance:0,possibleProtectedPairsInSeparateAnonymousAllocations:[...possibleStablePairs].sort()},
 C1110:{fixedGraphOnly:true,minTForSimultaneousBTAndHT:minT(false),atLeastAdditionalTForSimultaneousBTAndHT:minT(false)-classTotals.T,
 minTForAllConnectedClassContrasts:minT(true),atLeastAdditionalTForAllConnectedClassContrasts:minT(true)-classTotals.T,minCForAllConnectedClassContrasts:3,atLeastAdditionalCForAllConnectedClassContrasts:3-classTotals.C},
 C1111:{anySpecificPhysicalFaultOrNoiselessCellEstimated:false,actualScoredGroupSizesKnown:false,independentManuscriptReadings:0,originalInputsRead:false}
};
process.stdout.write(JSON.stringify(out)+'\n');
