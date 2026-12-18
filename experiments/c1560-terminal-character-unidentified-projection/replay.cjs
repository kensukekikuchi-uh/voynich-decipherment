'use strict';
// Two anonymous synthetic witnesses with the same selected aggregate projection.
function study(){
 // Artificial ID and symbolic suffix; the replay prints no token identities.
 const P=[];
 const label=t=>[t];
 const rows=n=>Array.from({length:n},()=>({}));
 const fill=(row,who,t)=>{for(const j of who)row[j]=label(t);};
 const token=(p,k,z='',end='a')=>{let n=((p-1)*29+k)*5+['','R','U','V','interior'].indexOf(z); const L='abcdefghijklmnopqrst'; const id=L[(n/400)|0]+L[((n/20)|0)%20]+L[n%20]; return {id,end};};
 function panel1(){
   const G=rows(29);
   let serial=0;const alphabet='abcdefghijklmnopqr';
   for(let k=0;k<24;k++) {
     const end=k===1?'b': k===7?'y':k>=5?alphabet[serial++]:'a';
     fill(G[k],['H','U','V'],token(1,k,'',end));
     if(k<4)G[k].V=label(token(1,k,'V',end));
     if(k===4)G[k].U=label(token(1,k,'U'));
   }
   fill(G[24],['H','V'],token(1,24));
   G[25].H=label(token(1,25));G[26].V=label(token(1,26));
   G[27].U=[token(1,27,'interior'),token(1,27)];
   return G;
 }
 function panel2(){
   const G=rows(24);
   for(let k=0;k<18;k++) {
     fill(G[k],['H','R','U','V'],token(2,k));
     if(k<6)G[k].V=label(token(2,k,'V'));
     else if(k<10)G[k].R=label(token(2,k,'R'));
   }
   G[18].H=[token(2,18,'interior'),token(2,18)];G[19].H=label(token(2,19));
   G[20].R=label(token(2,20));G[21].R=label(token(2,21));G[22].U=label(token(2,22));
   G[23].V=[token(2,23,'interior','y'),token(2,23)];
   return G;
 }
 function panel3(){
   const G=rows(10);
   for(let k=0;k<6;k++) {
     fill(G[k],['H','U','V'],token(3,k));
     if(k<2)G[k].V=[token(3,k,'interior'),token(3,k,'V')];
     else if(k===2)G[k].V=label(token(3,k,'V'));
     else if(k===3)G[k].U=label(token(3,k,'U'));
   }
   fill(G[6],['H','V'],token(3,6)); G[6].V=label(token(3,6,'V'));
   for(const k of [7,8])G[k].H=[token(3,k,'interior'),token(3,k)];
   return G;
 }
 const key=x=>x.id+x.end,whole=l=>l.map(key).join('.'),flat=l=>l.map(key).join(''),terminal=l=>l[l.length-1];
 function analyze(P){
   const words={H:new Set(),V:new Set()}, labelsV=new Set(), longY={H:new Set(),V:new Set()};
   const panels=P.map(G=>{
     const O={records:[0,0,0,0,0],H:0,V:0,pairedHV:0,allPairs:0,letterDisagreePairs:0,boundaryOnlyPairs:0,
       multiSites:0,compMultiSites:0,pairsWithMulti:0,terminalWordDiffHV:0,terminalCharacterDiffHV:0};
     for(const site of G){
       const W=Object.values(site);O.records[W.length]++;
       if(site.H)O.H++;if(site.V){O.V++;labelsV.add(whole(site.V));}
       for(const j of ['H','V'])if(site[j])for(const w of site[j]){
         words[j].add(key(w));if(w.end==='y'&&key(w).length>=3)longY[j].add(key(w));
       }
       if(W.some(w=>w.length>1)){O.multiSites++;if(W.length>1)O.compMultiSites++;}
       if(site.H&&site.V){
         const h=terminal(site.H),v=terminal(site.V);O.pairedHV++;
         O.terminalWordDiffHV+=Number(key(h)!==key(v));O.terminalCharacterDiffHV+=Number(h.end!==v.end);
       }
       for(let j=0;j<W.length;j++)for(let k=j+1;k<W.length;k++){
         O.allPairs++;O.letterDisagreePairs+=Number(flat(W[j])!==flat(W[k]));
         O.boundaryOnlyPairs+=Number(flat(W[j])===flat(W[k])&&whole(W[j])!==whole(W[k]));
         O.pairsWithMulti+=Number(W[j].length>1||W[k].length>1);
       }
     }return O;
   });
   return {panels,distinctVWhole:labelsV.size,allWordTypes:[words.H.size,words.V.size,new Set([...words.H,...words.V]).size],artificialYTypes:[longY.H.size,longY.V.size]};
 }
 const standard=[panel1(),panel2(),panel3()];
 const shifted=JSON.parse(JSON.stringify(standard));
 const left=terminal(shifted[0][0].V),right=terminal(shifted[0][1].V);
 [left.end,right.end]=[right.end,left.end];
 const marginals=P=>P.map(G=>['H','V'].map(j=>G.flatMap(site=>site[j]?[terminal(site[j]).end]:[]).sort().join('')));
 const aMarg=marginals(standard),bMarg=marginals(shifted);
 const a=analyze(standard),b=analyze(shifted);
 const strip=x=>({...x,panels:x.panels.map(({terminalCharacterDiffHV,...z})=>z)});
 return {base:a,contrast:b,sameFixedProjection:JSON.stringify(strip(a))===JSON.stringify(strip(b)),
   samePanelWitnessEndMarginals:JSON.stringify(aMarg)===JSON.stringify(bMarg),
   artificialEndVocabulary:new Set(aMarg.flat().join('').split('')).size,actualHistoricalUnitsCountObserved:false};
}
console.log(JSON.stringify(study()));
