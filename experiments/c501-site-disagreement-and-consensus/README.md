# C501–C506: witness-pair differences are not site counts or consensus

Use only the previous C295–C297 and C285–C288 aggregates and exact method files. Run:

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c295-disagreement-opportunities/expected.jsonl ../c295-disagreement-opportunities/replay.cjs ../c287-seven-star-label/expected.jsonl ../c287-seven-star-label/replay.cjs | diff - expected.jsonl
```

The earlier method files are hashed, not executed. No old transcription, string, original image, position key or new external source is opened. H/R/U/V are editorial versions, not independent manuscript objects. The three panels are on one physical folio.

## How many positions actually have inconsistent records? (C501)

C296 reports 200 same-position record pairs from 50 comparable positions among 63 numbered positions. A position with four admitted versions contributes six pairs, while one with two versions contributes a single pair. The 49 disagreeing pairs therefore do not identify the number of distinct affected positions.

The two earlier methods pin the same canonical historical S/X records. The target and the curve are present in the canonical pins but excluded from the comparison arms of both methods. C296 also excludes a hypothetical zero-numbered X record. In r3 its 20 records in comparable positions plus two single usable multiword records already use all 22 admissible C287 comparison records, so that parsing difference cannot contribute any extra usable r3 record. C287 shows R is absent in r1 and r3, so only r2 can have four admitted versions. The frozen marginals and total pairs give occupancy profiles ordered from zero to four admitted versions: r1 (1,3,1,24,0), r2 (0,6,0,0,18), and r3 (1,2,1,6,0). At a site with k admitted versions (2–4), treat the groups with identical recorded spelling as an integer partition of k. There are k(k−1)/2 total pairs, of which the within-group pairs agree. C296 has no boundary-only disagreement, so all remaining pairs differ after dropping editorial dots. For the four pairs involving a multiword record there are no agreements or boundary-only disagreements. Thus each such record is a singleton block in this aggregate model. Retain the exact pair totals, the number of comparable sites, the number of comparable sites containing a multiword record and the four corresponding mismatching pairs. The replay exhausts the compatible anonymous count structures, not actual positions.

| Panel | Comparable positions | With a spelling disagreement | Without a strict majority spelling | Retain a strict majority spelling after any one version loss |
| --- | ---: | ---: | ---: | ---: |
| r1 | 25 | 4–5 | 0–4 | 19–21 |
| r2 | 18 | 5–10 | 0–7 | 11–18 |
| r3 | 7 | 3–5 | 1–3 | 2–3 |
| Total | 50 | 12–20 | 1–14 | 32–42 |

Thirteen positions have fewer than two admitted versions and are not scored. These are exact separate endpoints of the stated count model; a single arrangement need not attain every endpoint at once.

## Changing from a pair to a site can change the apparent ranking (C502)

For differing pairs the rates increase r1 10/73, r2 30/108, r3 9/19. For sites with at least one written disagreement, r1 is guaranteed lower than both r2 and r3: 5/25 is below 5/18 and 3/7. The r2 and r3 site rates can take either order within the frozen constraints. This is a comparison conditioned on having multiple usable editorial records, not an estimate of which panel has more errors or a difference in underlying language.

## A strict majority need not be available (C503)

A spelling has a strict majority only when its block size exceeds half of the admitted versions at that site. Even without knowing the exact site identities, at least one comparable r3 position has no strict majority. An elementary lower-bound check: the four multiword-involving pairs are distributed across two sites, as either 1+3 or 2+2. In the former case the one-pair site has two conflicting records. In the latter case both sites have three admitted records. If either lacks a majority the lower bound already holds. If both have a majority, each uses exactly two differing pairs, leaving five across one two-record site and four three-record sites. If all those remaining sites had a strict majority, their disagreement-pair total would be even (0 in a two-record majority, 0 or 2 in a three-record majority), contradicting five. At least one site has to abstain from an exact majority decision.

## Losing a version is stronger than simply finding an initial majority (C504)

To call a site deletion-robust here, require that at least two versions remain, and the same spelling still has a strict majority no matter which one admitted version is removed. With k admitted and largest block m, that is k≥3 and 2(m−1)>k−1. In the current model this is all three agreeing when k=3 or at least three agreeing when k=4. Thirty-two to 42 of the comparable positions can have that property. Attention to lost-record and unresolved-majority cases matters for any future benchmark, but majority support or its resilience cannot provide the independent true writing, let alone a reading.

## Dropping a version can change the sample as well as the vote (C505)

For r3, all six usable U records belong to the six three-version positions. The only two-version position is therefore H/V. The two one-version locations are both H-only; C296's two multiword-containing positions without a comparator coincide with those singleton locations. That leaves one numbered position with no usable version. Dropping U would retain all seven originally comparable positions; dropping H or V retains six. This inference is about which versions are admitted, not agreement of their spelling.

In r1, the one pair-only site could carry any of H/U, H/V or U/V under the known margins. Dropping a version keeps 24 or 25 of the originally comparable positions depending on that unknown pair. In r2, all 18 originally comparable sites remain comparable after any one version loss. These comparisons do not add sites or change admission rules.

## Could one particular r3 pair account for the observed disagreements? (C506)

Keep the six H/U/V positions and the one H/V position, all anonymous. Assign spelling-equality partitions to the labeled versions rather than using only block sizes. Constrain the same total of nine differing pairs, the two comparable multiword positions and the four pairs involving a multiword form; each such pair differs. Among the 15 distinct compatible triples of disagreement counts (not 15 data samples), H/U can have 0–4 disagreements among six pairs, H/V 1–5 among seven, and U/V 0–4 among six. H/U and U/V both zero is impossible, though either alone can be zero; three disagreements for each pair is possible. These bounds do not identify which pair actually differs more, which edition best represents the ink, or the meaning of the strings.
