'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
if(process.argv.length!==4)throw Error('usage: pass prior C385–390 expected and method');
const a=fs.readFileSync(process.argv[2]), b=fs.readFileSync(process.argv[3]);
if(sha(a)!=='7a32586b5707f3d5a168ba5ea22a1be48ff2badc24c7fbe399c75bd87ea94e9e'||sha(b)!=='edae19408de181fa988ca64efec6a54730cf151bac721701faca7d9313e5df74')throw Error('different predecessor archive');
const {c385,c388,c389,c390}=JSON.parse(a.toString('utf8'));
const F=c389.forward.spaced,R=c389.reverse.spaced,
  Fcost=c390.forward.spaced,Rcost=c390.reverse.spaced;
if(F[0]!==R[0]||F[1]===R[1]||F[1]!==Fcost.eligible||R[1]!==Rcost.eligible||c385.labelCount!==4)throw Error('disjointness gate');
const histogram={};
for(const g of [Fcost,Rcost])for(const [k,v] of Object.entries(g.hist))histogram[k]=(histogram[k]||0)+v;
const C539={commonWindowDomain:F[0],localForward:F[1],localReverse:R[1],polarWindowsAreDisjoint:true,
 distinctFourPositionWindows:F[1]+R[1],combinedReplacementHistogram:histogram};
const partitions=[[4],[3,1],[2,2],[2,1,1],[1,1,1,1]],fact=n=>n<2?1:n*fact(n-1);
const variants=partitions.filter(z=>z.length>1).map(z=>fact(4)/z.reduce((s,n)=>s*fact(n),1));
const C540={possibleNumberOfDistinctShapeOrders:[...new Set(variants)].sort((a,b)=>a-b),evaluatedOrders:2,
  unevaluatedShapeOrdersLowerBound:Math.min(...variants)-2};
const [[n,p1,b1],[m,p2,b2]]=c388.phrases;
if(n!==m||p1===p2)throw Error('held phrase separation gate');
const C541={commonDomain:n,individualLocallyCompatibleWindows:[p1,p2],individualCompatibleOrderedBagPairs:[b1,b2],
 disjointPositionCount:p1+p2,disjointOrderedBagPairCount:b1+b2,
 earlierActiveMapsWithJointExtension:c388.activeMapsWithJointExtension};
const mult={};
for(let a=1;a<=3;a++)for(let b=1;b<=3;b++)for(let c=1;c<=3;c++)mult[a+b+c]=(mult[a+b+c]||0)+1;
const C542={numberOfSpacedTriplesBySpanLength:mult,maxTupleMultiplicityPerChapterAndEndpointSpan:Math.max(...Object.values(mult)),
 fourPositionWindowDistinctEndpointSpansLowerBound:Math.ceil(C539.distinctFourPositionWindows/Math.max(...Object.values(mult))),
 twoPositionTokenDisjointWindowsLowerBound:Math.ceil(C541.disjointPositionCount/2),
 independenceFromEarlierTestsAssessed:false};
console.log(JSON.stringify({C539,C540,C541,C542,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
