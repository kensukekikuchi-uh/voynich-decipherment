# C127-R | Does the selected seven-row region outrank every disjoint alternative?

**Not in all three transcriptions on the primary log-distance comparison.** The designated seven rows at f105v.32–38 beat all 267 eligible nonoverlapping alternatives of the same width in ZL. One window in IT and one in RF scored better. This is a near-top result, not a uniform first place. The three transcriptions refer to one manuscript.

| Transcription | Target length | Same-width windows not touching the target | Log-eligible | Better than / tied with target | Closer / equally close to 360 by length alone |
|---|---:|---:|---:|---:|---:|
| ZL | 361 | 915 | 267 | 0 / 0 | 8 / 18 |
| IT | 362 | 914 | 253 | 1 / 0 | 35 / 14 |
| RF | 361 | 915 | 263 | 1 / 0 | 7 / 19 |

**Diagnostics:** The raw squared-error score put the designated interval ahead of every disjoint seven-row competitor in each transcription. Restricting the log comparison to exactly four canonical markers also put it ahead of all 100 / 94 / 97 eligible competitors. Allowing the four different source-length profiles did not change the above primary ranks. None of these diagnostics replaces the registered primary rule. The normalized textual digest of the public post differs from all three targets, even though their lengths are close. The marker coordinates as summarized by a digest agree between that post, ZL and RF; the actual letters were not thereby recovered.

## Inputs and comparison

Source profile: the [8 September 2026 #834](https://voynich.ninja/thread-4746-page-84.html) printed pair, as in [C126](../c126-selection/). Profile N is 3,21,3,3,7,4,8,5,10 Han frames, excluding the eight markers. V also allows the second distance to be 23 and the last to be 12 independently, optimizing afresh per window. These are length variants motivated by the [#835 comment](https://www.voynich.ninja/thread-4746-post-90898.html): two of the terminal options have the same length. No inference about their texts is made.

Use the [fixed ZL, IT and RF sources](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw), unaltered [C102](../c102-capacity/) extraction and [C100](../c100-cohort/) attribution and scope. Retain first alternatives, only P0, over 23 faces terminating at f116r locus 30. We obtained 6,937 / 6,930 / 6,937 intervals of one through seven consecutive retained rows, never crossing a face boundary. One unknown `#` occupies one slot and is not filled in. The designated interval contains no uncertainty slots in any transcription. We ignore word gaps, and detect all six marker forms even across a row break. This is **not** the author's unverified segmentation into 243 candidate paragraphs.

A allows any eight ordered spans. B requires exactly four canonical ones, as described in the post. Within each combination remove those eight spans only. If e is an EVA gap and h a source gap, S adds (e−5h)², while L adds floor(10⁹ × (ln(e)−ln(5h))²) over the nine gaps, rejecting zero e for L only. L was motivated by the [18 September discussion](https://www.voynich.ninja/showthread.php?mode=threaded&pid=91256&tid=4746), **not** derived from the nonpublic attachment or presented as the author's exact formula. Each primary log term was checked at 55 and 90 decimal digits; the other implementation used 64 and 91. D is the absolute distance of the total length from 360 with no gap test.

Minimize each cost by dynamic programming over the number selected, last span, and number of canonical spans so far. A transition to a later span adds exactly the intervening gap cost. All future costs depend only on the retained state, so a larger previous cost is dominated. N and V are minimized independently, and in V the two flexible gaps can each choose their smaller cost. Compare scores at, not across, fixed settings. P denotes the single published pair and recovers C126's squared minimum 106 in both A and B.

The primary joint condition required a valid target, eligible disjoint seven-row alternatives and **no lower or equal score** in each of the three N-A-L comparisons. Nearby overlapping windows were not used to adjudicate that condition. Evaluating a selected outlier, an already selected marker inventory, and windows which overlap one another does not create a blind language test. This check does not translate the passage or authenticate any assignment.

## Replay

From here with sibling packages intact and Python 3, NumPy, lxml, no network:

```sh
sha256sum -c SHA256SUMS
python -B distance.py --toys
python -B distance.py --aggregates
python -B distance.py LOCAL_TWO_LINES IVTFF_DIR
```

The last command uses the same authorized two unwrapped input lines as C126 and the unmodified ZL3b-n.txt, IT2a-n.txt and RF1b-er.txt. The main run replayed the old input ledgers before the new scores. Both offline smoke checks were run in memory. Expected line 1 per source: window count, target length, unknown count, eligible spans, canonical spans, target-string digest, span digest, order-sensitive window-ledger digest. Expected line 2 per case: target score, ordered score-list digest, then six [total, eligible, better, equal, worse] rows: all, disjoint, seven rows, disjoint seven, no uncertainty, disjoint no uncertainty. Ineligible scores are −1. P is not a seven-row ledger. Digests use compact key-sorted ASCII JSON with one final LF except raw strings. No individual scores, manuscript strings, or assignment keys are included.

Registered rule SHA-256 `9309bf33768f5dce14c1b5465d44ec7874783fca8352ea095968fc71d20f77d8`. Independent preflight and results matched in full, including all score-list digests. Comparison digest `e3bff3b8756a01d00b393f201027b1f05cc6a5932ce383e789be6eacd5e09852`. Primary synthetic checks covered 85 small problems and 7,644 profile/selection cases.
