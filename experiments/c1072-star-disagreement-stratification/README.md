# C1072–C1075: stratify the f68 disagreement comparison before interpreting the pooled rate

| Pinned archived unit | README.md SHA-256 | expected.jsonl SHA-256 |
| --- | --- | --- |
| `experiments/c1067-star-overlap-crosswalk-bound/` | `4914fe7f5990bde7e1ad9a4839f93b187b1edf074e702d2b3a110ab1ed5a3b85` | `5d377824212bbf04e7131a928d4b7f7e624e3345211fc478d40a93bf04bf20cd` |
| `experiments/c501-site-disagreement-and-consensus/` | `1b81a70dcbca73826cab1bdbf828abc4f8fcfd490d5b1e889cc3f4afee3b0d04` | `3fb00f31f62d4bca857ed33aaa1e5b1d299770ad6e896562a4a7dc3b4d15a492` |

C1067–C1071 found that H/V necessarily disagree more frequently than the **other pair categories pooled across the three panels**. Could that result coexist with H/V having an equal or lower observed disagreement rate inside every panel? This sensitivity analysis compares the same positional witness pairs, no new matches or manuscript material.

## C1072–C1073: at least one positive comparison inside a panel is forced

The total paired counts and differences by panel are (73, 10), (108, 30), (19, 9). The H/V denominators are (24,18,7) or (25,18,7). Let h be one panel's H/V disagreements, m its H/V pair count, and D and N its all-pair disagreements and count. Its H/V minus pooled-other rate is `(Nh−Dm)/(m(N−m))`. This difference would be nonpositive exactly when h≤floor(Dm/N), giving upper bounds 3, 5 and 3. The total could then be at most 11, contrary to the joint lower bounds 13 or 14 from C1067–C1071. Thus some panel has a positive comparison; the actual panel is not identified.

More precisely, under the anonymous margins, the largest of the three panel differences is at least **1/15** (6.67 percentage points) when the H/V denominator totals 49. If every difference were strictly below 1/15, the H/V disagreements per panel would be at most (4,5,3), summing to only 12. At total denominator 50 the analogous lower bound is **23/240** (9.58 points); strict inequalities then cap the three counts at (4,6,3), summing to only 13. The anonymous configurations (4,6,3) and (5,6,3), respectively, attain those lower bounds in the aggregate construction. They are not observed counts. If the denominator is 50 and r2 is nonpositive, r2 contributes at most five and r1 plus r3 must contribute at least nine. Since each contributes at most five, both r1 and r3 are positive in this case.

## C1074: not all common weight choices give the same comparison

A common-weight difference uses **identical** panel weights for H/V and other pairs. It is not the old pooled difference with naturally different group sizes. With weights proportional to the archived totals (73,108,19), the gap remains positive in both denominator cases; its minimum is 1171/392000 (about 0.30 percentage points) and 3939/112000 (about 3.52 points), respectively. With equal weight on each of the three panels, the anonymous possibilities include both signs. These are post-hoc sensitivity choices, not independent thresholds, and no inference is made for arbitrary weights. The comparison does not control which particular other editions form the pool within each panel.

## C1075: scope

An editorial disagreement is not a verified misreading. Witness pairs share positions and textual history. No p-value or independent-trial assumption applies to these arithmetic bounds, and no manuscript glyph, position's true spelling or referent is newly determined.

`node replay.cjs | diff - expected.jsonl`

The source-free replay enumerates compatible anonymous count allocations with exact rational arithmetic. It reads no original file or source-dependent replay.
