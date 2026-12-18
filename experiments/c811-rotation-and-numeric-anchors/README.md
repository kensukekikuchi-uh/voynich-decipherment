# C811, C813 and C814: numeric identifiability depends on stating a model and fixing genuine anchors

C811 uses the already reviewed C303–C304 catalogue counts of *figure-near* labels on two historically transcribed zodiac panels, recorded in the lead checkpoint. The original source is not reopened, and there is no machine-readable old C303 replay in this unit. C813 and C814 are exact finite-model checks on hypothetical conditions. They do not assign any number to the manuscript. The additional C812 transfer idea from a known row-sum control remains unscored on the manuscript.

## C811: an exact periodic total is impossible for the observed figure-near count

The checked figure-near counts are 29 in the Pisces panel and 15 in the Aries panel. The separately described label near a central star, star counts themselves, and later-hand names in the centre are outside these two counts. No category is added to get a convenient total.

Consider the fixed model in which Pisces figure-near labels are registered as one integer number of occurrences per cell on a 30-cell ring. Empty cells and more than one occurrence in a cell are allowed. If that complete count pattern were unchanged under any nonzero uniform shift s on the ring, every orbit under that shift would have common length q = 30/gcd(30,s), which divides 30 and is bigger than one. The total count would be a multiple of q, since every cell on each orbit would have the same count. But 29 is coprime to 30. Thus no nontrivial exactly periodic pattern can have that frozen count on the assumed grid. Neither registration to those 30 cells nor completeness has been observed; the result does not exclude a ring with missing or exceptional instances, or any number reading.

Even without a geometrical ring, requiring the same positive number q of equal-count repeating sectors for both panels forces q to divide both 29 and 15, giving only q = 1. If a narrower model also requires q to divide 30, changing the two totals by unit additions/deletions to the nearest eligible multiples needs at least the following number of count edits:

| q | 2 | 3 | 5 | 6 | 10 | 15 | 30 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Minimum total count edits | 2 | 1 | 1 | 4 | 6 | 1 | 16 |

With just one allowed count edit, the only repair of the two totals that passes a nontrivial divisor condition is 30/15, allowing q = 3, 5 or 15 by counts alone. This is not permission to reclassify the central label or evidence that any such edit or period is correct. Positions can impose stricter requirements.

## C813: lack of symmetry of the observed pattern does not choose the numeric direction or origin

Consider a different conditional model. Fix 30 physical slots forming a simple cycle, numeric categories 1–30 used exactly once, and require that neighboring physical slots hold cyclically consecutive numbers (including 30/1). That last requirement is essential: physical adjacency of the slots alone, without a numeric adjacency constraint, permits all 30! assignments. Under the order constraint there are exactly 60 assignments: 30 choices at one slot, and either orientation. A correct number assigned independently to one fixed slot leaves two choices. A second consistent anchor fixes orientation except when the slots are antipodal, in which case both orientations agree at both. An inconsistent observation can instead reject the model. Knowing an empty physical slot without its independently established number does not supply a numeric anchor.

For any two model assignments with the same orientation but different origins, no slot agrees. Assignments with opposite orientations agree only at solutions of 2i = c modulo 30; there are either none or exactly two antipodal slots. For k positive independently chosen anchor slots, the minimum Hamming distance among the 60 candidate value vectors on that slot set is therefore k-1 if the set contains no antipodal pair, or k-2 if it does. The guarantee against e arbitrary wrong anchor values and s known missing anchor values requires a minimum distance greater than 2e+s. In particular, one known erasure with no wrong values requires at least three slots with no antipodal pair, or four when such a pair is present. A single wrong value requires four or five respectively; a wrong value plus a known erasure requires five or six. These are exact guarantees in the stated finite model, not counts of realistic independent witness mistakes or physical positions we possess.

C811's rotation applies to the observed occupancy pattern, whereas C813's offset changes the numeric values assigned to a fixed grid. Even a spatially asymmetric occupancy pattern cannot choose one of those value assignments if no independent numeric value is linked to it. No particular Pisces, Aries, or other manuscript slot is assumed to have any independent numeric anchor.

## C814: sums do not distinguish symbol values that enter in the same count column

Suppose row correspondence and the observed symbol-count matrix have already been fixed and an injective numeric solution exists. If m distinct source symbols have identical count columns, the row sums depend on the sum of the m values rather than which value belongs to each symbol. The m! permutations of those distinct values preserve all observed row sums. For several such classes the corresponding ambiguity factors multiply. If their class value sets are known and the only remaining freedom is those within-class permutations, if each anchor gives the exact value of only one symbol, then anchors for m-1 distinct members of a class are necessary and sufficient to fix that class. If those sets are not known the product describes an ambiguity orbit, not the entire solution count. A measurement may help with both direction and a letter-value assignment, so numeric and spatial anchor counts may not simply be added.

The replay checks a toy row with three equally counted symbols and distinct values 2, 6 and 7, producing row sum 30 when each occurs twice. The six assignments reduce to two after one exact symbol-value anchor, and one after two. A separate toy example with classes of sizes three and two gives 12 assignments reducing to one after two and one direct anchors respectively. These examples are not the real known row-sum control or actual manuscript symbol columns. The identity of such columns or class digit sets, and the exact transfer of any known control row to a manuscript slot, are not established.

## Replay

```bash
sha256sum -c SHA256SUMS
node replay.cjs | diff - expected.jsonl
```

The C303–C304 counts were confirmed in the older restricted catalogue audit and transcribed as numerical inputs here. The replay checks counts and finite-model invariants, not the original page or the older verification. No original labels, images, coordinate assignments, or numeric values for any actual manuscript symbol appear. Independently verified manuscript readings: zero.
