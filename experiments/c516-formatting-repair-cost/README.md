# C516–C519: distinguish an exact formatting repair from a close fit in a printed example

These are algebraic results from the exact C328–C333 and C334–C337 archives. The tests concern one selected published example with one unresolved extraction slot, not new evidence of a language, pronunciation, translation, or physical reading order. All 15 slot cases keep the published example and equivalent length normalization frozen. Read no PDF, characters or candidate assignments and obtain no source material for this analysis.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c329-printed-example-distance/expected.jsonl ../c329-printed-example-distance/replay.cjs ../c334-boundary-only-limits/expected.jsonl ../c334-boundary-only-limits/replay.cjs | diff - expected.jsonl
```

The predecessor method files are hashed for provenance only. Neither is executed.

## Unit prices: cheap alignment cannot beat the prior minimum in this specific test (C516–C517)

Within the one compatible reversed list of word positions, allow one injective character relabeling to be chosen per unresolved-slot case. Under the original fixed word divisions and freely permuted within-word letters, six cases need one character replacement and nine need two. None needs zero.

A common aligned boundary deletion may erase the same cut on both sides. A common movement may shift a single aligned cut by one character in the same direction on both sides, without emptying the adjacent group. C337 finds the cheapest exact deletion-only solutions erase three or six cuts; eight cases remain incompatible even after all cuts are erased. C335 finds no exact solution from one of the tested paired movements. Character replacement, one aligned deletion, and one aligned one-character movement are therefore deliberately defined as three unit operations; no composed action is counted as one.

Allow any mix, still maintaining one common injective map in each case. The optimal total cannot exceed the old character-only optimum, because that strategy is still allowed. A cost of zero is impossible. A cost of one could only be one replacement, one aligned deletion, or one aligned movement, and only the first succeeds, in the same six cases. Consequently the minimum totals remain one in six cases and two in nine, without testing the mixed two-operation ties. This is not a claim about a cut moved on only one side or by more than one character at a time, or the paper's suggested language.

## A finite control separation can disappear after discarding all boundaries (C518)

The earlier 228 distinct exchange controls move known groups of equal multiplicity between words. Eighteen are global renamings, and 210 are not. The exchanges preserve every known symbol's pooled frequency, and leave the unresolved slot in place. For each candidate value of that slot the same frequency vector is therefore available in every output. With all word cuts and internal order discarded, the minimum replacement cost under a single injective relabeling depends only on sorted pooled frequency lists. All 228 controls then share the original output's cost for each particular slot case, not just an equal average: zero in seven cases, one in eight. The finite control separation observed with fixed cuts tests the arrangement of letters among the chosen groups; it cannot be attributed to their pooled frequencies or to semantic correctness.

## Boundary discounts that favor a deletion-only explanation (C519)

For the seven cases that can be made exact using only common-cut deletion, the archive gives five cases needing three deletions and two needing six. Their original fixed-word replacement costs are five at cost one and two at cost two. Which of the cost-two cases belong to the three-deletion group is not included in the allowed aggregate. Let t be that number; it can range from zero to two in the aggregate model. If a replacement has price one and a common deletion has price λ≥0, an exact deletion-only path is strictly cheaper in a case precisely when λ × minimal deletions < fixed-word replacement cost.

| Price λ per common deletion | Number of cases favoring exact deletion-only |
| --- | ---: |
| 0 up to but excluding 1/6 | 7 |
| 1/6 up to but excluding 1/3 | 5–7 |
| 1/3 up to but excluding 2/3 | 0–2 |
| 2/3 and above | 0 |

Equal costs are not counted as wins. The bounds enumerate possible aggregate pairings, not the actual case identities, an independently justified edit cost, or the optimum after combining deletions and replacements at a discount.
