'use strict';
const audit=(function auditOrientation(){
 function add(m,n,s,t){if(m.has(s)&&m.get(s)!==t||n.has(t)&&n.get(t)!==s)return false;m.set(s,t);n.set(t,s);return true;}
 function partial(wins,rev){
  const m=new Map,n=new Map;
  for(const {source,target} of wins){
    if(source.length!==target.length)throw Error('unsafe anchor framing');
    for(let i=0;i<target.length;i++){const t=target[i];if(t===null)continue;
       if(!add(m,n,source[rev?source.length-1-i:i],t))return null;}
  }
  return m;
 }
 function xorWitness(wins){
  const m=new Map,n=new Map;
  for(const {source,target} of wins)for(let i=0;i<source.length;i++){
    if(target[i]===null)continue;
    if(!add(m,n,source[i],source[source.length-1-i]))return true;
  }return false;
 }
 let state=0x4650468;
 const rnd=n=>(state^=state<<13,state^=state>>>17,state^=state<<5,(state>>>0)%n);
 let provenCases=0,both=0,symmetryBroken=0,inconsistent=0;
 for(let trial=0;trial<1200;trial++){
  const dir=rnd(2),wins=Array.from({length:1+rnd(5)},()=>{const source=Array.from({length:1+rnd(6)},()=>rnd(5));
    const target=(dir?source.slice().reverse():source).map(s=>rnd(4)?s+11:null);
    return{source,target};});
  if(trial%5===0)wins[0].target[0]=30;
  const f=Boolean(partial(wins,0)),r=Boolean(partial(wins,1)),w=xorWitness(wins);
  if(f||r){if((f!==r)!==w)throw Error("mirror XOR mismatch");provenCases++;if(f&&r)both++;else symmetryBroken++;}
  else inconsistent++;
 }
 const show1=[{source:[0,1],target:[4,5]},{source:[0,2],target:[4,6]}];
 const show2=[{source:[0,0,1],target:[4,4,null]}];
 const show3=[{source:[0,0],target:[4,5]}];
 if(!xorWitness(show1)||!partial(show1,0)||partial(show1,1)||!xorWitness(show2)||!partial(show2,0)||partial(show2,1)||
    xorWitness(show3)||partial(show3,0)||partial(show3,1))throw Error("exact orientation edge fixtures failed");
 const pop=x=>{let z=0;while(x){x&=x-1;z++;}return z;};
 function graphClaim(N,edges,loops){
  const ones=pop(loops);const canEdge=(s)=>edges.some(e=>(e&s)===e);
  if(ones>=2)return [2,2];
  if(ones===1)return canEdge(((1<<N)-1)^loops)?[3,3]:[null,null];
  const triple=Array.from({length:1<<N},(_,m)=>m).some(m=>pop(m)===3&&edges.filter(e=>(e&m)===e).length===3);
  const matching=edges.some((a,i)=>edges.slice(i+1).some(b=>!(a&b)));
  const adaptive=Array.from({length:N},(_,i)=>1<<i).some(a=>edges.filter(x=>x&a).length>=2&&edges.some(x=>!(x&a)));
  return [triple?3:matching?4:null,adaptive?3:matching?4:null];
 }
 function checkGraph(N,edges,loops){
   const identified=s=>Boolean(s&loops)||edges.some(e=>(e&s)===e),U=(1<<N)-1;
   let fixed=null,adaptive=null;
   for(let m=1;m<=U;++m){
      if(!identified(m))continue;
      let yes=true;for(let i=0;i<N;i++)if(m&(1<<i)&&!identified(m^(1<<i)))yes=false;
      if(yes)fixed=fixed===null?pop(m):Math.min(fixed,pop(m));
   }
   function win(s,l,h){
     if(identified(s))return true;if(h===0)return false;
     for(let i=0;i<N;i++){
       const q=1<<i;
       if((s|l)&q)continue;
       if(win(s|q,l,h-1)&&(l||win(s,q,h-1)))return true;
     }return false;
   }
   for(let d=1;d<=N;d++)if(win(0,0,d)){adaptive=d;break;}
   if(JSON.stringify([fixed,adaptive])!==JSON.stringify(graphClaim(N,edges,loops)))throw Error("design graph case disagrees");
   return [fixed,adaptive];
 }
 let graphs=0;
 for(let N=1;N<=5;N++){
  const possible=[];for(let a=1;a<N;a++)for(let b=0;b<a;b++)possible.push((1<<a)|(1<<b));
  for(let m=0;m<(1<<possible.length);m++){
    const es=possible.filter((_,j)=>m&(1<<j));
    for(let loops=0;loops<(1<<N);loops++){checkGraph(N,es,loops);graphs++;}
  }
 }
 const p=checkGraph(4,[3,6,12],0);if(p.join()!=="4,3")throw Error('four-path example');
 // Realize the abstract path as four synthetic ordered windows of one injective model.
 const sourcePath=[[0,1],[0,3,4,2],[3,6,7,5],[6,8]];
 const pathWindows=sourcePath.map(source=>({source,target:source.map(t=>t+20)}));
 for(let i=0;i<4;i++)for(let j=0;j<i;j++){
   const a=[pathWindows[i],pathWindows[j]];
   if(!partial(a,0)||Boolean(partial(a,1))!==(i-j!==1))throw Error('synthetic ordered path windows do not realize the intended conflict graph');
 }
 function formula(regions){
   const states=regions.map(R=>[partial(R,0),partial(R,1)]),clauses=[];
   for(let i=0;i<states.length;i++)for(let j=0;j<2;j++){
    const a=2*i+j,F=states[i][j];
    if(F===null){clauses.push([a^1,a^1]);continue;}
    for(let r=0;r<i;r++)for(let s=0;s<2;s++){
       const G=states[r][s];if(G===null)continue;
       const m=new Map,n=new Map;
       for(const [x,y] of F)add(m,n,x,y);
       for(const [x,y] of G)if(!add(m,n,x,y)){clauses.push([a^1,(2*r+s)^1]);break;}
    }
   }
   return clauses;
 }
 function sat(N,L){
   const graph=Array.from({length:2*N},()=>[]),rev=graph.map(()=>[]);
   for(const [a,b] of L){graph[a^1].push(b);rev[b].push(a^1);graph[b^1].push(a);rev[a].push(b^1);}
   const seen=graph.map(()=>false),finish=[];
   function visit(u){if(seen[u])return;seen[u]=true;for(const v of graph[u])visit(v);finish.push(u);}
   for(let u=0;u<2*N;u++)visit(u);
   const c=graph.map(()=>-1);
   function label(u,t){if(c[u]!==-1)return;c[u]=t;for(const v of rev[u])label(v,t);}
   let t=0;while(finish.length){const u=finish.pop();if(c[u]===-1)label(u,t++);}
   for(let i=0;i<N;i++)if(c[2*i]===c[2*i+1])return false;
   return true;
 }
 function regionCheck(R){
   const N=R.length,L=formula(R),valid=[];
   for(let m=0;m<(1<<N);m++){
     const M=new Map,I=new Map;let good=true;
     for(let r=0;r<N&&good;r++){
       const p=partial(R[r],(m>>r)&1);
       if(p===null){good=false;break;}
       for(const [s,t] of p)if(!add(M,I,s,t)){good=false;break;}
     }
     if(good)valid.push(m);
   }
   if(sat(N,L)!==Boolean(valid.length))throw Error('global SAT mismatch');
   const allowed=R.map((_,r)=>[0,1].filter(v=>sat(N,[...L,[2*r+v,2*r+v]])));
   if(allowed.some((o,r)=>o.some(v=>!valid.some(m=>(m>>r&1)===v))||
    valid.some(m=>!o.includes((m>>r)&1))))throw Error('allowed orientation SAT mismatch');
   const global=[0,1].filter(d=>sat(N,[...L,...R.map((_,r)=>[2*r+d,2*r+d])]));
   if(global.join()!==[0,1].filter(d=>valid.includes(d?((1<<N)-1):0)).join())throw Error('uniform orientation SAT mismatch');
   return {compatibleOrientationVectors:valid.length,uniformOrientationCount:global.length,
     onlyMixed:valid.length>0&&global.length===0};
 }
 let regions=0,mixed=0,unsat=0;
 for(let i=0;i<800;i++){
  const N=1+rnd(6),R=Array.from({length:N},()=>{const dir=rnd(2);
   return Array.from({length:1+rnd(3)},()=>{const source=Array.from({length:1+rnd(5)},()=>rnd(5));
    const target=(dir?source.slice().reverse():source).map(x=>rnd(3)?x+8:null);return{source,target};});});
  if(i%7===0) R[0][0].target[0]=30;
  const a=regionCheck(R);regions++;if(a.onlyMixed)mixed++;if(!a.compatibleOrientationVectors)unsat++;
 }
 const mixedFixture=regionCheck([[{source:[0,1],target:[10,11]}],[{source:[0,2],target:[12,10]}]]);
 if(!mixedFixture.onlyMixed||mixedFixture.compatibleOrientationVectors!==1)throw Error('synthetic mixed-only fixture');
 // A three-region odd cycle: a fixed target label is admitted at one known slot per edge endpoint.
 const incident=[[],[],[]],edges=[[0,1],[0,2],[1,2]];
 edges.forEach(([i,j],e)=>{
   const x=2*e,y=x+1,t=20+e;
   incident[i].push([x,y,t]);incident[j].push([y,x,t]);
 });
 const odd=incident.map(A=>[{
   source:[...A.map(a=>a[0]),...A.map(a=>a[1]).reverse()],
   target:[...A.map(a=>a[2]),...Array(A.length).fill(null)]
 }]);
 const alone=odd.map(R=>regionCheck([R]).compatibleOrientationVectors);
 const pair=[0,1,2].map(i=>regionCheck(odd.filter((_,j)=>j!==i)).compatibleOrientationVectors);
 const all=regionCheck(odd).compatibleOrientationVectors;
 if(alone.join()!=='2,2,2'||pair.join()!=='2,2,2'||all!==0)throw Error("odd cycle pairwise counterexample");
 return {c465C467Synthetic:{cases:1200,atLeastOneConsistentOrientation:provenCases,both,one:symmetryBroken,neither:inconsistent,
   fullWindowSynthetic:[1,0],partialTwoPositionsSynthetic:[1,0],noCompanionEvenIfMirrorHarmless:[0,0]},
 c466Synthetic:{enumeratedGraphsAndSingletonSets:graphs,pathFourVertices:{fixed:p[0],adaptive:p[1]}},
 c468Synthetic:{cases:regions,onlyMixed:mixed,incompatible:unsat,mixedFixture},
 c469Synthetic:{locallyCompatibleDirectionCounts:alone,pairwiseCompatibleDirectionCounts:pair,jointlyCompatibleDirectionCount:all}};
});
console.log(JSON.stringify({...audit(),historicalDataRead:false,genuineOrderedAnchorsObserved:0}));
