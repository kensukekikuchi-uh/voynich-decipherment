'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),pins=["948ef094781ecd3c27e689fb2a1280a603ac0cb3a471926f7c7b6ee31a9c2e3d","9ea629db9a67b93fdbc4e7e648851f3f86370dc38aabec98615203ee4ecda742","e6f070a495c9572878dd556d06559a20a753fc6eb21c461fc3416fe1d3b91b0f"];
if(process.argv.length!==5)throw new Error('expected old C808 aggregate+README and old C285 README');
const input=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw new Error('wrong old pin '+i);return b.toString('utf8');});
function uniq(a){return [...new Set(a)];}
function fact(n){return n<=1?1:n*fact(n-1);}
function rot(a){return a.map((_,i)=>a.slice(i).concat(a.slice(0,i)));}
function pop(n){return n?1+pop(n&(n-1)):0;}
function words(n){return n===0?['']:words(n-1).flatMap(s=>[s+'0',s+'1']);}
function priorCheck(t){
 const x=Object.assign({},...t.trim().split('\n').map(JSON.parse));
 if(x.C808.deduplicatedNormalizedForms!==2||x.C808.prefixRepeatLocationsChecked!==4||!x.C810.sameFourCharacterPrefixAndFixedStartState||!x.C810.differentTerminalInputsInTheSamePrefixDeterminedState)throw new Error('old scope changed');
}
function omissions(){
 const r=[];
 for(let j=0;j<4;j++){
  const h=[0,1,2,3,j],v=[0,1,2,3,4], erasures=[];
  for(let m=0;m<32;m++){
   const wh=h.filter(a=>!(m>>a&1)),wv=v.filter(a=>!(m>>a&1));
   const eq=String(wh)===String(wv);
   if(eq!==Boolean(m>>j&1&&m>>4&1))throw new Error('bad silent type criterion');
   if(eq)erasures.push([pop(m),wh.length]);
  }
  const del=[];
  for(let i=0;i<5;i++)for(let k=0;k<5;k++)if(String(h.filter((_,q)=>q!==i))===String(v.filter((_,q)=>q!==k)))del.push([i+1,k+1]);
  r.push({repeatIndex:j+1,minimumTypesSilenced:Math.min(...erasures.map(v=>v[0])),longestSharedAfterTypeSilence:Math.max(...erasures.map(v=>v[1])),onePositionDeletionPerForm:del});
 }
 return r;
}
function cappedCheck(T,j,B,min){
 for(let l=min;l<=B&&2*l<=T.length;l++){
  for(let o=(j-1)*min;o<=(j-1)*B;o++){
   const rem=T.length-o-2*l;
   if(rem<(4-j)*min||rem>(4-j)*B)continue;
   if(T.slice(o,o+l)===T.slice(T.length-l))return true;
  }
 }
 return false;
}
function verifyCapped(){
 const result=[];
 for(const min of [0,1])for(const B of [1,2]){
   const f=[];for(let l=min;l<=B;l++)f.push(...words(l));
   const q=[new Set(),new Set(),new Set(),new Set()];
   for(const a of f)for(const b of f)for(const c of f)for(const d of f)for(const [j,x] of [a,b,c,d].entries())q[j].add(a+b+c+d+x);
   let count=0;
   for(let n=0;n<=5*B;n++)for(const T of words(n))for(let j=0;j<4;j++){
    const actual=q[j].has(T), pred=cappedCheck(T,j+1,B,min);
    if(actual!==pred)throw new Error('cap predicate failed');count++;
   }
   result.push({minimumCodewordLength:min,maximumCodewordLength:B,artificialResponseComparisons:count});
 }
 return result;
}
function components(L,a,b,phase=0){
 const offset=[0];for(const n of L)offset.push(offset.at(-1)+n);
 const P=Array.from({length:offset.at(-1)},(_,i)=>i);
 const root=k=>P[k]===k?k:(P[k]=root(P[k]));
 const enc=q=>q.flatMap(s=>Array.from({length:L[s]},(_,i)=>offset[s]+i));
 const A=enc(a),B=enc(b);
 for(let i=0;i<A.length;i++) P[root(A[i])]=root(B[(i+phase)%B.length]);
 const code=L.map((n,z)=>Array.from({length:n},(_,i)=>root(offset[z]+i)));
 if(uniq(code.map(w=>w.join(','))).length!==5)return null;
 const N=new Map();
 const seq=A.map(x=>root(x)).map(x=>{if(!N.has(x))N.set(x,N.size);return N.get(x);});
 return {code,pattern:seq.join(''),outputAlphabet:N.size};
}
function lengths(m,j){
 const out=[];
 function fill(p,n){
  if(p.length===4){if(n+p[j]===m)out.push([...p,p[j]]);return;}
  for(let x=1;n+x<=m;x++)fill([...p,x],n+x);
 }
 fill([],0);
 return out;
}
function orientations(s,both){return both?[s,[...s].reverse()]:[s];}
function findOne(m,j,contract){
 const a=[0,1,2,3,j],b=[0,1,2,3,4];
 for(const L of lengths(m,j)){
  const mk=(q)=>orientations(q,contract.both).flatMap(v=>contract.sourceCuts?rot(v):[v]);
  for(const A of mk(a))for(const B of mk(b)){
    if(!contract.both&&A.length!==B.length)throw new Error('invariant');
    for(const phase of contract.phase?Array.from({length:m},(_,i)=>i):[0]){
      const c=components(L,A,B,phase);
      if(c)return {outputLength:m,lengths:L,pattern:c.pattern,requiredOutputAlphabet:c.outputAlphabet};
    }
  }
 }
 return null;
}
function minima(){
 // In the fixed-cut model rank 1 is excluded analytically at every positive length by equality of the first or last equally-long codeword.
 const contracts=[
  {name:'fixedEndsEitherOrientation',both:true,sourceCuts:false,phase:false,max:10},
  {name:'sourceBoundaryCircularSameOrientation',both:false,sourceCuts:true,phase:false,max:9},
  {name:'sourceBoundaryCircularEitherOrientation',both:true,sourceCuts:true,phase:false,max:8},
  {name:'outputCircularSameOrientation',both:false,sourceCuts:false,phase:true,max:9},
  {name:'outputCircularEitherOrientation',both:true,sourceCuts:false,phase:true,max:8}
 ];
 return Object.fromEntries(contracts.map(c=>[c.name,[0,1,2,3].map(j=>{
   if(j===0&&c.name==='fixedEndsEitherOrientation')return null;
   for(let m=5;m<=c.max;m++){
    const z=findOne(m,j,c);
    if(z)return z.outputLength;
   }
   throw new Error('expected minimal example not found');
 })]));
}
function restrictedLinear(){
 const hits=[];
 for(let j=0;j<4;j++)for(let b=0;b<16;b++){
  const l=Array.from({length:4},(_,i)=>1+(b>>i&1));l.push(l[j]);
  const hs=[0,1,2,3,j],vs=[0,1,2,3,4];
  for(const [ia,A] of orientations(hs,true).entries())for(const [ib,B] of orientations(vs,true).entries()){
   const x=components(l,A,B);
   if(x)hits.push({repeatIndex:j+1,codeLengths:l,oppositeOrientations:ia!==ib,abstractOutputPattern:x.pattern,outputAlphabet:x.outputAlphabet});
  }
 }
 if(hits.length!==2||hits.some(r=>r.repeatIndex!==3||!r.oppositeOrientations||r.outputAlphabet!==2||r.abstractOutputPattern.length!==8))throw new Error('unexpected capped result');
 const z=hits[0].abstractOutputPattern,code=['0','1','01','10','11'], counts=Array.from({length:z.length+1},()=>Array(z.length+1).fill(0));counts[0][0]=1;
 for(let i=0;i<z.length;i++)for(let k=0;k<z.length;k++)if(counts[i][k])for(const w of code)if(z.startsWith(w,i))counts[i+w.length][k+1]+=counts[i][k];
 if(counts[8][5]!==10||counts[8].reduce((a,b)=>a+b,0)!==34)throw new Error('capped segmentation count mismatch');
 return {checkedCases:4*16*4,hits,outputTilingCountsByUnitNumber:counts[8],totalTilings:34,exactlyFiveUnitTilings:10};
}
function trailer(){
 const W=[];for(let i=0;i<=3;i++)W.push(...words(i));
 let checked=0,prefix=0;
 for(const a of W)for(const b of W)if(a!==b){
  checked++;
  let works=false;
  for(const x of W)for(const y of W)if(a+x===b+y)works=true;
  if(works!==(a.startsWith(b)||b.startsWith(a)))throw new Error('trailer condition mismatch');
  prefix+=+works;
 }
 return {checkedDistinctBinaryCodewordPairs:checked,canBeMergedByStateSpecificAppend:prefix,canBeMergedBySameAppend:0};
}
function illustrativeTargets(){
  // Modern Latinized example labels, not historical candidate translations or a source reading.
  const supplied=[
   {target:'taurus',four:['ta','ur','u','s'],three:['ta','ur','us']},
   {target:'pleiades',four:['pl','ei','ad','es'],three:null}
  ];
  return supplied.map(({target,four,three})=>{
    const counts=new Map(uniq([...target]).map(ch=>[ch,[...target].filter(x=>x===ch).length]));
    const repeated=[...counts.values()].filter(x=>x>1);
    if(repeated.join(',')!=='2'||counts.get(target[0])!==1||counts.get(target.at(-1))!==1||four.join('')!==target||new Set(four).size!==4||four.some(s=>s.length>2)||Boolean(three)!==cappedCheck(target,1,2,0))throw new Error('bad illustrative condition');
    if(three&&(three.join('')!==target||three.some(s=>s.length>2)))throw new Error('bad silent example');
    return {illustrativeLiteral:target,numberOfRepeatedOutputTypes:repeated.length,distinctPositiveCodewordsEvenWithFreeOrder:false,sameDirectionWithSilentPairAndCap2Fits:!!three,minimumTotalPositionalOmissionsAtFixedEndsWithDistinctPositiveCap2:2};
  });
}
function verify(prior){
 priorCheck(prior);
 const M=minima(),C=restrictedLinear();
 if(String(M.fixedEndsEitherOrientation)!==',10,8,9'||String(M.sourceBoundaryCircularSameOrientation)!=='8,9,9,8'||String(M.sourceBoundaryCircularEitherOrientation)!=='7,8,8,7'||String(M.outputCircularSameOrientation)!=='8,9,9,8'||String(M.outputCircularEitherOrientation)!=='7,8,8,7')throw new Error('orientation minima mismatch');
 // Synthetic nonempty distinct codewords and unrestricted relative source permutation.
 const D=['01','1','0','2','10'],u=[0,1,2,3,0],v=[0,4,3,2,1];
 if(u.map(i=>D[i]).join('')!==v.map(i=>D[i]).join('')||new Set(D).size!==5||u.map(i=>D[i]).join('').length!==7)throw new Error('arbitrary reorder toy invalid');
 return [
  {C896:{fixedSameDirectionEqualOutputRequiresIdenticalTerminalCodewords:true,nonemptyOrSilentAndNonUniqueDecodingDoNotChangeNecessity:true}},
  {C897:{finiteAnonymousDeletionCases:omissions(),actualPrefixRepeatIndexOrLetterValuesKnown:false}},
  {C898:{boundedTargetChecks:verifyCapped(),allDistinctTargetWithSilenceHasThreeDistinctSourcesRemaining:true,length5WithCodeLengthCap2ForcesRetainedLengths:[1,2,2],actualTargetKnown:false}},
  {C899:{fixedEndsIndependentWholeWordSourceOrientationMinimaByRepeatIndex:M.fixedEndsEitherOrientation,distinctPositiveCodewordsOnly:true,actualTargetKnown:false}},
  {C900:{otherPhaseContracts:M,arbitrarySourceOrderMinimum:7,actualPhysicalPhaseKnown:false}},
  {C901:C},
  {C902:{...trailer(),prefixComparableSufficesGivenDistinctStatesAndFreelyAssignableTrailers:true,actualStateKnown:false}},
  {C903:{illustrativeTargets:illustrativeTargets(),actualHistoricalSpellingOrReferentKnown:false}},
  {C904:{onlyOneOmissionAcrossTwoFormsIsInsufficientForTheseIllustrations:true,bothTerminalOmissionsCanFitTheseIllustrations:true,actualOmissionKnown:false}},
  {C905:{illustrativeDistinctFiveCodePartCounts:[['taurus',['t','au','r','u','s']],['pleiades',['pl','e','ia','d','es']]].map(([v,p])=>{if(p.join('')!==v||uniq(p).length!==5||p.some(x=>x.length<1||x.length>2))throw new Error('bad harmonization witness');return [v,p.map(x=>x.length)];}),canFitRepeatedTerminalForm:false,canFitAllDistinctRecordedForm:true,actualPreferredReadingKnown:false}}
 ];
}

for(const row of verify(input[0]))console.log(JSON.stringify(row));
