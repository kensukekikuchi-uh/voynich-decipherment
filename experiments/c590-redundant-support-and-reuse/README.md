# C590–C591: independent support is not the number of comparisons

Two separate archived scopes are used: the additive illustration-class support design (C520–C521), and the length-matched controls for five small herbal label comparisons (C524–C528). Nothing here identifies an actual illustration, location, or label reading. Original figures and transcription strings are not used. The replay uses pinned prior aggregates and provenance, not the original data or earlier programs.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c520-contrast-support-and-anchor-gaps/expected.jsonl ../c520-contrast-support-and-anchor-gaps/README.md ../c524-short-label-control-reuse/expected.jsonl ../c524-short-label-control-reuse/replay.cjs | diff - expected.jsonl
```

## C590: minimum added support for all class contrasts in an exact model

Retain C520's six classes and its observed edges, with a quire as a response block. The archive reports B–T in M, C–T in N, H–P in O, and H–T in A and H. The class S is isolated. Add measured pairwise supports only in new blocks not already represented in this graph. One added edge means one class-pair support associated with a block, not an independent observation per row, and potentially several supports can share a block. Physical existence of additional eligible cells is not assumed.

| Target guarantee for all class contrasts | Minimum new blocks | Minimum added support edges |
| --- | ---: | ---: |
| Loss of one known block | 2 | 3 |
| Correction of one arbitrary erroneous block at an unknown position | 3 | 5 |

In the exact additive model with unrestricted cell intercepts, two candidate sets of expected values that agree on all surviving cells also agree on every class difference in any connected component of the surviving graph. Conversely, if a cut disconnects a contrast, shifting a whole component and absorbing that shift into its cell intercepts makes the remaining observations equal. Thus the minimum number of blocks on which predictions must differ to change any class contrast is the least block cut; distance two gives one known erasure, and distance three gives one unknown arbitrary error. With distance two or less, a hybrid of two different predictions can fit both under one error; this is not a claim that any actual quire is wrong.

For distance k = 2 or 3, S must touch at least k new blocks. B, C and P each previously touch only one block, so each needs at least k−1 additional block endpoints. This forces at least k + 3(k−1) new endpoints, hence three or five edges. Examples reach both bounds: for a known erasure add S–B and P–B in X and S–C in Y; for an unknown error add S–B and C–P in X, S–C and B–P in Y, and S–P in Z. The replay checks all 8 or 37 deletion sets of up to one or two blocks inclusive and every graph remains connected. X/Y/Z are dummy block names, not discovered quires. Support positions, interactions, quantization, real noise and statistical precision are not assessed.

## C591: three specified herbal comparisons already force heavy face reuse

Within each edition separately take comparisons at ordinals 1, 2, 4 from the previous five results, with control face sets A, B, C. Their counts and integer length windows are archived. Every control face is admitted for **all** targets of its own Currier category whose windows contain its count. Different categories have disjoint face sets. Across all five comparisons there are at most 120 distinct reference faces. This triple is a secondary contrast selected after the earlier aggregate existed, not a prospectively selected physical holdout.

| Edition | Minimum possible maximum of the three pair intersections |
| --- | ---: |
| ZL | 37 |
| IT | 48 |
| RF | 48 |

For ZL, if A, B, C do not all have the same category, at most one pair can overlap, so its intersection is at least their 164 uses minus the 120-face cap. Otherwise the length bands imply B lies in A∪C and A∩C lies in B. Let t = |A∩C|. Then |A∩B|+|B∩C| = 55+t. If comparison 3 (D) shares that category, C\A lies entirely in D's length band, giving 53−t ≤ 29. If D is in a different category, A∪C and D must fit the cap as disjoint sets, giving 109−t+29 ≤ 120. Even the latter case therefore forces the larger B intersection to be at least 37.

For IT and RF, if A and B share a category, their length bands are identical or nested, so their intersection is 59 or 58. Otherwise A and B are disjoint; they already account for 118 or 117 of the allowed 120 reference faces. C has 50 or 51 faces, of which at most 2 or 3 respectively can be outside A∪B. It can overlap only one category, so one pair shares at least 48 and the other pair involving C shares none. The anonymous replay fixtures satisfy **all five** previous counts and attain the lower bound in each edition. These are sharp only in this count-and-category model. The actual matched pair, control positions, and distinct physical folios are not known; none of the three versions is an independent manuscript.
