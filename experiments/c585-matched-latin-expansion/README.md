# C585–C589: separate choosing where to expand from choosing which form

This is a secondary analysis of the frozen C88-G **same-work Latin** Burchard control (audited archive commit `8ed7ae8480b1837bccec01b82ac433cf14775c11`). The replay embeds anonymous aggregates checked against the archived README, implementation and output. No historical XML, spelling or occurrence address is reproduced or required. Compare B, F and Va separately; different witnesses of the same work are not independent documents for a transfer experiment. The target is **each witness’s own edited expansion of the same token**: the archived rule reads that token’s abbreviation and expansion fields and scores the result against its expansion field. Witnesses share chapter alignment and fold assignment, not each other’s token-level ground truth. The edited target is not necessarily authorial truth and does not involve a manuscript of unknown language.

```sh
sha256sum -c SHA256SUMS
node replay.cjs | diff - expected.jsonl
```

## C585–C586: equal positions in each actual rule/baseline pair

The original implementation registers both alternatives under the same condition and emits a change only at a unique registered symbol occurrence. Each expansion changes its length. Thus the edited occurrences and within-word offsets are exactly shared by H with its frequency comparator FH, and by G with FG. The H and G rules need not edit the same occurrences. These are inferences from the archived implementation, not from equal counts alone.

For each method pair, all we know is the common edited count n and the two marginal exact-correct counts p and q. The feasible both-correct count c ranges from max(0,p+q−n) to min(p,q). The matched rule-only count is p−c, baseline-only is q−c, and neither is n−p−q+c. Net advantage over the identical edit positions is p−q, whatever the hidden pairing. These are finite-table endpoints, not inferred exact pair counts or significance tests.

| Witness | H/FH common edits | H/FH both correct | H alone correct | FH alone correct | Net H/FH | Net G/FG |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B | 315 | 0–49 | 126–175 | 0–49 | +126 | +127 |
| F | 245 | 0–38 | 111–149 | 0–38 | +111 | +111 |
| Va | 184 | 0–17 | 84–101 | 0–17 | +84 | +84 |

The additional exact matches here concern choosing the long spelling at an already fixed edit, not finding more edit locations or detecting where the historical scribe made an error.

## C587: even perfect selection of the old answers leaves most true expansions unanswered

Perfect abstention on a single method would remove its wrong outputs without supplying any more correct outputs. A stronger hypothetical selector knows which of the two paired predictions is exact for every occurrence and may choose either, or abstain. Its number of exact recoveries is the union of correct occurrences, limited by p+q. It cannot move an existing edit or generate a third answer. The denominator is all 683, 654 and 505 held occurrences whose same-token edited expansion is longer, not just the shared edited positions.

For H/FH, even the optimistic marginal bounds allow at most 224, 187 and 118 recoveries; for G/FG, at most 225, 187 and 118. Thus even that oracle cannot recover one third of the true-longer opportunities in any witness in either pair. This is an upper bound, not measured oracle coverage or a universal limit on expansion algorithms. There were no destroyed already-exact source words in the original comparison; that is a different statistic.

## C588–C589: nearly identical totals are not the same predictions; changing the truth is artificial

Within F and Va, the archived H and G dictionary hashes match for each witness, as do FH and FG; the decision rules are deterministic. H and G therefore edit and answer **exactly the same** positions within each of those witnesses, correctly in 149 and 101 cases respectively.

In B the rule's best long alternative is the same for every H-registered symbol in G, because filtering shorter candidates out cannot remove or overtake H's uniquely top-ranked eligible long alternative. At any occurrence that both methods edit, the sole H-registered occurrence therefore must be the sole G-registered occurrence; both emit the same spelling. A previously unregistered additional symbol can change whether an entire occurrence meets the one-registered-occurrence gate, so the overall changed sets need not be nested. Their common edit count is not available. Marginally zero to 315 common edits, and zero to 175 common exact correct outputs, are compatible with the aggregate. With t common edits and c common exact outputs, c is at least max(0,t−140) and at most min(175,t): at most 140 common edits can be wrong for both, since the outputs at shared edits agree. If all 315 H edits were shared, all 175 H successes would also be shared. The exact-match indicator including abstention can disagree on 1 to 351 B occurrences in odd steps, but **only because one rule emits and the other abstains**, not because they emit different spellings at a shared position. These are bounds from archived totals and the recorded rule structure, not recovered bit vectors.

Separately, in an artificial sensitivity test holding the predictions fixed, one adversarial change of the reference target can shift the paired net by at most two. It can achieve that shift at a rule-only correct occurrence by counterfactually substituting the baseline's emitted spelling for the recorded edited expansion; that still leaves the target longer than the input. Removing the observed strict advantage requires at least 63, 56 or 42 such changes under H/FH, or 64, 56 or 42 under G/FG. Removing strict advantage allows a tie or reversal: a −2 switch cannot produce an exact tie from an odd initial difference. Those lower bounds are attained in the unconstrained counterfactual model by enough such changes, not observed real disagreements among referees. This tests neither natural spelling uncertainty nor any reading of the Voynich manuscript.
