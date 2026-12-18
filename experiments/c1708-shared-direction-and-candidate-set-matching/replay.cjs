'use strict';
const dirs=['L','R'];
const known=[{L:['u2','sA'],R:['u3','sA'],G:['u2']},{L:['u4','sB'],R:['u5','sB'],G:['u5']}];
const knownTest=y=>{
 const sites=known.map((s,i)=>dirs.filter(d=>s[d].includes(y[i])));
 return {allowedDirectionsBySite:sites,commonDirs:dirs.filter(d=>sites.every(s=>s.includes(d))),geometryPass:known.every((s,i)=>s.G.includes(y[i]))};
};
const sites=Array.from({length:3},(_,i)=>({L:['a','c'],R:['b','c'],G:['g'+i],y:'y'+i}));
function exists(data,key,anchor={}){
 const options=new Map(), owner=new Map(Object.entries(anchor).map(([x,y])=>[y,x]));
 if(owner.size!==Object.keys(anchor).length)throw Error('not an injection');
 for(const row of data){
   const good=row[key].filter(c=>(!owner.has(c)||owner.get(c)===row.y)&&(!Object.hasOwn(anchor,row.y)||anchor[row.y]===c));
   options.set(row.y,options.has(row.y)?options.get(row.y).filter(c=>good.includes(c)):good);
 }
 const labels=[...options];
 const can=(i,used)=>i===labels.length||labels[i][1].some(c=>!used.has(c)&&can(i+1,new Set([...used,c])));
 return can(0,new Set());
}
const twoAndThree={allPairsBoth:sites.every((_,i)=>dirs.every(d=>exists(sites.filter((_,j)=>j!==i),d))),threeDirections:dirs.filter(d=>exists(sites,d)),geometryAll:exists(sites,'G'),liberalSwitchCanFit:exists(sites.map(s=>({...s,S:[...new Set(s.L.concat(s.R))]})),'S'),reservedSingleAvailable:exists(sites.slice(0,2),'L',{other:'a'}),fixedCodeForItsLabelFits:exists(sites.slice(0,2),'L',{y0:'a'})};
if(twoAndThree.threeDirections.length!==0||!twoAndThree.allPairsBoth||!twoAndThree.liberalSwitchCanFit)throw Error('not the intended counterexample');
console.log(JSON.stringify({knownGeometricFixture:knownTest(['u2','u5']),knownOrdinalFixture:knownTest(['u2','u4']),unknownMapFixture:twoAndThree,actualHeldAnswersRegistered:false}));
