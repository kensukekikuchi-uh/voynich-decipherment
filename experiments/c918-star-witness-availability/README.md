# C918–C925: availability versus positive votes on the same star-label sheet

This analysis distinguishes two comparisons: altering the available historical label records starting from the **archived** three-witness baseline, versus counting a fourth witness available on **one** panel only. The criterion remains exact coverage of an admitted normalized label consisting of a single five-character word by the same fixed inventory of written units. Coverage is not a reading, pronunciation, or named-referent test. Witness codes H, U, V and R identify records, not independent physical observations or independent trials. Neither manuscript data nor source-dependent code was reopened.

## Pinned aggregate inputs

| Anonymous archived input | SHA-256 of the specified file | Use |
|---|---|---|
| `experiments/c300-star-candidate-specificity/expected.jsonl` | `579eb74a455a62917ca869f511738945c121bdb1bdfc2d9e6b43fb19013ba930` | Positives among eligible five-character labels by witness, and panel histograms under common H/U/V eligibility. |
| `experiments/c498-star-witness-dependence/expected.jsonl` | `2e5edd3bb1823034249b7231f8099500448393520cdd2227fb50c74180b74d3d` | Common eligibility and pass masks of H/U/V. |
| `experiments/c287-seven-star-label/README.md` | `e6f070a495c9572878dd556d06559a20a753fc6eb21c461fc3416fe1d3b91b0f` | R is present in r2 only among these records; it supplies no target record. |

## C918–C921: change eligibility and votes without conflating them

H/U/V each admit eight of the 63 comparison sites, and their triple intersection is also eight. Thus this is **one shared set of eight**; the other 55 are unadmitted in all three records, not scored negatives. Four of the eight are eligible with no positive vote; two have one positive and two have all three. The target is separate and also receives three positives.

A formerly unadmitted site needs at least k changed site-by-witness **eligibility cells** to become eligible in k witnesses. For a different calculation starting from those recorded states, define a compound positive cell as *eligible and passes*. The new rule "at least k compound positives" requires no joint eligibility beyond its k positives. Under that fixed rule, one witness alone could introduce an originally unadmitted site only at k=1; it could suppress a once-unanimous control only at k=3. It cannot do both for any single fixed k. The two original one-positive controls already pass at k=1, so removing the two unanimous controls does not mean ensuring uniqueness.

Suppressing each once-unanimous control requires at least 4-k compound-cell changes, and adding each of r formerly unadmitted sites (0 <= r <= 55) requires at least k. The total to suppress the two fixed controls and add r such sites is at least **2(4-k) + kr**. If r is positive, the minimum distinct changed witnesses is **max(4-k,k)**. These are simultaneously sharp in an unconstrained anonymous cell model: choose a loss- and gain-arm set with the smaller nested in the larger, and reuse each set across the distinct relevant sites. At least one witness must change cells of both kinds, since the two set sizes sum to four and there are three arms. At k=2, if exactly two arms are changed, both have to change cells of both kinds. Cell counts are not numbers of transcription operations, independent adjudicators, or feasible ink changes.

## C922–C925: compare votes with a fourth witness present only on r2

R admits 20 of 24 r2 labels by the broad filter, of which three single-word labels are eligible under the five-character filter and exactly one passes. R contributes on no other panel and cannot verify or contradict the target here. On r2, H/U/V jointly admit exactly three sites, with respectively 0, 1, and 3 positives. The other 21 r2 sites have no H/U/V votes under this rule. The frozen archives do not align R's positive with one of those categories.

With missing votes treated as abstentions, the threshold of three positives admits the same three sites (target, one r1 control, one r2 control). Threshold two adds a site only if R's lone positive is at the old r2 one-positive site. Threshold four admits at most the old r2 three-positive control, only if R also passes it; the target cannot get four recorded positives. These last two possibilities are mutually exclusive. Ranking by raw count could favor that control 4 to 3 if R admits it and passes it while R is missing at the target. Dividing by eligible votes leaves the target and r1 control tied at 3/3 in all cases. The r2 three-positive control can be 3/3, 3/4, or 4/4. Without a denominator floor, a site with R alone can join the top tie with 1/1.

For the joint check, enumerate 24 possible anonymous R-positive locations and choose two other R-eligible nonpositive locations from the remaining 23. The 6,072 resulting completions count the anonymous eligibility-and-vote assignments consistent with **these marginals** only; they are neither measured placements nor a sampling model. The joint vector of accepted counts at thresholds 1, 2, 3 and 4 is [5,3,3,1] in 253 completions, [5,4,3,0] in 253, and [6,3,3,0] in 5,566. This cannot resolve a target/control tie at equal recorded coverage, and it identifies no glyph value, referent, or meaning.

## Replay

`node replay.cjs | diff - expected.jsonl`

The replay uses only the embedded anonymous aggregates and generates the artificial tables. No files, network, source text, or historical positions are required. This tabulates the uncertainty over the missing R overlap; it is not an independent assessment of the physical label.
