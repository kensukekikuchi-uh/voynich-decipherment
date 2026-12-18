'use strict';
const N=3, U=(1<<(N*N))-1;
const bit=(i,j)=>1<<(i*N+j);
const pc=x=>{let n=0;for(;x;x&=x-1)n++;return n;};
const opts=[];
function build(i,used,mask){
 if(i===N){opts.push(mask);return;}
 build(i+1,used,mask);
 for(let j=0;j<N;j++)if(!(used>>j&1))build(i+1,used|1<<j,mask|bit(i,j));
}
build(0,0,0);
const size=(G,S=0,F=0)=>Math.max(...opts.filter(m=>(m&G)===m&&(m&S)===S&&!(m&F)).map(pc));
function endpoints(S){
 let l=0,r=0;for(let i=0;i<N;i++)for(let j=0;j<N;j++)if(S&bit(i,j)){l|=1<<i;r|=1<<j;}return [l,r];
}
function residual(G,S,F){
 const [l,r]=endpoints(S);let A=0;
 for(let i=0;i<N;i++)if(!(l>>i&1))for(let j=0;j<N;j++)if(!(r>>j&1))A|=bit(i,j);
 return [G&A&~F,l,r];
}
function deficiency(R,l){
 let d=0;
 for(let S=0;S<1<<N;S++)if(!(S&l)){
   let t=0;for(let i=0;i<N;i++)if(S>>i&1)for(let j=0;j<N;j++)if(R&bit(i,j))t|=1<<j;
   d=Math.max(d,pc(S)-pc(t));
 }
 return d;
}
let signed=0,positiveReleases=0,negativeReleases=0;
for(let G=0;G<=U;G++){
 const max=size(G);
 for(const S of opts)if((S&G)===S){
  const ff=[0];for(let t=0;t<N*N;t++)if((G>>t&1)&&!(S>>t&1))ff.push(1<<t);
  for(const F of ff){
   const [R,l]=residual(G,S,F),n=N-pc(l),ss=size(G,S,F);
   if(ss!==pc(S)+size(R)||n-size(R)!==deficiency(R,l)|| (ss===max)!==(deficiency(R,l)<=N-max))throw Error('capacity');
   for(let t=0;t<N*N;t++)if(S>>t&1){
    const up=size(G,S^(1<<t),F)-ss;if(up<0||up>1)throw Error('positive release sensitivity');positiveReleases++;
   }
   if(F){const up=size(G,S,0)-ss;if(up<0||up>1)throw Error('negative release sensitivity');negativeReleases++;}
   signed++;
  }
 }
}
const cycle=bit(0,0)|bit(0,1)|bit(1,1)|bit(1,2)|bit(2,2)|bit(2,0), s1=bit(0,0),s2=bit(1,2);
const out={
 C1461:{constrainedMaximum:'|S|+maximum matching after removing endpoints of S and prohibited edges',artificialSignedConstraintsChecked:signed},
 C1462:{maxBefore:size(cycle),individually:[size(cycle,s1),size(cycle,s2)],together:size(cycle,s1|s2),withoutAnyReusedEndpoint:true},
 C1463:{necessaryAndSufficient:'residual Hall deficiency <= original left size minus original maximum',archivedIllustrativeDeficiencyByOldScope:{VIT:1,other:0}},
 C1464:{oneAdmissibleAnswerRetractionCanRaiseMaximumByAtMost:1,positiveCasesChecked:positiveReleases,negativeCasesChecked:negativeReleases},
 C1465:{noHistoricalConstraintsAdjudicated:true,independentPositionAndTargetGoldRequired:true,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));
