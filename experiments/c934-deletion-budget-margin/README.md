# C934–C936: exact integer margins at the 5% deletion cutoff

This re-expresses the archived C110-N lower bounds as exact integer margins. No source transcription, original layout, possible deletion list or solver is examined. The only input is the anonymous projection verified from `experiments/c110-corroboration/README.md` and `expected.jsonl`, pinned to private repository commit `466060d61d2e8fefba7c264faef37b037e889fe0`.

**Keep the two archived constraints separate.** S uses spelling counts common to all three editors at the same editorial (face, locus) address, taking the minimum occurrence count; a missing line contributes zero and within-line order is not used. It has 25,642 occurrences and 5,054 types, with the single shared lower bound L=1,291. D is computed separately per base edition: at the same editorial address and for the same spelling, it takes the minimum of the base count and the maximum of the other two counts (corroboration by at least one other edition). The observed group denominator N for each edition counts all admitted groups in that edition, not just the constrained occurrences in S or D. Common editorial addresses do not establish common physical boundaries.

## C934: convert at-most-5% to an integer budget

C110's deletion fraction is d/(N+d), and each integer d >= L. The original ceiling d/(N+d) <= 1/20 is therefore equivalent to 19d <= N, or d <= floor(N/19).

| Edition | Observed groups N | Largest deletion count at or below 5% | D lower bound L | Margin above the cap |
|---|---:|---:|---:|---:|
| ZL | 31,585 | 1,662 | 1,700 | 38 |
| IT | 33,455 | 1,760 | 1,761 | 1 |
| RF | 33,002 | 1,736 | 1,916 | 180 |

The corresponding D lower rates are about 5.10741%, 5.00057%, and 5.48714%. In particular, rounded display of IT as 5.00% would hide its exact one-deletion margin. None of these lower bounds is a demonstrated deletion count.

## C935: ask how much the inputs would have to change before this proof stops excluding 5%

In an arithmetic sensitivity analysis, increase N by a nonnegative integer a, and decrease the warranted D lower bound L by a nonnegative integer b (with L-b still nonnegative). The certificate is lost exactly when a + 19b >= 19L - N. The right-hand sides are **715, 4, 3,402**. For example, with IT's bound fixed at 1,761 and four more observed groups, the strict excess becomes exact equality: 1,761 / (33,459 + 1,761) = 5%. Reducing IT's lower bound by one at fixed N likewise loses the certificate. At fixed N, the corresponding minimum lower-bound reductions for ZL and RF would be 38 and 180.

This analysis neither proposes these changes as allowed edits nor verifies that the archived counts are wrong. A certificate ceasing to exclude 5% is not evidence of a feasible deletion pattern.

## C936: the all-three common S inputs have less power

With S's shared L=1,291 and the same per-edition denominators, the largest deletion counts at or below 3% are 976, 1,034 and 1,020. The old exclusion at 3% therefore remains valid. At 5%, the caps exceed 1,291 by **371, 469 and 445**. To prove that a 5% ceiling fails without changing the denominators, a stronger S lower bound would have to exceed the old bound by at least **372, 470 or 446** in that edition's calculation, respectively. These are proof gaps above a lower bound, not plausible numbers of future edits. They neither exclude nor establish 5% under S.

The three rate margins do not show three independent physical deletion sets, or any shared feasible deletion set. S deliberately has one common occurrence distribution, and D's corroboration changes with base edition. No cipher rule, plaintext, independent label interpretation or physical manuscript splice is obtained.

## Replay

`node replay.cjs | diff - expected.jsonl`

The new replay embeds the anonymous projections and uses integer threshold checks. It neither loads manuscript inputs nor runs older source-dependent code.
