# C151-P | Do the eight shared written characters line up better than rearrangements?

**Not under the main rule.** We compared the two printed examples, not new manuscript transcriptions. Under equally weighted cuts with widths 1–12, the actual eight links yield **0.019301 matching pairs per joint cut**, versus **0.017379** averaged over all 40,320 assignments. Of those, 6,443 score strictly higher; one ties (the actual assignment). The tie-inclusive rank fraction **6,444/40,320 = 15.98%** misses the prespecified 5% rule.

This is a **sum across eight pairs**, not an individual match probability and not the number of pairs that can all be made to match at once. [C131-X](../c131-cross-item/) concerned existence under favorable cuts; [C142-T](../c142-permutations/) used transcription-specific targets and joint feasibility. There is no reason their ranks should be the same.

## Two previously studied examples

The only supplied texts are J. Stolfi's [September chicken example, post 834](https://voynich.ninja/thread-4746-page-84.html), and [October bee example, post 1033](https://voynich.ninja/thread-4746-page-104.html). These are selected public claims, not newly identified sources or out-of-sample predictions. We do not redistribute their texts.

* Use the 72-character Han line and the 361 lower-case EVA letters with 15 bracketed candidate spans in the chicken example. From 6,435 ordered subsets choose the unique eight minimizing the sum of squared differences between EVA gap length and five times non-marker Han count (minimum 106). Unselected candidate letters remain ordinary input.
* Bee: Han column (A) through (C32), omitting (A1), and the four EVA rows under the 236-letter candidate joined at the three primary markers; five selected spans in all, as in C131. The first ledger row commits to all four exact UTF-8 strings, all marked positions, all slot IDs and all fifteen target gaps. Neither letter changes nor transpositions are allowed.
* Exclude marker identities. Eight remaining distinct characters occur once in each example. Order both sets by the first example so diagonal entries connect equal characters. The 87 other occurrences are all free, even where another spelling would imply equality. We do not use proposed meanings, word boundaries, or a key.

## Measure and comparison

Every legal way of cutting each full gap into its prescribed number of nonempty slots counts once; gaps are independent. For a slot, count cuts giving each spelling by multiplying allowed prefix and suffix composition counts, and counts from uninvolved gaps on the same side. Sum the products of the two marginal counts for each shared spelling at least t letters long. This gives a matrix of counts M, with denominator Ω equal to the product of all 15 gap counts. Each of the 16 marginal masses, multiplied by the other side's number of cuts, must recover Ω. Expected matching pairs for assignment p are the sum of M[i,p(i)] divided by Ω. No independence of slots within a gap is assumed. The sum of all permutation numerators must equal 7! times the sum of M; this and all ranks are exact integers.

Tie-inclusive numbers at least as large as the actual assignment, out of 40,320:

| Width | t ≥ 1 | t ≥ 2 | t ≥ 3 |
|---|---:|---:|---:|
| 1–12 (primary at 1) | 6,444 | 5,177 | 940 |
| 1–8 | 588 | 2,454 | 3,424 |
| 1–361 | 12,077 | 8,312 | 388 |
| 2–12 | 7,031 | 7,031 | 696 |
| 2–8 | 2,040 | 2,040 | 3,192 |
| 2–361 | 9,639 | 9,639 | 358 |

The threshold filters the matched spelling, not the cut space. The gate requires positive diagonal mass and at most 2,016 assignments at least as high. Five of eighteen settings qualify, including several requiring longer matches; these coupled sensitivity checks do not replace the primary test. For example, width 1–12 at threshold 3 ranks high yet yields only **0.001651** expected matching pairs. The comparison is descriptive under an intentionally artificial cut measure, not an error rate for historical writing or a test of Chinese, other languages, or translation.

## Local verification

From this directory, modern Node.js with BigInt and Unicode property escapes, no dependencies, downloads or writes:

```
sha256sum -c SHA256SUMS
node marginals.cjs --toys
node marginals.cjs --aggregates
node marginals.cjs /path/to/authorized-post-834-display.txt /path/to/authorized-post-1033-display.txt
```

The last command requires lawfully obtained line-oriented plain-text displays with marker syntax preserved. A changed presentation may fail parsing; source fingerprints must not be loosened. Tests cover 336 miniature configurations (2,201 legal joint cuts), impossible and tied inputs, and exact assignment checks. The two in-memory computations used separate implementations and each re-obtained its input ledger before evaluating the new score. The export's toy and aggregate paths were checked separately in Node; the raw-file interface was not separately exercised on files written to disk.

`expected.jsonl` row 1 is the input commitment described above and [subset count, best score, multiplicity]. Row 2 has [minimum width, maximum width, Ω, statistics] in table order. Statistics are [threshold, actual, sum, minimum, maximum, higher, equal, lower, matrix SHA-256, score-list SHA-256, gate]. The four numerator fields, Ω, and integer entries in the two hashed arrays are decimal strings. Order is ascending row-major and lexicographic permutation order including the identity. SHA-256 uses compact ASCII JSON plus LF except for the four raw source hashes. No individual score, link, spelling, or proposed key is supplied.
