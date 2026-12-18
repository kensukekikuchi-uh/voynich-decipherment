"use strict";
function run(){
 const alpha='abcdefghijklmnopqrstuvwxy',shared=Array.from({length:36},(_,i)=>(i<18?'q':'r')+alpha[i%18]);
 const h0=['aaz',...[...alpha.slice(0,21)].map(c=>'aaaaab'+c)],v0=['aaaaaz','aabbaz',...[...alpha.slice(0,17)].map(c=>'aacaa'+c)];
 const h1=[...[...alpha.slice(0,22)].map(c=>'bbc'+c)],v1=['bbz',...[...alpha.slice(0,18)].map(c=>'dcc'+c)];
 function score(H,V,k){
  const intersects=H.filter(x=>V.includes(x)).length,short=X=>X.filter(x=>x.length>=3&&x.endsWith('z'));
  const count=(X,Y)=>short(X).reduce((s,x)=>s+Y.filter(y=>y.length>x.length&&y.length<=x.length+3&&y.startsWith(x.slice(0,-1))).length,0);
  const info={sharedShortType:k,pools:[H.length,V.length,intersects],shortTypes:[short(H).length,short(V).length],within:[count(H,H),count(V,V)],cross:[count(H,V),count(V,H)]};
  if(info.pools.join()!=='58,55,36'||info.shortTypes.join()!=='1,2'||info.within.join()!=='0,0')throw Error('bad fixture');
  return info;
 }
const no=score([...shared,...h0],[...shared,...v0],0),sh=[...shared.slice(0,35),'aaz'],yes=score([...sh,...h1],[...sh,...v1],1);
return {orderedTypePairUpperByShortOverlap:[40,22],numberOfShortTypesThatCouldGainAPartnerByPooling:[3,1],inventedWitnesses:[no,yes],actualCrossEditionPartnerObserved:false};
}
console.log(JSON.stringify(run()));
