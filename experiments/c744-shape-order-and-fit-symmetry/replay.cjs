'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["7a32586b5707f3d5a168ba5ea22a1be48ff2badc24c7fbe399c75bd87ea94e9e","edae19408de181fa988ca64efec6a54730cf151bac721701faca7d9313e5df74"];
if(process.argv.length!==4)throw Error('pass pinned aggregate and archived method bytes');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');const t=b.toString('utf8');return i===0?JSON.parse(t):t;});
function run(A,method){
const C=A.c385, prefix=C.ans[152], full=A.c386_387.trainSummary;
if(!method.includes("if(z.some(y=>y.w===c.w))continue;explored++;visited[d]++")||!method.includes("pool.filter(c=>sig(c.x)===q)")||!method.includes("bags.set(z.map(t=>t.q).join('|'),v)")||!method.includes("train.some(w=>w.length>=16)")||!method.includes("pat=q.map(w=>sig(arr(w)))"))throw Error('old procedure mismatched');
if(C.labelCount!==4||!prefix.exhaustive||prefix.fullCompatible!==1||!full.exhaustive||full.compatibleWordTuples!==C.ans[1216].fullCompatible)throw Error('exact uniqueness precondition');
const pats=[[0,1,1,1],[0,1,1,2],[0,1,2,1],[0,1,2,2],[0,1,2,3]], z=[0,1,2,3];
const rows=[];
for(const [size,r] of Object.entries(C.ans)){
 const counts=Object.entries(r.localCountsHistogram).map(([n,k])=>[+n,k]).sort((x,y)=>x[1]-y[1]);
 if(counts.length!==2||counts[0][1]!==1||counts[1][1]!==3||r.visited[0]!==counts[0][0]||!r.exhaustive||r.preDistinctProduct!==counts[0][0]*counts[1][0]**3)throw Error('margin shape');
 const pool=[counts[0][0],counts[1][0],counts[1][0],counts[1][0]];
 const compatible=pats.filter(P=>z.every((i)=>r.visited[i]===(i?r.kept[i-1]:1)*(pool[i]-P.slice(0,i).filter(x=>x===P[i]).length)));
 rows.push({prefixSize:+size,numberOfShapePartitionsCompatibleWithVisits:compatible.length,observedFirstAndOtherSlotPoolSizes:[pool[0],pool[1]],previousLiteralSkipsPerDepthIfBranchCompatible:z.map(i=>(i?r.kept[i-1]:1)*pool[i]-r.visited[i])});
}
if(rows.find(r=>r.prefixSize===152).numberOfShapePartitionsCompatibleWithVisits!==1||rows.at(-1).numberOfShapePartitionsCompatibleWithVisits!==1)throw Error('shape witness');
function* perms(I,p=[]){if(!I.length){yield p;return;}for(const i of I)yield*perms(I.filter(j=>j!==i),[...p,i]);}
function profiles(S,P){const sy=[...new Set(S.join(''))];return sy.map(a=>P.map(k=>Array.from(S[k]).filter(b=>a===b).length).join(',')).sort().join('|');}
function count(S){return new Set([...perms(z)].map(P=>profiles(S,P))).size;}
const asym=count(['a','ab','bc','cd']), sym=count(['a','ab','ac','ad']);
if(asym!==24||sym!==4)throw Error('toy symmetry witnesses');
const choose=(n)=>{const x=BigInt(n);return x*(x-1n)*(x-2n)*(x-3n)/24n;};
function gcd(a,b){return b?gcd(b,a%b):a;}
const T=full.compatibleWordTuples,G=full.distinctBagTuples, N=1216;
const ratio=Object.values(C.ans).map(x=>{let a=BigInt(T)*choose(x.size),b=choose(N),g=gcd(a,b);return {size:x.size,expectedNumberOfCompatibleUnorderedWordSetsUnderUniformReordering:[(a/g).toString(),(b/g).toString()],expectedApprox:Number(a)/Number(b),countInFixedHashOrder:x.fullCompatible};});
return {C744:{orderedLocalRepetitionSignaturePattern:['A','B','B','B'],checks:rows,actualGlyphCountValuesNotRetrieved:true},
C745:{jointOrderedProfileStabilizer:'identity only',reason:'an exhaustive permitted prefix has exactly one fit of distinct literal types; any nontrivial slot symmetry produces another',fourSourceBagsMustBeDistinct:true,eachFittingTargetTupleHasDistinctFullBags:true},
C746:{jointDistinctSourceProfileOrderings:24,localShapeOrderings:4,localShapesByUniquePosition:['A first','A second','A third','A fourth'],artificialOrderedProfileExamples:[asym,sym],aFixedTargetWindowCanFitAtMostOneOrderExactly:true},
C747:{observedPositionalForwardReverseOnly:{localTotals:[A.c389.forward.spaced[1],A.c389.reverse.spaced[1]],APlacement:['first','last'],theseLocalTotalsRetainSamePositionSetsForAllSixOrdersOfBSlots:true,otherJointOrdersAtEachKnownShape:5,allJointOrdersOfUnobservedLocalShapes:12,totalUntestedJointOrders:22},vocabularyOnlyCountCannotDistinguishSourceOrders:true},
C748:{distinctUnorderedCompatibleFullPrefixWordTypeSets:T,distinctUnorderedCompatibleFullPrefixTargetBagSets:G,eachCanOnlyBeAssignedToTheFixedSourceOrderOneWay:true,maximumBagSetsWithMoreThanOneLiteralSpellingList:T-G,minimumBagSetsWithExactlyOneLiteralSpellingList:2*G-T,keysPerCompatibleBagSet:full.mapsPerBag},
C749:{uniformReorderingOfFixedFull1216VocabularyOnly:ratio,requiresIndependenceBetweenOverlappingWordSets:false,actualFixedHashOrderNotModeledAsARandomTrial:true,notAProbabilityOfRealDecipherment:true},independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(...previous)));
