# C1134–C1138: optimize positive-aware disjoint holdouts after the exposure mask is frozen

Use the fixed summaries `experiments/c1094-disjoint-control-coverage/{README.md,expected.jsonl}` (SHA-256 `053b506e804c4bf4ff9c729c3f2d24942d770c71c8305c3bdb0108937e818e10`, `6a0a1e00baf014f21b3bcfe0134781eaf3d36db6c0a2808c6f1fa201596f650d`) and `experiments/c1089-disjoint-holdout-sampling/{README.md,expected.jsonl}` (SHA-256 `05cbf066a433e35a18c1752f8ae2dc2c5d4accc2aadc8cda0704dd051834e1e9`, `2aca627417ccfdc952edbf4c8d7bcd70c1467777c94483bbb319043cfebdb6f6`). C1094 proves that if ten of 45 held targets have known reference exposure, **eight** disjoint five-position blocks can be chosen including any specified unexposed target and at least one exposed target. Nine would not have that guarantee. It also gives simple fallback sampling policies with an explicit worst case. This follow-up shows how to optimize rather than use a generic fallback for a known mask. It does not inspect the historical exposure locations or correct answers.

## C1134–C1135: a finite fairness problem, not a score

Assume an independently determined exposure mask is supplied before predictions, without exposing candidate scores to the sampler. Let U be the 35 unexposed target positions, and let the allowed layouts be exactly eight disjoint width-five blocks with at least one of the ten exposed targets. Assign a probability to each allowed layout. The design objective is to maximize the smallest inclusion probability over all x in U. This is a finite linear program with normalization of the layout probabilities and one lower-bound inequality per unexposed target. Equivalently solve the nonnegative fractional covering problem with weight sum minimized and each unexposed target covered by total weight at least one; the reciprocal of its optimum is the best minimum inclusion. A cover exists because every individual unexposed position can occur on some valid layout, as established in C1094.

At most seven of the eight positions in a layout can be unexposed. By averaging, some unexposed target has inclusion at most 7/35=1/5. If a design attains 1/5, it must have exactly one exposed target in every positive-weight layout and every unexposed target must be included with probability exactly 1/5. This is an upper bound, not a proof it is always attainable.

## C1136–C1137: an exact optimum for the previous artificial worst-case mask

Take the **synthetic** ten exposures at anonymous target indices 21,22,23,24,26,27,28,29,31,32. The two-extreme fallback from C1094 includes the unexposed target at index 20 only 1/10 of the time on this same mask. Before applying the mask there are choose(17,8)=24,310 layouts of eight width-five disjoint windows in 45 allowable starts; the eight starts can be made strictly increasing without the five-gap restriction by subtracting 4i from the i-th ordered start. The replay filters these layouts with that artificial mask.

The result includes a directly verifiable witness: five valid eight-block layouts, each with seven unexposed and one exposed target, whose unexposed portions partition all 35 unexposed indices. Choosing uniformly among them attains 1/5 for every unexposed target, and the upper bound proves optimality **on this mask**. These alternative layouts need only be internally disjoint; they are not independent replications, and an exposed block may be reused across possible draws. The improved guarantee comes from a mask-specific choice prior to observing outcomes, not from increasing the sample size or knowing which target is wrong.

## C1138: applicability first

The historical anonymous margins do not contain the exposure mask, and this example does not decide the optimum for it. The program did not recompute any Latin answer, candidate or spelling, and does not claim universal attainability of the bound. Scoring after actual sampling would require frozen coverage flags and a previously agreed answer rule. Nothing here certifies a reading of the manuscript.

`node replay.cjs | diff - expected.jsonl`

The replay counts artificial geometrical layouts and verifies the anonymized mathematical witness. It is source-free.
