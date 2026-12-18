# C1029–C1033: a one-slot vote cannot justify overwriting a competing clean transcription

This static audit uses the two registered f75r fitting anchors where clean C and clean F differ, and where marked H and V each fit F. It makes a new conditional claim about how C can differ from F, and separates complementing editorial marks from identifying the correct manuscript reading.

| Pinned archived unit | README.md SHA-256 | expected.jsonl SHA-256 |
| --- | --- | --- |
| `experiments/c308-records-and-alignment/` | `80a0d1fd9dd0643f49ab027ab1b65842a43accf6b4d1bb24031dc6e283025376` | `8b9b1e53875f9d7bdf4ddc76efa8dd384739984c93b57d18cd2a780ea480659e` |
| `experiments/c990-marked-comparator-co-location/` | `3184ca5f9c5c72f09305d040533cd7e824d759c7d238a585021850568910fa84` | `7dbf17bfbaccfdab0430ad91eddda8fcdb756e1088c9fb0101a12a642c1eba92` |

C312's aligned and any-placement fits for CH and CV are all zero. On these two anchors H and V each have one mark, so “any placement” asks whether removing one letter anywhere from C gives the same residual word as deleting the mark in H or V. C313 reports all 22 fitting comparisons with F in a run of exactly two identical letters, including both H/F and V/F fits at each of these anchors. C995–C998 establish that C and F are both clean and of equal length at the two anchors. These are old registered flank anchors and a frozen positional indexing; there is no new manuscript alignment.

## C1029–C1030: if C differs by just one substitution, it lies outside both supported runs

Let an abstract word F have a fitted slot i, and let C be the result of substituting a different character at k. There is a one-deletion copy of C identical to F with i removed **if and only if k belongs to the constant-letter run of F containing i**.

For sufficiency, delete k from C. Deleting from any position within a run has the same result. For necessity, the case k = i is immediate; for k less than i index from the left and suppose deletion j from C gives F with i removed. Deleting after k would leave the changed letter visible at output position k, where F with i removed still gives the unchanged letter. Thus j is at most k. In the output positions from k through i minus one, deleting j shifts the letters of C one place left, and those letters after position k are unchanged from F. At the same positions deleting i does not shift F. Equality therefore forces F[k] through F[i] all equal. If k is greater than i reverse the strings and apply the same argument.

Apply the contrapositive separately to H and V. **If C/F differ by exactly one substitution, its coordinate lies outside the union of the two compatible double runs of F.** That union is two positions if the runs coincide and four if distinct. In that distance-one case, both marked records explicitly give the F character at the same disputed coordinate. At distance two or higher, a disagreement outside both marks at once does not follow; two different known coordinates can each disagree with C. We do not know whether there is exactly one substitution, whether the runs coincide, or where either run or mismatch lies. This does not assert that the manuscript contains a physical error.

## C1031: agreeing completions and complementary offsets differ

At each of the two anchors, if the two actual marked offsets coincide then H and V have the same marked pattern under the alignment and leave one unspecified coordinate. If those offsets differ then the union of their known coordinates forces exactly F under the fixed alignment, before using the F record to fill either offset. This is a consistency implication under the reported fits, not a new confirmation that the offsets align to ink or that the known coordinates are physically correct. Equality after removing the two marks would distinguish same versus different double *runs*, not same versus different actual offsets. The archive does not report the equality or the actual offset relation at these two anchors.

## C1032–C1033: the damage count stays unresolved

A rule that overwrites the competing clean C form with F whenever the two marked records fit F would change exactly two existing complete C forms in this frozen set. Each change would destroy an already-correct form if and only if C was independently correct at that anchor. The static comparison does not fix this truth; all counts from zero to two are compatible with the available evidence. Keeping both complete forms and offering F separately as a marked-record completion keeps both original options visible. It does not guarantee correctness of any proposed completion. Using an unmarked transcription as a candidate is not the same as using independent truth. Nor is a same-witness editorial expansion control a replacement for manuscript truth.

To assess zero damage on only these proposed overwrites, a future independently reviewed aggregate would need to classify each old C form as correct, wrong or unresolved, without counting H/V agreement as ground truth. One independently correct old form refutes the rule's claimed zero damage. No confirmed correct old form alone is inconclusive if any case is unresolved; only independently ruling out both old forms establishes zero such damage in this fixed set. Other edits and errors outside these anchors are not assessed.

## Replay

`node replay.cjs | diff - expected.jsonl`

The replay uses only published anonymous margins and a synthetic alphabet to check the one-deletion identity and fixed-offset completion logic. It reads no old inputs, code, original spellings, offsets or images. No original letter, word or semantic reading is confirmed.
