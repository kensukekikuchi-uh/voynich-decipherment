# C636–C642: reference choice, sample membership and reuse are separate

This revisits the archived IT even-held contrast after an editorial break. The old table has three shared quire IDs whose sign is negative in the face-adjusted summary and positive in the quire-adjusted summary. It does not give the quire-adjusted statistic evaluated on the very same five marked rows admitted by the face arm. The fixtures here are **continuous scalar relaxations** of that reported target/reference aggregation, not restored words, precise row locations, discrete trained character scores, or the original code's training data.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c239-line-structure/expected.jsonl ../c239-line-structure/replay.cjs | diff - expected.jsonl
```

## C636: preserve the reported summaries and matching structure

Use 53 hypothetical marked rows in 18 anonymous faces. The five face-supported rows form four (face, length) classes: two rows with two references, and three singleton rows with one reference each. This gives five distinct face references, seven uses and support in three anonymous quires. Give every such class one additional same-quire reference, without changing which references are on its own face: nine distinct quire references with twelve uses for the same five targets. For the other 48 marked rows, one 25-row class has 12 references and 23 singleton classes have 15 six-reference and eight five-reference pools. The totals for those rows are 142 distinct references and 430 uses. Thus the full quire arm has 53 targets, 151 distinct references and 442 uses. The matching counts model one continuous scalar per reference row and target row, and on the shared subset explicitly put every face reference inside the quire pool.

Marking signs, quire signs, eligible marked-face count, weights and adjusted scores are checked against all the reported **target and reference** summaries for this fold. The two additional raw fields describing training pool size are archived context, not constraints used to train a model in these examples. The fixture means are chosen within the archived rounding precision. We do not reconstruct the historical words, actual grouping, or the original finite alphabet score grid.

## C637–C638: opposite outcomes on exactly the same five target rows

Both synthetic worlds reproduce the same unadjusted, quire-adjusted and face-adjusted aggregate counts, rounded means and signs. In both the five face-supported rows have raw actual mean about 0.017543 and their face reference mean is about 1.444896. In world A put the same high reference mean on the quire controls of those five rows too; all five still have negative quire-adjusted scores averaging −1.427352. For those five rows in world B, change just their additional quire references so their quire mean is −0.5; all five now have positive quire-adjusted scores averaging +0.517543. In each world the remaining quire-only rows can have a reference mean that matches the old complete-sample aggregate. In particular, all four quire-adjusted group sums are positive in both worlds and all three face-adjusted group sums are negative.

These examples show what the *reported summaries* alone do not identify in the explicit scalar relaxation. We do not claim both constructions can occur under the unreported discrete character-profile scoring grid, or that either describes the manuscript. They illustrate the confounding of which actual marked rows are sampled and what ordinary reference is used, even granting the stronger hypothetical nested-reference condition.

## C639: the missing statistic is a paired comparison, not another overall mean

For the same five marked rows, report the quire baseline on those rows. Their existing raw mean is fixed in the archive, so the sign of their quire adjustment would be the sign of that raw mean minus the **same-five** quire reference mean. A matched quire-level comparison would additionally need the paired signs or sums on those same rows within each shared quire. Larger totals over different usable rows cannot substitute. This paired quantity has not been extracted from the archive. No difference here establishes a physical direction, a glyph class, or manuscript meaning.

## C640: comparison uses are not pairs that can be taken without reusing either row

In the same-face arm, a class with m marked rows and u ordinary eligible rows of the same length is a complete bipartite comparison. At most min(m,u) pairs can be chosen without reusing either row. Different classes do not share either kind of row, so those minima add. Using the archived totals M (marked rows), U (distinct ordinary rows) and N (comparison uses), the replay enumerates all anonymous class-size partitions with sum m=M, sum u=U and sum m·u=N, using a residual integer state. These are sharp bounds in the archived count model:

| Edition | Held even: maximum non-reused row pairs | Held odd: maximum non-reused row pairs |
| --- | ---: | ---: |
| ZL | no eligible comparison | 4–12 |
| IT | 3–5 | 3–28 |
| RF | 4 exactly | 4–35 |

For example, RF even has six marked rows, six distinct controls and 11 uses, but at most four pairs can avoid any row reuse. IT odd has 39 marked rows and at most 28 pairs without reuse even at the favorable anonymous endpoint. If the aim is to pair every marked row and the maximum non-reused matching has size p, at least M−p of those assignments have to reuse a control, and this is achievable by extending a maximum matching with one eligible control per remaining target. No physical-row independence follows even when a pairing avoids reuse.

## C641: a small cohort can have many matchings without gaining new rows

The two RF-even anonymous class lists are (1,2),(2,3),(3,1) or (1,3),(2,1),(3,2), listing marked and ordinary rows respectively. Each has maximum size four and exactly 36 possible size-four matchings when the rows are distinguished as labels. This counts decisions among rows within one eligibility graph, not new independent hypotheses, physically matchable events, or evidence for selecting the most favorable one.

## C642: a full no-reuse assignment is never protected against arbitrary loss of one eligible ordinary row

To match all marked rows while using each control at most once even after an arbitrary single eligible control is lost, every nonempty class must have u≥m+1. Writing Δ=U−M, the number of classes would then be at most Δ. For positive Δ, summing m·u≥m·(m+1) and applying the sum-of-squares bound would imply N≥M+M²/Δ. The only nonempty archived cells with positive Δ are ZL odd and RF odd, for which the required minima are 48 and 342 comparison uses (the second arithmetic lower bound is 341.25, and counts are integral), but the observed totals are 24 and 82. The other nonempty cells have Δ≤0 and cannot tolerate arbitrary loss while keeping all target assignments distinct. With no eligible comparison there is nothing to score. This is a structural limit with eligibility held fixed, not an actual lost transcription or a mandate to score unsupported rows.
