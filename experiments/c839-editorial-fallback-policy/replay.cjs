'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
function pin(p,h){
 const b=fs.readFileSync(p);
 if(crypto.createHash('sha256').update(b).digest('hex')!==h)throw Error('old aperture SHA');
 return String(b);
}
if(process.argv.length!==4)throw Error('fixed earlier result and static wrapper required');
const old=JSON.parse(pin(process.argv[2],'a2e5b0cc8f9c56cec03b6592fc2f0ccb54b7007cfe5872767c34d25ae2d32f14'));
pin(process.argv[3],'16d0feb1d07ee683a81f1d8ebe5bf9abc3be160be058d5c7f5ba0da30a0340d2');
const same=(x,y)=>JSON.stringify(x)===JSON.stringify(y),keys=n=>Array.from({length:n},(_,i)=>i);
const directions=['H>V','V>H'];
const C839={},C840={},C841={};
function bucket(t,f){return t?(f?1:0):(f?2:3);}
function encode(xs,ft,ff){
 const v=[0,0,0,0,0];
 for(const a of xs){v[bucket(ft(a),ff(a))]++;v[4]+=ff(a);}
 return v;
}
for(const ed of directions){
 const unit=old.c341['2'][ed],L=unit.L.exposed,E=unit.E.exposed,cap=unit.denominators[3],N=unit.denominators[1];
 if(N!==44||E[0]+E[1]-L[0]-L[1]!==1)throw Error('two-word exposure gate');
 const newNonempty=L[3]-E[3],conversions=E[1]-L[1]-1;
 const stagedLower=L[4]+newNonempty-1,stagedUpper=E[4]-conversions;
 C839[ed]={exposed:N,sameNumberReturned:[L[0]+L[1],E[0]+E[1]],
  uniquelyReturnedSameNumber:[L[0],L[0]+1],allBagRuleUniqueTrueCount:E[0],
  anonymousWrongCandidateRowPairBounds:[stagedLower,stagedUpper],oldLiteralUniqueTrueBecomingAmbiguousWithFullBagRuleAtLeast:conversions};
 const ans={};
 for(const nm of ['oldWrongOnlyToNewTrueWithRival','oldEmptyToNewUniqueTrue','oldEmptyToNewTrueWithRival']){
  const alpha=+(nm==='oldEmptyToNewUniqueTrue'),gamma=+(nm==='oldWrongOnlyToNewTrueWithRival');
  const beta=1-alpha-gamma,cn=conversions+alpha,baseWrong=L[4]+newNonempty-alpha,capWrong=E[4]-cn;
  const types=[];
  for(const [i,n] of [
   ['L unique becomes E ambiguous',cn],['L unique remains unique',L[0]-cn],
   ['L ambiguous stays ambiguous',L[1]],['L wrong gains truth',gamma],['L wrong remains wrong',L[2]-gamma],
   ['L empty gains unique',alpha],['L empty gains ambiguous',beta],
   ['L empty gains wrong',newNonempty-alpha-beta],['L empty remains empty',E[3]]]){
   if(n<0)throw Error('invalid anonymous states');keys(n).forEach(()=>types.push(i));
  }
  function counts(stagedFalsePairs){
   const rows=types.map(name=>({name,open:name.startsWith('L empty'),
      Lt:name.startsWith('L unique')||name.startsWith('L ambiguous'),
      Et:name.includes('unique')||name.includes('ambiguous')||name.includes('gains truth'),
      Lf:+(name.startsWith('L ambiguous')||name.startsWith('L wrong'))}));
   const falseOld=L[4]-rows.reduce((n,r)=>n+r.Lf,0);
   rows.find(x=>x.Lf>0).Lf+=falseOld;
   for(const x of rows)x.Ef=x.Lf+
    +(x.name==='L unique becomes E ambiguous'||x.name==='L empty gains ambiguous'||x.name==='L empty gains wrong');
   const leftover=E[4]-rows.reduce((n,r)=>n+r.Ef,0),spread=stagedFalsePairs-baseWrong;
   rows.find(x=>x.open&&x.Ef>0).Ef+=spread;
   rows.find(x=>!x.open&&x.Ef>0).Ef+=leftover-spread;
   if(rows.some(x=>x.Lf+(+x.Lt)>cap||x.Ef+(+x.Et)>cap||x.Lf>x.Ef||x.Lt&&!x.Et))throw Error('synthetic row unions');
   const L0=encode(rows,x=>x.Lt,x=>x.Lf),E0=encode(rows,x=>x.Et,x=>x.Ef);
   const result=encode(rows,x=>x.open?x.Et:x.Lt,x=>x.open?x.Ef:x.Lf);
   if(!same(L0,L)||!same(E0,E)||result[4]!==stagedFalsePairs||
    result[0]!==L[0]+alpha||result[0]+result[1]!==L[0]+L[1]+alpha+beta||
    result[2]!==E[2]+gamma||result[3]!==E[3])throw Error('stage proof fixture');
   return result;
  }
  for(let f=baseWrong;f<=capWrong;f++)counts(f);
  ans[nm]={uniqueTrue: L[0]+alpha,anyTrue:L[0]+L[1]+alpha+beta,
    wrongOnlyQueryCount:E[2]+gamma,oldLiteralUniqueNowAmbiguousUnderAllE:cn,
    possibleAnonymousWrongRowsSum:[baseWrong,capWrong]};
 }
 C840[ed]=ans;
 const a=old.c341['4'][ed],L4=a.L.exposed,D=old.c342[ed],E1=D.E1.exposed;
 if(a.denominators[1]!==22||D.exposure[1]!==22||D.E1.all[4]!==0||L4[1]||L4[2]||L4[4]||E1[1]||E1[2]||E1[4])
  throw Error('four-word fixed cohort');
 C841[ed]={exposedQueries:22,literalNonemptyAlreadyExactlyEqualToE1:L4[0],
 fallbackQueriesNeedingE1:L4[3],recoveriesAmongFallback:E1[0]-L4[0],emptyAfterFallback:E1[3],
 preservedFullProcedureCandidateRowSetForEveryQuery:true};
}
for(const x of [{C839},{C840},{C841,notAClaimAboutCandidateWindowIdentityOrRuntime:true,
 originalSourcesRead:false,independentlyVerifiedManuscriptReadings:0}])console.log(JSON.stringify(x));
