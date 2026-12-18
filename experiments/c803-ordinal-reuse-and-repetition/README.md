# C803, C804, C806 and C807: reuse in ordinal lookup and a restriction on one star-label model

Two separate archive scopes are audited here. No new physical position, word or source reading was accessed. The old C805 publication-scope inquiry remains unverified and is not included.

## C803: some right-ordinal hits cannot be left-ordinal hits, but later gaps need add no new positions

Use the fixed C239/C510 strict ordinary comparisons. A lower editorial word position can be indexed within an edition by face, lower numbered text row, and lower word ordinal. For any one allowed row-number gap g (1, 2 or 3) the predecessor row at that gap is uniquely defined in the admitted archive. Only cases with two different upper-word candidates were scored. Thus the left and right exact-hit sets at the same gap are disjoint on that coordinate space. They may overlap across different gaps.

Let Lg and Rg denote the hit sets. At least max(0, |Rg| minus the sum of |Lh| at the other two gaps) members of Rg cannot occur in the union of all three Lh. The mirror statement exchanges left and right. These are lower bounds from aggregate data, not identities of the affected positions.

| Edition | Gap 1 right hits not covered by any left predictor, odd / even lower-quire group | Gap 1 left hits not covered by any right predictor, odd / even |
| --- | ---: | ---: |
| ZL | at least 7 / 6 | at least 4 / 7 |
| IT | at least 4 / 2 | at least 0 / 0 |
| RF | at least 4 / 2 | at least 0 / 0 |

In ZL the complete right-choice and left-choice unions therefore contain different successes (at least 13 and 11 exclusive successes respectively over its disjoint lower-row parity groups). Neither contains the other. The six cases cannot be pooled into independently attested physical word positions, and the zeros are unconstrained lower endpoints, not observed absences.

In every parity group the counts allow every gap-2 and gap-3 right success to sit among the gap-1 left successes, and every corresponding later left success among the gap-1 right successes. The two gap-1 sets are disjoint, so these placements are mutually consistent. By spreading the assignments as needed the abstract construction attains both of the directional lower bounds. Therefore even the numerical right advantage at gap 2 cannot force any new successful positions beyond those already reached at gap 1. The witness construction respects the fixed per-gap disjointness and success counts; it is not a reconstruction of the actual word or line coordinates or counts at physical separations. This complements the earlier total-hit upper limits in C606 rather than establishing an overall best reading direction.

## C804: the reported star-group shapes cannot both be exact one-letter-per-letter versions of the same name

Use the earlier location-specific C285–C288 and C300–C302 comparisons, not the whole folded-page population. H and U report the same five-character form. V reports the same four leading characters but a different fifth character. The respective distinct permutation counts 60, 60 and 120 establish that H and U have exactly one doubled letter, while V has five distinct letters. Since the first four characters are shared and distinct, H/U's terminal character repeats one of the four and V's terminal character is new. No particular letter is identified.

Injective character relabeling preserves repetition, even if it is independently fit to each historical version; the corresponding letter-count shape also survives free reorderings within a word. Thus no one-to-one character model with untouched source positions can take all three archived forms to one fixed five-letter target. This restriction does not determine which recorded form represents the ink. The two other positions that were covered in all three versions by the written-unit inventory are unassessed under this new criterion: their five-position repetition partitions were not published in these counts. An anonymous repetition pattern can exclude some target spellings, not identify two different names sharing that pattern or arbitrate the image's referent.

## C806: what is necessary to make the normalized variants agree?

One shared deterministic map can make the two forms identical only by mapping their two different terminal inputs to the same output. A fixed target can be obtained exactly by such a map if and only if it puts the two positions that are already equal in H/U into one equality block. From the five active input characters a compatible target with k distinct output characters needs 5 minus k merges of input classes. One merge suffices for the anonymous four-type target with exactly the H/U repetition. No deterministic map can produce an all-distinct five-character target from H or U: already equal inputs remain equal. These are statements about this conditional character model, not an assertion that the text uses one phoneme per character.

As a different sensitivity analysis, allow an independent injective assignment for each historical version, with enough unused output symbols outside the target to assign any unmatched input classes, followed by independent single-position substitutions in a fixed five-position target pattern. For V, the maximum number of positions retained without substitutions is the number k of distinct target characters: each target type can preserve at most one of V's distinct source characters. For either H/U version, place its one source repeated pair at two fixed anonymous positions. The maximum number M of retained positions is k+1 if the two positions lie in the same target block, k−1 if they lie in two different one-position target blocks, and k otherwise. Proof: the one repeated source is the only way a target block can retain two slots; if it is forced into two distinct singleton targets, at most one of them can be retained; in the remaining case, maximum matching can give each target block one source. We enumerate all 52 equality partitions of the five positions as an independent check. Choosing an artificial representative repeat position among the leading four does not change that aggregate partition histogram.

The minimum total edits across the three **recorded forms** are one for the target having the H/U repetition pattern and two for an all-distinct target. The totals count source representations, not independently attested errors or incidences in the manuscript; H and U are not independent samples of true writing. The prior C592 distinguished the matching terminal observation from a complete form and the referent test. Here the equality structure supplies an additional necessary condition, not terminal adjudication or a proposed reading.

## C807: reuse is forced at lower rows, not necessarily at the same word slots

For each of gaps 1–3, C239 counts one contributing lower row whenever at least one ordinal prediction opportunity survived there. Pool these counts by numbered lower-row identity, which may occur at up to three gaps. All lower and upper rows eligible as endpoints contain at least five words. The onset training totals in the same archive provide a slightly larger admitted universe of clean rows with at least four words. Within each face contributing a comparison, its earliest numbered row in that larger set cannot be a lower row at any of the three gaps: a qualifying upper endpoint would have to be an earlier row in that set. The face union is at least the largest single-gap face count. Subtract that many faces' first rows from the larger row universe to upper-bound the distinct lower rows. Excess gap-specific uses, divided by two and rounded upward, lower-bound the number of lower rows used at two or three gaps.

Pooling both quire parities within each edition, this forces at least 50 repeated lower rows for IT and 132 for RF. For ZL the archive supplies no positive lower bound by this test. Without a parity-stability assumption, the parity-stratified counts can only subtract the number of all clean rows with at least four words in that parity and do not subtract each face’s first row from that fold without the additional condition. If parity were separately confirmed stable within each contributing face, such subtraction would strengthen the IT total to 53 and give RF 5 in the odd and 127 in the even groups. That metadata condition has not been verified; the pooled bounds do not use it. Repeated rows are not repeated word positions, independent observations, physical line separations or shared meanings.

## Replay

```bash
sha256sum -c SHA256SUMS
node replay.cjs ../c239-line-structure/expected.jsonl ../c507-marker-support-and-ordinal-contrast/expected.jsonl ../c287-seven-star-label/expected.jsonl ../c300-star-candidate-specificity/expected.jsonl ../c498-star-witness-dependence/expected.jsonl | diff - expected.jsonl
```

The five aggregate inputs are individually SHA-256 checked. The earlier scope and roles were checked statically; earlier code was not run on the underlying documents. The bundled wrapper ran through in-memory file, hash and stdout adapters. Independently reproducible manuscript readings: zero.
