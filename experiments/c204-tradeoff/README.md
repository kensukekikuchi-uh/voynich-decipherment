# C204-E | How many matches must be given up to retain the common starts?

[C115-E](../c115-editorial/) fixed the number of matches at its optimum. We drop that requirement. The two completed C115 price certificates remain valid away from the optimum and even give a bound under face reordering and some longer segments. **These are necessary bounds, not attained counts.**

Use the same W1 comparator (359 first blocks with headings from Chinese Wikisource revision 2490492, not the source author's exact edition), three normalizations and all rows of the same 23 faces as in C115. A match uses a distinct block in any order. Each 主治 requires one of three marker spellings with all other Han characters assigned lengths 1–8 freely per occurrence. A normalized unknown counts as one letter, never a part of a marker (V); in U any segment with an unknown fits any block. Editorial starts are integer addresses in common between ZL and IT, not corroborated historical divisions or stars. The same 276 addresses also project to RF. All 23 face beginnings are in the intersection: 253 marks are internal.

## From a fixed solution to a bound on other partitions

For any number n' of pieces, each of 1–7 complete rows and confined to one face, let h' be the number matched, j' the number of starts on common marks. Use one C115 record, writing L for λ, P for the sum of the nonnegative source prices and t for the signed price per piece. Each legal path has

    D j' + L h' ≤ P + t n' + Z.

Indeed a matched piece can claim L minus its source price in addition to the marked-start reward. The total of used prices is at most P, since indices are not reused. Z is the sum of *unrestricted-length path* maxima for the reward minus t per piece, not the optimum subject to 330 pieces. This fact, checked against C115's two path recurrences, is essential: no new path calculation on the manuscript was performed here.

Arrange the 23 faces in any order without changing row order inside a face. Partition the resulting linear stream into 330 segments, and let h be the number claimed as matches. Suppose K face boundaries lie inside segments. Split at every such join. Further split each resulting piece of length l at intervals of seven rows, making b more cuts in total, counted as the sum of floor((l−1)/7). These two operations restore legal C115 lengths and faces. Discard any match that was split. At most K+b distinct matches can be lost, even if the original long or crossing segments were granted automatic credit. Keep the original assignments on uncut segments. If q of the 253 internal marks were retained, then

    n' = 330 + K + b,    h' ≥ h − K − b,    j' ≥ 23 + q.
    D (23 + q) + L h ≤ P + 330 t + Z + (L + t)(K + b).

This holds separately for each of the two completed ledgers. In all rows D and L are positive and L+t nonnegative. Thus caps on K and b can safely replace their actual values. Use both integer inequalities, taking the tighter bound and rounding down. For reporting, constrain only 0 ≤ h ≤ 330 and 0 ≤ q ≤ 253. The first incomplete attempt is checked for arithmetic but not used. No assertion of sufficiency follows, and a favorable cap does not certify existence.

## How far below 330?

Lower bounds on unmatched segments for retention of **all 253 internal starts**. No crossed joins means all 276 marks are retained.

|Ledger|No joins, b=0|Up to 22 joins, b=0|No joins, b≤7|Up to 22 joins, b≤7|
|---|---:|---:|---:|---:|
|ZL V|75|42|65|32|
|IT V|42|9|32|0|
|RF V|74|41|63|30|
|ZL U|108|64|94|50|
|IT U|74|41|64|31|
|RF U|137|93|123|79|

The rows are **certificate-specific**, not six optima. The order of bounds from different price vectors need not reflect the actual order of optima. In particular, the IT V zero in the final column is not evidence for a full matching. A post-comparison implication is that a V match is also a U match, so the U lower bound on losses also holds under V, *including* in that cell. The fact that an easier test yielded tighter bounds here does not mean it is harder to match under U. The aggregate retains the original ledger-specific results.

## Aggregate reproduction

Keep the adjacent C115 directory. Offline with modern Node:

    node check.cjs --toys
    node check.cjs --full

The V8 check used an in-memory file adapter and the pinned C115 ledger, not the source texts. Synthetic cases compared 6,720 ordered partitions and 116,167 partial assignments, including crossed faces, long segments and negative prices t. There were also 45,608 integer comparisons of the inverted bounds. A separate implementation agreed on the aggregate output. To verify the original prices and path maxima independently one must return to the C115 input checks and recomputation. We have not authenticated the author's text or its breaks.

The single JSON line maps each C115 key to [previous match optimum H, maximum retained marks at H, grid]. Grid rows are [K cap, b cap, upper h for q=253, corresponding lower 330−h, pairs of [required h, upper q]]. A negative upper bound is represented by −1. The requirements are 330, 329, 301, 297 and H, with deliberate repeats. The optional seven extra cuts are a sensitivity test, not an observed count.
