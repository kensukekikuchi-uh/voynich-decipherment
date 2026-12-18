'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
if(process.argv.length!==3)throw new Error('expected C896–905 aggregate');
const b=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(b).digest('hex')!=='287065be07f865bbc5278dd1d4ba4607dc532a09710523b8be8a5c8dcc540fc2')throw new Error('wrong prior scope');
function uniq(a){return [...new Set(a)];}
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
function r(s){return s.map((_,i)=>s.slice(i).concat(s.slice(0,i)));}
function v(s){return [s,[...s].reverse()];}
function lengths1(m,j,cap=m){
 const O=[];
 function f(A,n,z){
   if(A.length===4){if(z===1&&A[j]>0&&n+A[j]===m)O.push([...A,A[j]]);return;}
   for(let k=0;n+k<=m&&k<=cap;k++)if(k||z===0&&A.length!==j)f([...A,k],n+k,z+(k===0));
 }
 f([],0,0);return O;
}
function condition(L,j,mode){
 const h=[0,1,2,3,j],b=[0,1,2,3,4];
 const read=(a)=>mode==='source'?v(a).flatMap(r):v(a);
 const shifts=mode==='output'?Array.from({length:L.slice(0,4).reduce((s,t)=>s+t,0)+L[j]},(_,i)=>i):[0];
 for(const a of read(h))for(const c of read(b))for(const ph of shifts)if(components(L,a,c,ph))return true;
 return false;
}
function phaseOnly(){
 const counts=[];
 for(let m=10;m<=11;m++){
   let tested=0,admitted=0,only=0,w=null;
   for(let j=0;j<4;j++)for(const L of lengths(m,j)){
     const A=[0,1,2,3,j],B=[0,1,2,3,4];
     for(const a of v(A))for(const b of v(B))for(let phase=0;phase<m;phase++){
       tested++;const z=components(L,a,b,phase);if(!z)continue;admitted++;
       const o=s=>s.flatMap(i=>z.code[i]).join(',');
       const R=new Set(v(A).flatMap(r).map(o));
       if(v(B).flatMap(r).map(o).some(k=>R.has(k)))continue;
       only++;w??={repeatIndex:j+1,codeLengths:L,wholeOutputLength:m,offsetWithinOutput:phase,canonicalOutputClasses:z.outputAlphabet};
     }
   }
   counts.push({m,tested,admitted,only,w});
 }
 return counts;
}
function mirrorToy(){
 const words=['','0','1','00','01','10','11'];
 const rev=s=>[...s].reverse().join('');
 const evalWord=(s,c)=>s.map(i=>c[i]).join('');
 let checked=0,fullMirrorEquality=0,palPrefixCases=0,palPrefixAnyEquality=0;
 function f(c){
  if(c.length<5){for(const w of words)if(!c.includes(w))f([...c,w]);return;}
  const pal=c.slice(0,4).every(s=>s===rev(s));
  for(let j=0;j<4;j++)for(const a of v([0,1,2,3,j]))for(const b of v([0,1,2,3,4])){
   const x=evalWord(a,c),y=evalWord(b,c);
   checked++;fullMirrorEquality+=+(x===rev(y));
   if(pal){palPrefixCases++;palPrefixAnyEquality+=+(x===y);}
  }
 }
 f([]);
 const w=['ab','bab','b','a','abb'],left=evalWord([0,1,2,3,1],w),right=evalWord([4,3,2,1,0],w);
 if(left!==right||w[1]!==rev(w[1])||w[0]===rev(w[0])||fullMirrorEquality||palPrefixAnyEquality)throw new Error('mirror-model mismatch');
 return {literalSmallExperimentChecks:checked,relativeOutputMirrorEqualities:fullMirrorEquality,palindromicPrefixChecks:palPrefixCases,palindromicPrefixEqualities:palPrefixAnyEquality,nonPalindromicOtherPrefixToy:{length:left.length,repeatIndex:2,repeatCodewordPalindrome:true}};
}
function verify(prior){
 const p=Object.assign({},...prior.trim().split('\n').map(JSON.parse));
 if(p.C899.fixedEndsIndependentWholeWordSourceOrientationMinimaByRepeatIndex.join(',')!==',10,8,9'||p.C900.otherPhaseContracts.sourceBoundaryCircularEitherOrientation.join(',')!=='7,8,8,7')throw new Error('prior scope mismatch');
 const shortest=[null,null,null,null], shapes=[];
 for(let j=0;j<4;j++){
  if(j===0)continue;
  for(let m=6;m<=8;m++)if(lengths1(m,j).some(l=>condition(l,j,'linear'))){shortest[j]=m;break;}
 }
 const modes=['linear','source','output'];
 for(const mode of modes) shapes.push({mode,byRepeat:[0,1,2,3].map(j=>[6,7,8].map(m=>lengths1(m,j,2).filter(l=>condition(l,j,mode)).length))});
 if(shortest.join(',')!==',8,6,6'||JSON.stringify(shapes[0].byRepeat)!=='[[0,0,0],[0,0,0],[1,0,0],[3,0,0]]'||JSON.stringify(shapes[1].byRepeat)!=='[[3,3,0],[1,5,0],[1,5,0],[3,3,0]]'||JSON.stringify(shapes[1].byRepeat)!==JSON.stringify(shapes[2].byRepeat)) throw new Error('one silent shape mismatch');
 const nonMonotone=[8,9,10].map(m=>[m,lengths(m,2).filter(l=>condition(l,2,'linear')).length]);
 if(String(nonMonotone.flat())!=='8,1,9,0,10,3')throw new Error('incorrect exact length check');
 const ph=phaseOnly();
 if(ph[0].only!==0||ph[1].only===0||!ph[1].w)throw new Error('bad phase-only proof');
 const mir=mirrorToy();
 return [
  {C911:{oneSilentOtherType:true,linearMinimaByRepeatIndex:shortest,minimumOutputLengthAnyPhaseWithDistinctCodewords:6,actualCodebookKnown:false}},
  {C912:{oneSilentCodeLengthCap2:{examinedOutputLengths:[6,7,8],feasibleLengthVectors:shapes},actualPhaseKnown:false}},
  {C913:{nonemptyCodewordsFixedEndsRepeatThirdLengthAndFeasibleVectorCount:nonMonotone,minimumNotMonotoneInOutputLength:true}},
  {C914:{twoFiveBoundarySetsForcedToIntersectThroughOutputLength:9,phaseOnlyEnumeratedCounts:ph,minLengthWithMidCodeOnlyWitness:11,actualPhysicalCutKnown:false}},
  {C915:{relativeOutputMirrorCannotHelpDistinctCodewordsFixedEnds:true,smallArtificialChecks:mir.literalSmallExperimentChecks,smallArtificialEquivalences:mir.relativeOutputMirrorEqualities,actualOrientationKnown:false}},
  {C916:{allFourCommonCodewordsPalindromicExcludesWholeWordEqualityEvenIfNewCodewordIsNotPalindromic:true,smallArtificialChecks:mir.palindromicPrefixChecks,smallArtificialEquivalences:mir.palindromicPrefixEqualities}},
  {C917:{repeatCodewordMayBePalindromicWhenAnotherPrefixCodewordIsNot:mir.nonPalindromicOtherPrefixToy,actualCodewordKnown:false}}
 ];
}

for(const x of verify(b.toString('utf8')))console.log(JSON.stringify(x));
