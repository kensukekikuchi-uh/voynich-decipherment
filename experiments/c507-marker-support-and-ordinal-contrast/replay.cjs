'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=x=>crypto.createHash('sha256').update(x).digest('hex');
if(process.argv.length!==4)throw Error('usage: node replay.cjs PRIOR_EXPECTED PRIOR_METHOD');
const a=fs.readFileSync(process.argv[2]),b=fs.readFileSync(process.argv[3]);
if(sha(a)!=='ca16f3ef3e06ddc174564302baa6e6f9d90bed28dfdeacb2966266a44d45bc4c'||sha(b)!=='a9de1027d06f5b610195c110f3d0338e869466e5a8b47a10af331089efbd2f7d')throw Error('wrong predecessor');
const data=Object.fromEntries(a.toString('utf8').trim().split('\n').map(s=>JSON.parse(s)));
const round=x=>Number(x.toFixed(9));
function actualParts(onset){
  const N=onset.raw[2],raw=onset.raw[4],[q,f]=onset.placebos,n=f[0];
  if(n>=N)throw Error('negative or empty complement not in frozen sample');
  const out={rawCount:N,faceCount:n,rawMean:raw,faceActualMean:f[3],faceUnsupportedRawMean:round(n?(N*raw-n*f[3])/(N-n):raw)};
  if(n&&q[0])out.faceMinusQuire={actual:round(f[3]-q[3]),reference:round(f[4]-q[4]),adjusted:round(f[5]-q[5])};
  return out;
}
function possible(M,U,N){let memo=new Map(),k=0;
 function rec(m,u,n){
  if(!m&&!u&&!n)return {g:1n,val:[0,0,0,0]};if(m<1||u<1||n<Math.max(m,u)||n>m*u)return null;
  const key=(m*(U+1)+u)*(N+1)+n;if(memo.has(key))return memo.get(key);k++;
  let g=0n,result=null;
  for(let i=1;i<=m&&i<=n;i++)for(let j=1;j<=u&&i*j<=n;j++){
   const r=rec(m-i,u-j,n-i*j);if(!r)continue;g|=r.g<<1n;
   const z=r.val.map((y,k)=>y+(i>1?(k<2?i:j):0));
   result=result?z.map((y,k)=>k%2?Math.max(y,result[k]):Math.min(y,result[k])):z;
  }
  const a=result?{g,val:result}:null;memo.set(key,a);return a;
 }
 const a=rec(M,U,N);return {nStates:k,counts:Array.from({length:Math.min(M,U)+1},(_,i)=>i).filter(i=>a.g>>BigInt(i)&1n),shared:a.val}
}
function anonymousGroups(m,u,n){
 const rows=[];
 function walk(M,U,N,p){
   if(M===0&&U===0&&N===0){rows.push(p);return}
   if(M<1||U<1||N<Math.max(M,U)||N>M*U)return;
   const [a,b]=p.at(-1)??[1,1];
   for(let i=a;i<=M&&i<=N;i++)for(let j=i===a?b:1;j<=U&&i*j<=N;j++){
      walk(M-i,U-j,N-i*j,[...p,[i,j]]);
   }
 }
 walk(m,u,n,[]);return rows;
}
const C507={},C508={};
for(const [ed,a] of Object.entries(data)){
 C507[ed]=a.onset.map(actualParts);
 C508[ed]=a.onset.map(row=>{
   const f=row.placebos[1],[M,E,U]=f;
   const A=possible(M,U,E);
   return {markedRows:M,distinctOrdinaryRows:U,comparisonsWithReuse:E,possibleSupportClassCounts:A.counts,
     markedRowsSharingAControlWithAnotherMarkedRow:A.shared.slice(0,2),
     ordinaryRowsUsedByMoreThanOneMarkedRow:A.shared.slice(2,4)};
 });
}
const firstRF=data.RF.onset[0].placebos[1];
if(String(firstRF.slice(0,3))!=='6,11,6')throw Error('different RF face count');
const C509={anonymousPartitions:anonymousGroups(6,6,11),orderedPair:'[marked, ordinary]',sameComparisonScoresAssumed:false};
const C510={cellsByGap:{}};
for (let g=1;g<=3;g++) C510.cellsByGap[g]=Object.entries(data).flatMap(([ed,I])=>I.ordinal[g-1].slice(1).map((x,j)=>({
 ed,lowerQuireParity:j?'even':'odd',opportunities:x[0],left:x[1],right:x[2],rightMinusLeft:x[2]-x[1],
 sign:x[2]>x[1]?'right':x[2]<x[1]?'left':x[1]?'tied-positive':'no-exact-hit'})));
C510.allSixCellsStrictlyRightByGap=[1,2,3].map(g=>C510.cellsByGap[g].every(x=>x.rightMinusLeft>0));
C510.minimumWinnerFlipsToRemoveStrictRightDirectionInEachGap2Cell=C510.cellsByGap[2].map(r=>Math.ceil(r.rightMinusLeft/2));
console.log(JSON.stringify({C507,C508,C509,C510,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
