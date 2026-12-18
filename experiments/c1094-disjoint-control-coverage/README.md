# C1094–C1099: jointly requiring a positive control and an arbitrary held location can cost one window

| Existing aggregate archive | README.md SHA-256 | expected.jsonl SHA-256 |
| --- | --- | --- |
| `experiments/c1089-disjoint-holdout-sampling/` | `05cbf066a433e35a18c1752f8ae2dc2c5d4accc2aadc8cda0704dd051834e1e9` | `2aca627417ccfdc952edbf4c8d7bcd70c1467777c94483bbb319043cfebdb6f6` |
| `experiments/c1076-unique-false-dictionary-matches/` | `1e4c89272df87610e2d225df43823ecc204886c12cdc36ef79825b08aed912f9` | `f6b1166606a85d4ee78077c0340481f23f71e1f8901c2f2652c79cab5e868da2` |

Use the same 45 consecutive targets and width-five blocks from the known-Latin planted control. A block covers its four anchors and its held target. A positive-control **opportunity** is a target independently known to be in the fixed D2 dictionary: ten targets in the archived totals. It is not necessarily an unambiguous or correct prediction. The positions of those ten are not in the anonymous tables. We ask what a prospective design can guarantee **if** an independent assessor can freeze availability flags without exposing the actual answer or selecting on predictions.

## C1094–C1096: eight windows versus nine

Prespecify an arbitrary unexposed target x to audit and require the selected blocks to contain at least one exposed target as well. At most eight other target positions lie within distance four of x, so at least two of ten exposed targets have nonoverlapping blocks relative to x. Choose one such y. With the blocks at x and y fixed, the remaining heading positions form three gaps with lengths summing to 49−10=39. The number of additional five-position blocks that fit is the sum of the floors of these gap lengths divided by five. Their residues sum to four or nine (the sum is congruent to four modulo five and cannot exceed 12). Thus the compatible pair always extends to at least **eight** disjoint blocks, sometimes nine.

Requiring exactly nine can rule out a target entirely, even when ten exposed targets are available. For example the abstract fifth target (index 4) belongs to only one maximum layout, its fixed residue phase. Put all ten exposures outside that phase. Now every nine-window layout containing x contains no exposed control. Conversely, a guarantee of at least two exposures in the same layout with any chosen unexposed x does not follow even with fewer than eight blocks: the only two exposures not overlapping x can overlap each other. These are possible placements, not recovered historical positions.

## C1097–C1098: a simple random design with a known worst case

Select one of the five residue phases uniformly, as in C1089. If it already contains an exposure, retain the nine blocks. Otherwise choose a positive-control position, remove any phase block that overlaps it, and add its block. A length-five block can overlap at most two members of one phase, and in this 49-position span the four uncovered positions cannot fit a whole replacement block. Hence the result always has eight or nine disjoint blocks and at least one exposure.

For any fixed unexposed target x, the original phase contains x with probability 1/5. If that phase already has an exposure, x stays. A fallback draw from all ten exposures at equal probability keeps x with conditional probability at least 1/5, so the unconditional worst-case guarantee is 1/25. A better guarantee comes from drawing just between the first and last exposed positions, equally. Ten distinct exposures ensure these extremes are at least nine positions apart; an x-window cannot overlap both. The conditional survival probability is then at least one half, giving **at least 1/10** inclusion for every unexposed target. Artificial exposure masks attain these respective bounds for the two stated policies. Neither bound is a maximin result over all policies requiring an exposure. The earlier 1/5 guarantee for the unmodified phase policy remains when a compulsory exposure is not required. These are design probabilities in a fixed cohort, not estimates of reading accuracy.

## C1099: separate verification from exposure

To use such a policy with actual data, the availability flags and scoring scopes must be frozen by independent evidence before examining candidate outputs. Setting a positive flag from a candidate's apparent fit defeats the test. No availability mask was obtained, no such sampling or re-scoring was performed, and neither true targets nor recorded manuscript content are assumed here.

`node replay.cjs | diff - expected.jsonl`

The replay exhausts artificial index pairs, checks explicit anonymous layouts and illustrates the random fallback. It reads no source words, reference spellings or manuscript data.
