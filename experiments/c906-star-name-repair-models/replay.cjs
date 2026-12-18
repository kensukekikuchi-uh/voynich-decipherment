'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),pin='287065be07f865bbc5278dd1d4ba4607dc532a09710523b8be8a5c8dcc540fc2';
if(process.argv.length!==3) throw new Error('pass exact old expected');
const b=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(b).digest('hex')!==pin)throw new Error('old aggregate hash mismatch');
function pop(x){return x?1+pop(x&(x-1)):0;}
function uniq(x){return [...new Set(x)];}
function pieces(T,n,B){
 if(n===0)return T.length===0?[[]]:[];
 if(T.length<n||T.length>n*B)return [];
 const out=[];for(let x=1;x<=B&&x<=T.length;x++)for(const q of pieces(T.slice(x),n-1,B))out.push([T.slice(0,x),...q]);return out;
}
function assign(seq,parts){
 const m=new Map;
 for(let i=0;i<seq.length;i++){
  const s=seq[i],f=parts[i];
  if(m.has(s)&&m.get(s)!==f)return null;
  m.set(s,f);
 }
 const v=[...m.values()];
 return uniq(v).length===v.length?m:null;
}
function merge(a,b){
 const m=new Map(a);
 for(const [k,v] of b){
  if(m.has(k)&&m.get(k)!==v)return false; m.set(k,v);
 }
 return uniq([...m.values()]).length===m.size;
}
function edits(T,j,opposite){
 let out=Infinity;
 let H=[0,1,2,3,j], V=[0,1,2,3,4];
 const t=new Map;
 function maps(a){const k=a.join(',');if(!t.has(k))t.set(k,pieces(T,a.length,2).map(p=>assign(a,p)).filter(Boolean));return t.get(k);}
 for(const [h,v] of opposite?[[H,[...V].reverse()],[[...H].reverse(),V]]:[[H,V],[[...H].reverse(),[...V].reverse()]]){
   for(let a=1;a<32;a++)for(let b=1;b<32;b++){
    const d=10-pop(a)-pop(b);
    if(d>=out)continue;
    const A=h.filter((_,i)=>a>>i&1),B=v.filter((_,i)=>b>>i&1);
    if(maps(A).some(m=>maps(B).some(n=>merge(m,n))))out=d;
   }
 }
 return Number.isFinite(out)?out:null;
}
function orderlessPartitions(T,B){
 const P=pieces(T,5,B);
 const H=P.filter(p=>uniq(p).length===4);
 const V=P.filter(p=>uniq(p).length===5);
 return {H:H.length,V:V.length,compatiblePairs:H.reduce((s,a)=>s+V.filter(b=>a.every(x=>b.includes(x))).length,0)};
}
function necessaryAnagrams(T,B){
 const res=[];
 for(let l=2;l<=B&&2*l<=T.length;l++){
  for(let i=0;i+l<=T.length;i++){
   const a=T.slice(i,i+l), f=[...a].sort().join('');
   if(uniq(a).length<2)continue;
   for(let j=i+l;j+l<=T.length;j++)if(T.slice(j,j+l)===a)
    for(let k=0;k+l<=T.length;k++){
      const b=T.slice(k,k+l);
      if(b!==a&&[...b].sort().join('')===f)res.push([i,j,k,l]);
    }
  }
 }
 return res;
}
function verify(prev){
 const z=Object.assign({},...prev.trim().split('\n').map(JSON.parse));
 if(z.C903.illustrativeTargets.map(x=>x.illustrativeLiteral).join(',')!=='taurus,pleiades'||!z.C904.onlyOneOmissionAcrossTwoFormsIsInsufficientForTheseIllustrations)throw new Error('scope mismatch');
 const matrix=['taurus','pleiades'].map(T=>({
  illustrativeLiteral:T,sameLinearDirectionByRepeatIndex:[0,1,2,3].map(j=>edits(T,j,false)),
  strictlyOppositeLinearDirectionsByRepeatIndex:[0,1,2,3].map(j=>edits(T,j,true))
 }));
 if(String(matrix[0].strictlyOppositeLinearDirectionsByRepeatIndex)!=='3,3,3,'||matrix[1].strictlyOppositeLinearDirectionsByRepeatIndex.some(x=>x!==null)||matrix.some(m=>m.sameLinearDirectionByRepeatIndex.some(x=>x!==2)))throw new Error('direction matrix mismatch');
 const example=orderlessPartitions('aaababc',2),compatible=orderlessPartitions('abbacab',2);
 if(example.compatiblePairs!==0||example.H===0||example.V===0||!necessaryAnagrams('aaababc',2).length||compatible.compatiblePairs===0)throw new Error('arbitrary reordering criterion mismatch');
 const matchingShapes=['taurus','pleiades'].map(T=>({illustrativeLiteral:T,afterBothTerminalOmissions:pieces(T,4,2).filter(v=>uniq(v).length===4).length,afterHarmonizingToAllDistinctVariant:pieces(T,5,2).filter(v=>uniq(v).length===5).length}));
 return [
   {C906:{minimumPositionalOmissionsByLiteralAndRelativeOrientation:matrix,actualHistoricalTargetOrDirectionKnown:false}},
   {C907:{conditionalArbitraryOrderCriterion:'a four-element distinct-codeword set derived from a five-chunk partition with one repeat is contained in a five-element distinct-codeword set derived from another exact partition',compatibleArtificialExample:compatible}},
   {C908:{arbitraryOrderOutputLengthMinima:{outputAlphabetAtLeast3:7,binary:8},proofAtSevenRequiresThreeDistinctSingletonCodewords:true}},
   {C909:{artificialNecessarySubstringAnagramCounterexample:{length:7,hasDisjointRepeatAndDistinctAnagram:true,havingSeparateShapePartitions:example,abstractTarget:'aaababc'},actualTargetKnown:false}},
   {C910:{differentNormalizationTemplateCounts:matchingShapes,realReferentPreferenceEstablished:false}}
 ];
}

for(const r of verify(b.toString('utf8')))console.log(JSON.stringify(r));
