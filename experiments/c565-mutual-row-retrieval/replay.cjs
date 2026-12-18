'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
if(process.argv.length!==4)throw Error('usage: pass prior C341–342 expected and method');
const a=fs.readFileSync(process.argv[2]),b=fs.readFileSync(process.argv[3]);
if(sha(a)!=='a2e5b0cc8f9c56cec03b6592fc2f0ccb54b7007cfe5872767c34d25ae2d32f14'||sha(b)!=='16d0feb1d07ee683a81f1d8ebe5bf9abc3be160be058d5c7f5ba0da30a0340d2')throw Error('unexpected predecessor');
const {c341,c342}=JSON.parse(a.toString('utf8')), h2v='H>V',v2h='V>H';
const H=c342[h2v],V=c342[v2h],sum=x=>x.reduce((s,t)=>s+t,0),hit=a=>a[0]+a[1];
if(H.exposure[0]!==H.exposure[1]||H.exposure[1]!==V.exposure[1])throw Error('common ID set gate');
const n=H.exposure[1], oldCounts=[H,V].map(x=>hit(x.E0.exposed)), newCounts=[H,V].map(x=>hit(x.E1.exposed));
const byDirection=oldCounts.map((old,i)=>[old,newCounts[i]-old,n-newCounts[i]]);
const possible=new Map();
function enumerate(i,col,table){
 if(i===3){
  if(col.some(Boolean))return;
  const b=table[0][0],a=table[0][0]+table[0][1]+table[1][0]+table[1][1];
  possible.set([b,a,a-b].join(','),[b,a,a-b]);return;
 }
 const target=byDirection[0][i];
 for(let x=0;x<=Math.min(target,col[0]);x++)for(let y=0;y<=Math.min(target-x,col[1]);y++){
   const z=target-x-y;if(z<=col[2])enumerate(i+1,[col[0]-x,col[1]-y,col[2]-z],[...table,[x,y,z]]);
 }
}
enumerate(0,byDirection[1],[]);
const P=[...possible.values()].sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
const bounds=(i)=>[Math.min(...P.map(x=>x[i])),Math.max(...P.map(x=>x[i]))];
const C565={commonExposedIds:n,countsOldAndOneAllowedSubstitution:[oldCounts,newCounts],
 mutualBeforeAfterIncrementTuples:P,mutualBeforeBounds:bounds(0),mutualAfterBounds:bounds(1),guaranteedIncreaseBounds:bounds(2)};
for(const x of [H,V])for(const k of [0,1]){
 const l=x['E'+k].all,m=x['M'+k].all;
 if(l[4]||m[4]||hit(l)!==hit(m))throw Error('candidate set argument not in force');
}
const noVLength=V.exposure[1]-V.exposure[3];
const C566={VtoHNoCorrespondingWindow:V.exposure[0]-V.exposure[1],VtoHWindowButNoLengthFitWithMerge:noVLength,
 VtoHLengthFitButNoHit:V.exposure[3]-newCounts[1],VtoHTrueHits:newCounts[1],
 minimumHtoVTrueHitsWhereVtoHLacksLengthFit:noVLength-(n-newCounts[0]),trueAndWrongRowSetEqualityE0M0AndE1M1:true};
const C567={},C568={};
for (const k of [h2v,v2h]){
 let {L,E,M}=c341[2][k],l=L.exposed,e=E.exposed,m=M.exposed;
 const newE=hit(e)-hit(l), gainM=hit(m)-hit(e);
 if(newE!==1||gainM!==0||[l,e,m].some(x=>sum(x.slice(0,4))!==c341[2][k].denominators[1]))throw Error('different two-word stratum');
 C567[k]={lostFormerlyUniqueLtoE:[l[0]-e[0],l[0]-e[0]+newE],lostFormerlyUniqueEtoM:e[0]-m[0]};
 ({E,M}=c341[3][k]);e=E.exposed;m=M.exposed;
 if(e[4]||m[2]||hit(m)!==hit(e)||e[0]-m[0]!==m[4])throw Error('different three-word wrong-row stratum');
 C568[k]={formerUniqueNowHasExactlyOneRival:e[0]-m[0],additionalTrueHits:0};
}
const n2=c341[2][h2v].denominators[0];
if(c341[2][h2v].denominators[1]!==n2||c341[2][v2h].denominators[1]!==n2)throw Error('two-word paired exposure');
const sharedBounds=k=>{
 const x=c341[2][h2v][k].exposed[0],y=c341[2][v2h][k].exposed[0];
 return [Math.max(0,x+y-n2),Math.min(x,y)];
};
const [L,E,M]=['L','E','M'].map(sharedBounds);
const C569={sameTwoWordEligibleIdCount:n2,mutuallyUniqueLiteralBounds:L,mutuallyUniqueIncidenceBounds:E,
 mutuallyUniqueMergedBounds:M,guaranteedDeclineFromLiteralToIncidence:L[0]-E[1],guaranteedDeclineFromLiteralToMerge:L[0]-M[1]};
console.log(JSON.stringify({C565,C566,C567,C568,C569,independentManuscriptReadingsVerified:0,originalDataRead:false}));
