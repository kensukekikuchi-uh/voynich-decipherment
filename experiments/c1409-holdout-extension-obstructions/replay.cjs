'use strict';
const values=[0,1,2,3];
const pairs=(d)=>values.flatMap(a=>values.filter(b=>a!==b).map(b=>new Map([[d[0],a],[d[1],b]])));
function sep(f,g){
 const z=new Set(g.values());let D=0,C=0;
 for(const [x,a] of f)if(g.has(x))D+=g.get(x)!==a;else C+=z.has(a);
 return {D,C};
}
function fits(f,g,allowCollision){
 const out=new Map(g);
 for(const [x,v] of f){if(out.has(x)&&out.get(x)!==v)return false;out.set(x,v);}
 return allowCollision||new Set(out.values()).size===out.size;
}
let checks=0;
for(const p of [[0,1],[0,2],[2,3]])for(const f of pairs([0,1]))for(const g of pairs(p)){
 const {D,C}=sep(f,g),best=Math.min(...pairs([0,1]).filter(h=>fits(h,g,false)).map(h=>[...f].filter(([x,v])=>h.get(x)!==v).length));
 if(best!==D+C||fits(f,g,false)!==(D+C===0)||fits(f,g,true)!==(D===0))throw Error('compatibility bound');
 checks++;
}
const f=new Map([[0,0],[1,1]]),g1=new Map([[0,0],[2,1]]),g2=new Map([[0,2],[2,3]]),g3=new Map([[0,1],[2,2]]),g4=new Map([[0,0],[2,2]]);
const out={
 C1409:{exactExtension:'D=0 and C=0',D:'number of conflicting assignments to shared source symbols',C:'number of fit-only symbols whose current target is used by held map'},
 C1410:{heldMapFixedMinimumFitAssignmentsChanged:'D+C',noTrainingWordBagPreservationAssumed:true,artificialMapPairsExhaustivelyChecked:checks},
 C1411:{fittedMapCount:44460,localHeldMapCounts:[1584,42],formalPairs:[44460*1584,44460*42],oldExactExtensions:[0,0],oldCollisionOnlyRelaxation:null},
 C1412:{examples:[g1,g2,g3].map(g=>sep(f,g)),fitsWithSameFitAndCollisionRelaxed:[fits(f,g1,true),fits(f,g4,true)],twoHeldMapsMutuallyCompatibleInRelaxation:fits(g1,g4,true)},
 C1413:{dataRequestForDiagnostic:'count of map pairs with D=0 and smallest C there, independently for each held phrase',actualFittedMapIdentitiesAccessed:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));
