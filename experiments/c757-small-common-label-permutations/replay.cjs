'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["5166b22d762b8685de5906c825eff2c1a0e7d1e30616b328735048a75f13bbd8","2f95c2528d35f9990193d04b2c963dc1ccae0fbf753d0587071a7734b4601d8d","6ec12e59be5628a9ea0ed9ee40c06a4eed0c5fdab05adbf0b257379aecd01fb4"];
if(process.argv.length!==5)throw Error('pass three pinned archive files');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');const t=b.toString('utf8');return i===1?t:JSON.parse(t);});
function profiles(){
 const span=n=>Array.from({length:n},(_,i)=>i),pc=x=>{let q=0;while(x){q+=x&1;x>>=1;}return q;};
 const vals=[...span(7).map(i=>i+1),...span(8).map(i=>i+8)];
 const permBit=[ [0,2,1],[1,0,2],[2,1,0],[1,2,0],[2,0,1] ];
 const pp=permBit.map(P=>span(24).map(i=>(i&24)|P.reduce((a,j,k)=>a|(((i>>j)&1)<<k),0)));
 const stats={AwithUnionB:new Set(),AwithEachB:new Set(),BPair:new Set(),maximumBPair:new Set(),minimumBPair:new Set(),BTriple:new Set(),repeatAoccursInNumberOfB:new Set(),unionB:new Set(),whichRepeatClassesHaveA1:new Set()};
 const overlaps={};let raw=0,rigid=0,groups=new Map(),disjointBad=0;
 const supportStatistics={byCount:{},byAOverlap:{},profileWithoutSupports:0,maxCount:0,minimumCount:999,checks:0,minimumSupportCounts:{},rootedThreeToFourConsequences:{},includingFirstSlotMinimumSupportCounts:{},includingFirstSlotByAOverlap:{},sizeThreeAllFourCountsDistribution:{},alphabetWithOneOrMoreUnusedLettersMinimumSupports:{B:{},all:{}}};
 const tensor=Array(24).fill(0),part=([a,b,c,d])=>[a,b,c,d];
 const add=(dim,v,f)=>[dim[0]+(v>>3)*f,dim[1]+(v&1?f:0),dim[2]+(v&2?f:0),dim[3]+(v&4?f:0)];
 const target=[3,5,5,5];
 function sample(i,j,k){
  raw++;
  if(pp.some(P=>tensor.every((s,i)=>s===tensor[P[i]])))return;
  rigid++;
  const n=ids=>span(24).reduce((a,b)=>a+(ids(b)?tensor[b]:0),0);
  const A=n(x=>x>>3&&(x&7)), bs=[1,2,4].map(b=>n(x=>x>>3&&(x&b))), cross=[3,5,6].map(b=>n(x=>(x&b)===b));
  if(A===0)disjointBad++;
  A&&stats.AwithUnionB.add(A);
  bs.forEach(x=>stats.AwithEachB.add(x));cross.forEach(x=>stats.BPair.add(x));
  stats.maximumBPair.add(Math.max(...cross));stats.minimumBPair.add(Math.min(...cross));
  stats.BTriple.add(n(x=>(x&7)===7));stats.repeatAoccursInNumberOfB.add(pc(k&7));stats.unionB.add(n(x=>x&7));
  stats.whichRepeatClassesHaveA1.add([i>>3,j>>3].join());
  if(!overlaps[A])overlaps[A]={amount:0,maximumBPair:new Set(),repeatedAInB:new Set()};
  overlaps[A].amount++;overlaps[A].maximumBPair.add(Math.max(...cross));overlaps[A].repeatedAInB.add(pc(k&7));
  groups.set([i>>3,j>>3].join(),(groups.get([i>>3,j>>3].join())||0)+1);
 const m=span(8).map(x=>tensor[x]+tensor[x+8]+tensor[x+16]);
 const analytic=m[0]*m[7]*(m[7]-1)/2+m[7]*(m[1]*m[6]+m[2]*m[5]+m[4]*m[3])+m[3]*m[5]*m[6];
 const letterProfiles=span(24).flatMap(a=>Array(tensor[a]).fill(a));const masks=letterProfiles.map(a=>a&7);
 let direct=0,directAll=0;
 for(let a=0;a<masks.length;a++)for(let b=a+1;b<masks.length;b++)for(let c=b+1;c<masks.length;c++){
  if([1,2,4].every(s=>[masks[a],masks[b],masks[c]].filter(m=>m&s).length===2)){direct++;const word=[a,b,c].map(i=>letterProfiles[i]>>3);if(word.reduce((a,b)=>a+b,0)>=2&&new Set(word).size>1)directAll++;}
 }
 if(direct!==analytic)throw Error('three-support partition count');
 supportStatistics.checks++;
 let minSize=direct?3:4;
 if(!direct){
  const cover=(s,i=0,a=[0,0,0])=>{
   if(s===0)return a.every(x=>x>=2&&x<minSize);
   for(let j=i;j<=masks.length-s;j++){
    const v=[1,2,4].map((f,t)=>a[t]+(masks[j]&f?1:0));
    if(v.some(x=>x>=minSize))continue;
    if(cover(s-1,j+1,v))return true;
   }
   return false;
  };
  for(;minSize<=11;minSize++)if(cover(minSize))break;
 }
 let minAll=directAll?3:4;
 if(!directAll){
  const seek=(s,i=0,b=[0,0,0],aSum=0,aMin=3,aMax=-1)=>{
   if(s===0)return b.every(x=>x>=2&&x<minAll)&&aSum>=2&&aMin!==aMax;
   for(let j=i;j<=masks.length-s;j++){
    const v=[1,2,4].map((f,t)=>b[t]+(masks[j]&f?1:0)), a=letterProfiles[j]>>3;
    if(v.some(x=>x>=minAll))continue;
    if(seek(s-1,j+1,v,aSum+a,Math.min(aMin,a),Math.max(aMax,a)))return true;
   }
   return false;
  };
  for(;minAll<=11;minAll++)if(seek(minAll))break;
 }
 const group=supportStatistics.includingFirstSlotByAOverlap[A]??{};
 group[minAll]=(group[minAll]||0)+1;supportStatistics.includingFirstSlotByAOverlap[A]=group;
 supportStatistics.includingFirstSlotMinimumSupportCounts[minAll]=(supportStatistics.includingFirstSlotMinimumSupportCounts[minAll]||0)+1;
 supportStatistics.sizeThreeAllFourCountsDistribution[directAll]=(supportStatistics.sizeThreeAllFourCountsDistribution[directAll]||0)+1;
 const allB=letterProfiles.filter(p=>(p&7)===7);
 const spareB=allB.length>=2;
 const spareA=allB.some((p,i)=>allB.some((q,j)=>j>i&&((p>>3)+(q>>3)>=2)));
 const effectiveB=spareB?3:minSize,effectiveA=spareA?3:minAll;
 for(const [mode,k] of [['B',effectiveB],['all',effectiveA]]){
  const tab=supportStatistics.alphabetWithOneOrMoreUnusedLettersMinimumSupports[mode];
  tab[k]=(tab[k]||0)+1;
 }
 supportStatistics.minimumSupportCounts[minSize]=(supportStatistics.minimumSupportCounts[minSize]||0)+1;
 const mini=supportStatistics.rootedThreeToFourConsequences[A]??{};
 mini[minSize]=(mini[minSize]||0)+1;supportStatistics.rootedThreeToFourConsequences[A]=mini;
 supportStatistics.byCount[direct]=(supportStatistics.byCount[direct]||0)+1;
 const x=supportStatistics.byAOverlap[A]??{};
 x[direct]=(x[direct]||0)+1;supportStatistics.byAOverlap[A]=x;
 supportStatistics.profileWithoutSupports+=+(direct===0);
 supportStatistics.maxCount=Math.max(supportStatistics.maxCount,direct);
 supportStatistics.minimumCount=Math.min(supportStatistics.minimumCount,direct);
 }
 function enter(i,j,k){
  const dims=add(add(add([0,0,0,0],i,3),j,2),k&7,1);
  if(dims.some((x,r)=>x>target[r]))return;
  const avail=vals.filter(a=>a!==i&&a!==j);
  function dfs(g,left,C){
   if(!left){if(C.every((x,r)=>x===target[r]))sample(i,j,k);return;}
   if(C.some((x,r)=>x>target[r]||x+left<target[r]))return;
   for(let t=g;t<=avail.length-left;t++){
    const u=avail[t];tensor[u]=1;dfs(t+1,left-1,add(C,u,1));tensor[u]=0;
   }
  }
  tensor[i]=3;tensor[j]=2;tensor[k]=1;
  dfs(0,5,dims);
  tensor[i]=tensor[j]=tensor[k]=0;
 }
 for(const i of vals)for(const j of vals)if(i!==j)for(const k of span(8).map(x=>x+16))enter(i,j,k);
 if(disjointBad)throw Error('disjoint anonymous type impossible');
 const a=x=>[...x].sort((b,c)=>b-c);
 return {raw,rigid,disjointBad,supportStatistics,stats:Object.fromEntries(Object.entries(stats).filter(([k])=>k!=='whichRepeatClassesHaveA1').map(([k,v])=>[k,a(v)])),groups:[...groups.entries()].sort(),overlaps:Object.fromEntries(Object.entries(overlaps).map(([k,x])=>[k,{amount:x.amount,maximumBPair:a(x.maximumBPair),repeatedAInB:a(x.repeatedAInB)}]))};
}
function scopeAndMaps([old,method,shapes]){
const q=old.c343.queries.one, a=old.c345.queries.one;
if(!method.includes('371b6872f2f3336ee793620df1985e272f724273ba902e42900bad07e1a1098d')||!method.includes("if(b.has(s))q.push([i,s])")||!method.includes("b.sort")&&!method.includes("sort().join('')")||q.join()!=='4,4,0,0,236,0,0'||a.join()!=='4,4,0,236,0,0')throw Error('unexpected strict word scope');
if(shapes.C751.singleWordShapesInFrozenRelativeOrder.map(x=>x.join()).join(';')!=='2,1,1,1;1,1,1,1,1;1,1,1,1,1;1,1,1,1,1')throw Error('unexpected source shapes');
const s=n=>Array.from({length:n},(_,i)=>i), key=x=>x.join(','),diff=(a,b)=>a.filter((x,i)=>x!==b[i]).length;
function* permutations(A,P=[]){if(!A.length){yield P;return}for(const x of A)yield*permutations(A.filter(v=>v!==x),[...P,x]);}
function* exactWords(n,A,P=[]){if(n===0){yield P;return}for(const x of A)yield*exactWords(n-1,A,[...P,x]);}
function path(q,w){
 const t=q.flatMap((x,i)=>x===w[i]?[]:[[x,w[i]]]);
 if(t.length!==2)return null;
 for(let i=0;i<2;i++){
  const [u,y]=t[i],[z,v]=t[1-i];
  if(y===z&&!q.includes(v)&&new Set([u,y,v]).size===3)return [[u,y],[y,v],[v,u]];
 }
 return null;
}
const alphabet=s(7),label=s(5);
const found=new Map();
for(const f of permutations(alphabet)){
 if(diff(f,alphabet)!==3)continue;
 const w=label.map(x=>f[x]);
 if(diff(label,w)!==2)continue;
 const v=key(w);
 found.set(v,(found.get(v)||0)+1);
}
let artificialTargets=0,read=0;
for(const w of exactWords(5,alphabet)){
 const f=path(label,w), count=found.get(key(w))||0;
 if(f){read++;if(count!==1||key(label.map(a=>f.find(x=>x[0]===a)?.[1]??a))!==key(w))throw Error('incorrect path');}
 else if(count)throw Error('missing path');
 artificialTargets++;
}
const alphabet4=s(4),F=[...permutations(alphabet4)];
let partial=0,fill=0,countChecked=0;const fact=n=>n<2?1:n*fact(n-1);
for(const code of exactWords(4,[-1,...alphabet4])){
 const mapped=code.filter(x=>x>=0);if(new Set(mapped).size!==mapped.length)continue;
 partial++;
 const set=new Set(code.flatMap((b,a)=>b>=0&&b!==a?[a,b]:[]));
 const at=F.filter(f=>f.every((x,a)=>code[a]===-1||code[a]===x));
 if(!at.length||Math.min(...at.map(x=>diff(x,alphabet4)))!==set.size)throw Error('failed support exactness');
 const paths=code.filter((b,a)=>b>=0&&a!==b&&!mapped.includes(a)).length;
 if(at.filter(f=>diff(f,alphabet4)===set.size).length!==fact(paths))throw Error('completion count');countChecked++;
 const C=[...code],image=new Set(mapped);
 for(const a of alphabet4)if(C[a]!==-1&&!image.has(a)){
  let b=a;
  while(C[b]!==-1&&C[b]!==b)b=C[b];
  if(C[b]!==-1)throw Error('malformed path');
  C[b]=a;fill++;
 }
 const completed=C.map((b,a)=>b<0?a:b);
 if(!at.some(f=>key(f)===key(completed))||diff(completed,alphabet4)!==set.size)throw Error('path completion failure');
}
return {
 C757:{fixedOldEligibleOrdinaryRowWordPairsPerFiveCharacterLabel:236/4,oldLabelsInThisScope:4,oldLiteralAndOneSubstitutionAndAnagramMatchesAllZero:true,laterThreeLabelsContainFiveDifferentEncodedSymbolsEach:true},
 C758:{singleSourceGlyphChangeWithOrderPreservedCannotGiveEvenOneOfThoseThreeWordsAStrictLiteralHit:true,ifTwoSourceGlyphChangesAreToRescueAllThreeBothHaveToOccurInEveryBWord:true,closedSameAlphabetPermutationWithSupportAtMostTwoIsExcludedForEveryBWord:true,doesNotApplyToAdditionalWithinWordOrderChanges:true},
 C759:{closedThreeCycleToRescueAllBRequiresExactlyTwoOfThreeMovedGlyphsInEachBWord:true,arbitraryWordOrderNotAllowed:true,necessaryFilterOnly:true},
 C762:{fixedCandidateOfLengthFiveCanBeTestedForSharedThreeCycleWithoutSeeingAnyExternalTruth:'two changed positions give one directed path between three distinct symbols, with its endpoint outside the word; close path to find its only possible three-cycle',singleWordCandidateAmbiguityAtMostOneCycle:true,allBWordsRequireIntersectionOfCycleChoices:true,artificialOrderedTargetsChecked:artificialTargets,artificialLengthFiveTargetsPassingWithTwoChanges:read,actualCandidateWordsRescored:0},
 C763:{finiteClosedAlphabetMinChangedSymbolsWithCompatibleFixedPositionBindings:'union of both endpoints of nonidentity bindings',worksByClosingEachPartialDirectedPath:true,minimumSupportCompletionCountIsFactorialOfNumberOfOpenPaths:true,artificialCompletionCountsChecked:countChecked,artificialPartialInjectionsChecked:partial,artificialPathClosuresChecked:fill,noFixedPlaintextCandidateTested:true}
};
}

function run(input){
 const scoped=scopeAndMaps(input),S=profiles().supportStatistics;
 if(S.checks!==1110||S.minimumSupportCounts[3]!==864||S.minimumSupportCounts[4]!==246||S.includingFirstSlotMinimumSupportCounts[3]!==642||S.includingFirstSlotMinimumSupportCounts[4]!==468||S.alphabetWithOneOrMoreUnusedLettersMinimumSupports.B[3]!==870)throw Error('anonymous scope mismatch');
 return {...scoped,
  C760:{allNamedProfileTablesCount:1110,numberOfThreeGlyphSupportsForBInAbstractTableRange:[0,S.maxCount],countProfileTablesByNumberOfThreeGlyphSupports:S.byCount,whenFirstSlotSharesExactlyOneWithBUnionSupportCounts:S.byAOverlap[1],supportsAreUnorderedDistinctSymbolsNotOrderedCycles:true,eachSupportHasTwoThreeCycleOrientationsBeforeScoring:true},
  C761:{minimumSupportSizeToEscapeJustPriorLiteralOneChangeAndUnchangedBagFiltersWhenLabelOrderIsKept:{restrictedToElevenLabelActiveAlphabet:{BOnly:S.minimumSupportCounts,allFour:S.includingFirstSlotMinimumSupportCounts},whenClosedAlphabetHasAtLeastOneUnusedSymbol:S.alphabetWithOneOrMoreUnusedLettersMinimumSupports},forFixedSupportEachWordMustHaveAtLeastTwoMovedOccurrencesAndNonconstantCountsOnMovedSymbols:true,oneWholeCycleOnSupportSufficesToEscapeThoseFiltersOnly:true,noEvidenceThesePermutationsMatchAnyStrictPWord:true},
  independentlyVerifiedManuscriptReadings:0
 };
}
console.log(JSON.stringify(run(previous)));
