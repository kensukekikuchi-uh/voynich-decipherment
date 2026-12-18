'use strict';
const models=[];
for(const b of [20,21,22])for(const s of [0,1])models.push({b,s,id:b+' '+s});
const global=[new Map(),new Map(),new Map()],withGap=new Map();
const add=(map,key,id)=>{if(!map.has(key))map.set(key,new Set());map.get(key).add(id);};
const stats={};
for(const {b,s,id} of models){
 const local=[new Set(),new Set(),new Set()];
 let rowCount=0;
 for(let i=0;i<29;i++)for(let j=i+1;j<29;j++)for(let k=j+1;k<29;k++){
  const columns=new Map(),map=new Map(),signature=[];let hi1=0,eq=0;
  for(let t=0;t<29;t++)if(t!==i&&t!==j&&t!==k){
    const x=t+s,lo=x%b,hi=x/b|0;
    if(!columns.has(lo))columns.set(lo,[0,0]);columns.get(lo)[hi]++;
    hi1+=hi;eq+=+(lo===hi);
    for(const d of [hi,lo]){if(!map.has(d))map.set(d,map.size);signature.push(map.get(d));}
  }
  if(columns.size>19)continue;
  rowCount++;
  const coarse=[columns.size,hi1,eq,+columns.has(0)+ +columns.has(1)].join(',');
  const rest=[0,0,0];for(const [d,v] of columns)if(d>1)rest[v[0]+2*v[1]-1]++;
  const unordered=JSON.stringify([columns.get(0)??[0,0],columns.get(1)??[0,0],rest]);
  const ordered=signature.join(',');
  [coarse,unordered,ordered].forEach((p,m)=>{local[m].add(p);add(global[m],p,id);});
  const pair=[i,j,k].join(',')+':'+ordered;add(withGap,pair,id);
 }
 stats[id]={rawValidOmissions:rowCount,distinct:local.map(z=>z.size)};
}

const intersections=global.map((mode)=>[...mode.values()].filter(s=>[...s].some(x=>x.startsWith('22'))));
const union=global.map(z=>z.size);
const c={
 C1489:{tupleSameDigitMap:true,consecutiveNominalOrderingAssumed:true,interestedModels:models.map(x=>x.id),capacityUnitsAtMost:19},
 C1490:{perModelStatistics:stats,totalsAcrossModels:union},
 C1491:{base22EachProjectionNumber:intersections.map(q=>q.length),base22EachProjectionHasLowerBaseWitness:intersections.map(q=>q.every(s=>[...s].some(z=>!z.startsWith('22'))))},
 C1492:{orderedPatternsWithFixedOmissionOffsetsDistinct:withGap.size,numberCompatibleWithMultipleModels:[...withGap.values()].filter(s=>s.size>1).length},
 C1493:{actualOmissionOffsetsObserved:false,actualFullSlotPatternObserved:false,numericBaseVerified:false,manuscriptReadings:0}
};
for(const [k,v] of Object.entries(c))console.log(JSON.stringify({[k]:v}));
