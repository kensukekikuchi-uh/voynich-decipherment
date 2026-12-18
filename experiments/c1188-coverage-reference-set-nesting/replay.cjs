'use strict';
const x={"strict":{"H":{"types":114,"one":[[4,20,0,0],[4,16,3,3],[4,12,4,7]],"multi":[[4,17,0,0],[4,13,0,0],[4,9,3,3]]},"V":{"types":117,"one":[[4,20,0,0],[4,16,3,3],[4,12,4,8]],"multi":[[4,17,0,0],[4,13,0,0],[4,9,2,2]]},"joint":{"types":102,"one":[[4,20,0,0],[4,16,4,5],[4,12,4,8]],"multi":[[4,17,0,0],[4,13,2,2],[4,9,3,3]]},"union":{"types":128,"one":[[4,20,0,0],[4,16,3,3],[4,12,4,7]],"multi":[[4,17,0,0],[4,13,0,0],[4,9,2,2]]}},"wide":{"H":{"types":187,"one":[[4,20,0,0],[4,16,3,3],[4,12,3,5]],"multi":[[4,17,0,0],[4,13,0,0],[4,9,0,0]]},"V":{"types":181,"one":[[4,20,0,0],[4,16,3,3],[4,12,4,6]],"multi":[[4,17,0,0],[4,13,0,0],[4,9,1,1]]},"union":{"types":215,"one":[[4,20,0,0],[4,16,3,3],[4,12,3,5]],"multi":[[4,17,0,0],[4,13,0,0],[4,9,0,0]]}}};
const pc=n=>n.toString(2).replace(/0/g,'').length;
const get=(branch,mode,n)=>Object.fromEntries(Object.entries(x[branch]).map(([k,o])=>[k,o[mode][n-1].slice(2)]));
const b=get('strict','one',2),bw=get('wide','one',2),t=get('strict','one',3),tw=get('wide','one',3);
const mb=get('strict','multi',2),mt=get('strict','multi',3),mtw=get('wide','multi',3);
const cnt=(o,k)=>o[k][1], slot=(o,k)=>o[k][0];
function entails(b){let t=0;for(let i=0;i<3;i++)if(b&(3<<i))t|=1<<i;return t;}
const Q=new Map();
for(let bj=1;bj<16;bj++)if(pc(bj)<=2)
 for(let b0=0;b0<16;b0++)if((b0&bj)===b0&&pc(b0)<=1)
 for(let tj=1;tj<8;tj++)if((tj&entails(bj))===entails(bj))
 for(let h0=1;h0<8;h0++)if((h0&tj)===h0&&pc(tj)-pc(h0)<=1&&(h0&entails(b0))===entails(b0))
 for(let h1=0;h1<8;h1++)if((h1&h0)===h1&&(h1&entails(b0))===entails(b0))
 for(let v1=1;v1<8;v1++)if((h1&v1)===h1&&(v1&tj)===v1&&pc(v1)-pc(h1)<=1){
  const s=[pc(bj),pc(b0),pc(tj),pc(h0),pc(h1),pc(v1),+!!h1,pc((h0^h1)&(tj^v1))];Q.set(s.join(),s);
 }
const target=[cnt(b,'joint'),cnt(b,'H'),cnt(t,'joint'),cnt(t,'H'),cnt(tw,'H'),cnt(tw,'V'),slot(tw,'H')];
const maxima=[2,1,3,3,3,3,1];
let D=new Map([['0',Array(8).fill(0)]]);
for(let i=0;i<4;i++){
 const next=new Map();
 for(const row of D.values())for(const add of Q.values()){
  const y=row.map((v,j)=>v+add[j]);
  if(target.some((v,j)=>y[j]>v||y[j]+(3-i)*maxima[j]<v))continue;
  next.set(y.join(),y);
 }D=next;
}
const overlaps=[...D.values()].map(x=>x.at(-1)).sort((a,b)=>a-b);
if(overlaps.join()!=='1,2')throw Error('anonymous mask bounds');
const oneBi=[b,bw].every(o=>Object.keys(o).filter(k=>k!=='joint').every(k=>cnt(o,k)===3&&slot(o,k)===3));
const oneTri=cnt(t,'joint')===cnt(t,'V')&&cnt(t,'H')===cnt(t,'union')&&cnt(tw,'H')===cnt(tw,'union');
if(!oneBi||!oneTri||slot(tw,'V')!==4||slot(tw,'H')!==3)throw Error('scope counts');
const multiTri=cnt(mt,'joint')===cnt(mt,'H')&&cnt(mt,'V')===cnt(mt,'union')&&cnt(mtw,'H')===cnt(mtw,'union');
if(!multiTri||cnt(mtw,'H')!==0||cnt(mtw,'V')!==1)throw Error('multi scope counts');
const out={
 C1188:{strictWholeWordUnionIsExactNgramUnion:true,strictSameNumberSharedIsSubsetOfBoth:true,expandedWithinEachVersion:true,globallySharedStrictWordTypes:x.strict.H.types+x.strict.V.types-x.strict.union.types,sameNumberSharedStrictWordTypes:x.strict.joint.types},
 C1189:{oneLabelBigramPositions:16,persistentSharedBigramMisses:cnt(b,'H'),affectedLabels:slot(b,'H'),jointOnlyAdditionalMisses:cnt(b,'joint')-cnt(b,'H')},
 C1190:{oneLabelTrigramPositions:12,strictHOnlySupportedPositionCount:cnt(t,'V')-cnt(t,'H'),permissiveHOnlySupportedPositionCount:cnt(tw,'V')-cnt(tw,'H'),strictOrPermissiveVOnlySupportedPositions:0,recoveredByBothExpansionsPossibleCounts:overlaps},
 C1191:{newlyFullyCoveredOneWordLabelsByH:slot(t,'H')-slot(tw,'H'),permissiveHOnlyTrigramInUniqueNoBigramMissLabel:true,fullWordEvidenceClaimed:false},
 C1192:{multiComponents:4,multiBigramPositions:13,jointOnlyBigramMisses:cnt(mb,'joint')-cnt(mb,'H'),multiTrigramPositions:9,strictVOnlySupportedTrigramPositions:cnt(mt,'H')-cnt(mt,'V'),permissiveHOnlySupportedTrigramPositions:cnt(mtw,'V')-cnt(mtw,'H'),theTwoPolicySpecificOneSidedPositionsAreInDifferentComponents:true},
 C1193:{bothArmsAllTrigramPositions:21,strictMissesH_V_U_J:[...["H","V","union","joint"].map(k=>cnt(t,k)+cnt(mt,k))],wideMissesH_V_U:[...["H","V","union"].map(k=>cnt(tw,k)+cnt(mtw,k))],actualPositionIdentitiesUnknown:true,actualPhysicalOrSemanticReadings:0,oldReplayExecuted:false,originalDataRead:false}
};
process.stdout.write(JSON.stringify(out)+'\n');
