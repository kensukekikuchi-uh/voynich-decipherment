'use strict';
const sign=[1,-1,-1,1];
function vals(r){return [r.reduce((a,[l,u],i)=>a+(sign[i]>0?l:-u),0),r.reduce((a,[l,u],i)=>a+(sign[i]>0?u:-l),0)]}
function envelope(rr,e){const [a,b]=vals(rr);return [a-4*e,b+4*e]}
const grids=[
 [[5,7],[1,2],[9,10],[7,8]],
 [[10,10],[4,4],[4,4],[1,1]],
 [[1,1],[7,7],[4,4],[3,3]]
];
function* tuples(n,a){if(!n){yield [];return}for(const x of a)for(const w of tuples(n-1,a))yield [x,...w]}
let art=0;
for(const E of [0,1,2,3])for(const g of grids){
 const out=[];
 for(const v of tuples(4,[0,1]))for(const eta of tuples(4,[-E,E]))out.push(v.reduce((x,j,i)=>x+sign[i]*(g[i][j]-eta[i]),0));
 const b=envelope(g,E);
 if(Math.min(...out)!==b[0]||Math.max(...out)!==b[1])throw Error('signed intervals');
 art++;
}
const output={
 C1124:{target:'local four class-cell means: P@q1j0,H@q2j0,X@q1j1,X@q2j1',observedContrastSigns:sign,separableModelAssumesTransportableQuireEffect:true},
 C1125:{fourDistinctCellInteractionsBoundedByEpsilonEach:'absolute contrast bias at most 4 epsilon, attained locally',directBoundOnChangeOfQuireDifference:'bias at most that bound',ifJ0EqualsJ1CellInteractionsCancel:true,distinctJStillUnmeasured:true},
 C1126:{fourMeanIntervalsPrediction:'signed endpoint interval enlarged by 4 epsilon at each end',positiveSignWhen:'lower signed endpoint strictly greater than 4 epsilon',necessaryToleranceForZeroWithExactMeans:'absolute observed signed contrast divided by four',syntheticEndpointCases:art},
 C1127:{fullDesignAdditionalConstraintsCanShrinkInterval:true,fourMeanLocalAttainabilityAssumesFreeTerms:true,actualFeatureMeansOrEpsilonKnown:false,originalDataRead:false},
 C1128:{separateModelNotAClassifierFit:true,independentlyVerifiedManuscriptReadings:0}
};
process.stdout.write(JSON.stringify(output)+'\n');
