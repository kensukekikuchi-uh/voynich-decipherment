'use strict';
// Arithmetic bounds and source-free artificial witnesses; no manuscript input.
function compare(){
 const b=22, positions=29;
 function fixture(m,upper){
   const omitH=new Set([7,8,9]);
   const omitV=new Set(m===1?[7,10,11]:[7,8,10]);
   const F=Array(b),G=Array(b), commonD=[],hOnlyD=[],vOnlyD=[],bothMissing=[];
   let a=0;for(let d=0;d<b;d++)if(!omitH.has(d))F[d]=a++;
   let z=19;for(const d of omitH)F[d]=z++;
   for(let d=0;d<b;d++) {
     const h=!omitH.has(d),v=!omitV.has(d);
     if(h&&v)commonD.push(d);
     else if(h)hOnlyD.push(d);
     else if(v)vOnlyD.push(d);
     else bothMissing.push(d);
   }
   for(const d of commonD)G[d]=F[d];
   for(let j=0;j<vOnlyD.length;j++)G[vOnlyD[j]]=F[hOnlyD[j]];
   const unusedOutside=new Set([19,20,21]);
   if(!upper)for(const d of bothMissing){G[d]=F[d];unusedOutside.delete(G[d]);}
   for(const [i,d] of [...omitV].filter(d=>G[d]===undefined).entries())G[d]=upper?22+i:[...unusedOutside][i];
   const C=[12,13,14,15,16];
   if(upper){const copy=G.slice();for(let i=0;i<C.length;i++)G[C[i]]=copy[C[(i+1)%C.length]];}
   const H=Array.from({length:positions},(_,k)=>omitH.has(k)?null:F[k%b]);
   const V=Array.from({length:positions},(_,k)=>omitV.has(k)?null:G[k%b]);
   const chosenUOnly=7;
   const U=H.map((h,k)=>{
     const v=V[k];
     if(m===1&&h===null&&v===null)return null;
     if(m===1&&(h===null||v===null))return k===8?(h??v):null;
     if(m===2&&h===null&&v===null)return k===chosenUOnly?19:null;
     if(m===2&&(h===null||v===null||k===0))return null;
     return (!upper&&C.includes(k))? (h+1)%19 : h;
   });
   const census=[0,0,0,0];let pairs=0,disagreementPairs=0,disagreementSites=0;
   for(let k=0;k<positions;k++){
     const w=[H[k],V[k],U[k]].filter(x=>x!==null);census[w.length]++;pairs+=w.length*(w.length-1)/2;
     disagreementSites+=Number(new Set(w).size>1);
     for(let a=0;a<w.length;a++)for(let c=a+1;c<w.length;c++)disagreementPairs+=Number(w[a]!==w[c]);
   }
   return {m,upper,witnessSize:[H,V,U].map(x=>x.filter(z=>z!==null).length),
     census,totalWitnessPairs:pairs,disagreeingWitnessPairs:disagreementPairs,disagreementSites,
     hVJoint:H.filter((x,k)=>x!==null&&V[k]!==null).length,
     hVAgree:H.filter((x,k)=>x!==null&&x===V[k]).length,
     allowedUnitNames:[new Set(H.filter(x=>x!==null)).size,new Set(V.filter(x=>x!==null)).size,new Set([...H,...V].filter(x=>x!==null)).size],
     injective:[new Set(F).size,new Set(G).size],
     mapDistance:F.filter((x,i)=>x!==G[i]).length,
     commonResidueDifferences:commonD.filter(d=>F[d]!==G[d]).length,
     repeatedResidueDifferences:[0,1,2,3,4,5,6].filter(d=>F[d]!==G[d]).length};
 }
 const bounds=[1,2].map(m=>({m,uniquePerWitness:3-m,commonObservedResidues:16+m,
   minimumDifferences:2*(3-m),maximumDifferences:2*(3-m)+5+m,maximumRepeatedDifferences:2}));
 const fixtures=[1,2].flatMap(m=>[false,true].map(z=>fixture(m,z)));
 return {bounds,fixtures,actualGlyphReadings:0};
}
console.log(JSON.stringify(compare()));
