'use strict';
// Existing audited aggregate only. The predecessor is identified, not executed.
const archive={
  "archiveCommit": "8ed7ae8480b1837bccec01b82ac433cf14775c11",
  "scope": "Burchards Dekret Digital Book I B/F/Va; within each witness, predict the same token’s edited expansion from its abbreviated form. Witnesses share chapter alignment and held-out partition only.",
  "archiveAudit": "Root checked existing README, implementation and anonymous output only. choice reads abbr and expan of the same witness token, assess checks that token’s own edited expansion. H/FH and G/FG edit identical positions and offsets within each pair. Within F and Va, H=G and FH=FG dict digests match and the deterministic outputs agree. In B every H key mapping is retained in G; at a position where both rules edit, they make the same edit, since each requires just one registered occurrence. B edit support counts and correct intersection remain unknown. No XML, word strings or positions reread.",
  "witnesses": {
    "B": {
      "heldout": 3379,
      "longer": 683,
      "H": {
        "changed": 315,
        "correct": 175,
        "wrong": 140,
        "oldCorrectDamage": 0
      },
      "FH": {
        "changed": 315,
        "correct": 49,
        "wrong": 266,
        "oldCorrectDamage": 0
      },
      "G": {
        "changed": 317,
        "correct": 176,
        "wrong": 141,
        "oldCorrectDamage": 0
      },
      "FG": {
        "changed": 317,
        "correct": 49,
        "wrong": 268,
        "oldCorrectDamage": 0
      }
    },
    "F": {
      "heldout": 3068,
      "longer": 654,
      "H": {
        "changed": 245,
        "correct": 149,
        "wrong": 96,
        "oldCorrectDamage": 0
      },
      "FH": {
        "changed": 245,
        "correct": 38,
        "wrong": 207,
        "oldCorrectDamage": 0
      },
      "G": {
        "changed": 245,
        "correct": 149,
        "wrong": 96,
        "oldCorrectDamage": 0
      },
      "FG": {
        "changed": 245,
        "correct": 38,
        "wrong": 207,
        "oldCorrectDamage": 0
      }
    },
    "Va": {
      "heldout": 3192,
      "longer": 505,
      "H": {
        "changed": 184,
        "correct": 101,
        "wrong": 83,
        "oldCorrectDamage": 0
      },
      "FH": {
        "changed": 184,
        "correct": 17,
        "wrong": 167,
        "oldCorrectDamage": 0
      },
      "G": {
        "changed": 184,
        "correct": 101,
        "wrong": 83,
        "oldCorrectDamage": 0
      },
      "FG": {
        "changed": 184,
        "correct": 17,
        "wrong": 167,
        "oldCorrectDamage": 0
      }
    }
  }
};
function pair(a,b){
 if(a.changed!==b.changed)throw Error('matched positions required for this analysis');
 const n=a.changed,p=a.correct,q=b.correct,lo=Math.max(0,p+q-n),hi=Math.min(p,q);
 const C585={edited:n,bothCorrect:[lo,hi],ruleOnlyCorrect:[p-hi,p-lo],
  frequentOnlyCorrect:[q-hi,q-lo],bothIncorrect:[n-p-q+lo,n-p-q+hi]};
 const C586={netAdditionalExactMatches:p-q,netPerEditedOccurrence:[p-q,n],
  minimumRuleWinAmongDiscordant:[p-lo,p+q-2*lo],maximumRuleWinAmongDiscordant:[p-hi,p+q-2*hi]};
 return {C585,C586,union:[p+q-hi,p+q-lo]};
}
const C585={},C586={},C587={},C588={},C589={};
for(const [k,x] of Object.entries(archive.witnesses)){
 for(const s of ['H','FH','G','FG']){
  const q=x[s];
  if(q.correct+q.wrong!==q.changed||q.changed>x.heldout||q.correct>x.longer||q.oldCorrectDamage!==0)
   throw Error('changed definition or cohort');
 }
 const pairs=[['H','FH'],['G','FG']];
 C585[k]={};C586[k]={};C587[k]={};C589[k]={};
 for(const [a,b] of pairs){
  const x1=x[a],x2=x[b],p=pair(x1,x2),d=x1.correct-x2.correct;
  const label=a+'/'+b;C585[k][label]=p.C585;C586[k][label]=p.C586;
  const two=p.union, n=x.longer;
  C587[k][label]={trueLongerOccurrences:n,singleRuleCorrectCountAfterPerfectAbstention:x1.correct,oracleEitherEmittedAnswerCorrectCount:two,
    stillMissedAtLeast:n-two[1],oneThirdCoverageNotAttainable:3*two[1]<n};
  if(d<=0)throw Error('no positive advantage to remove');
  C589[k][label]={minimumAdversarialChangedTargetLabelsToRemoveStrictAdvantage:Math.ceil(d/2),
    minimumToReverseStrictAdvantage:Math.floor(d/2)+1,
    perturbationModel:'replace exact target by the competing emitted spelling at a rule-only correct position'};
 }
 const H=x.H,G=x.G,nn=x.heldout,t=x.longer,
  c1=Math.max(0,H.correct+G.correct-t),c2=Math.min(H.correct,G.correct);
 if(k!=='B'){
  if(String(Object.values(H))!==String(Object.values(G))||String(Object.values(x.FH))!==String(Object.values(x.FG)))throw Error('equal dictionaries produced different aggregates');
  C588[k]={sameWithinWitnessHDictionaries:true,sameWithinWitnessFrequencyDictionaries:true,
    positionsEditedByBothRules:[H.changed,H.changed],bothRulesExactlyCorrect:[H.correct,H.correct],
    differentEmittedValuesAtPositionsBothRulesEdit:0,discordantExactMatchStatusIncludingAbstentions:[0,0]};
 }else{
  const changeMax=Math.min(H.changed,G.changed),wrongMax=Math.min(H.wrong,G.wrong);
  C588[k]={everyHKeyMappingPresentUnchangedInG:true,sameSupportNotEstablished:true,
    positionsEditedByBothRules:[Math.max(0,H.changed+G.changed-nn),changeMax],
    bothRulesExactlyCorrect:[c1,c2],differentEmittedValuesAtPositionsBothRulesEdit:0,
    minimumBothCorrectAtMaximalEditOverlap:Math.max(c1,changeMax-wrongMax),
    discordantExactMatchStatusIncludingAbstentions:[H.correct+G.correct-2*c2,H.correct+G.correct-2*c1]};
 }
}
console.log(JSON.stringify({archiveCommit:archive.archiveCommit,C585,C586,C587,C588,C589,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}));
