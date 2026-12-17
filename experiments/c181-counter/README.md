# C181-N/T | What a five-count on f49v would predict

If numbers cycle down the lines, restarting at 1 at the next two paragraphs, and four places of a repeated five-position pattern keep their values, **the two breaks would have to follow lines 8 and 15, or lines 9 and 16**. The difference is which line has the initial 1. A zero-error five-count without two changes of phase is impossible under those assumptions. Neither set of breaks has been verified on the manuscript.

## What the sources actually say

* René Zandbergen, [Quire 7, f49v](https://www.voynich.nu/q07/index.html), General description and Text: numbers 1 to 5 beside **lines 2–6**, 26 lines, 26 separate signs, alignment described as mostly accurate, and apparently three paragraphs. A hand resembling that of the foliation is not proof of identity or date.
* The same author's [writing survey, f49v row marked SEQ](https://www.voynich.nu/writing.html) locates the numbers beside the **first five separate signs**. Both elements could have been added later. These are different units of reference. A strict order-preserving one-to-one pairing of 26 signs to 26 lines would identify sign j with line j. The two descriptions cannot both give the same five pairs **under that extra condition**. With a local offset or a looser description there need be no conflict. These are not independent physical readings.
* A separate [published interpretation, f49v column section](https://www.cascade.training/pages/corpus-review/voynich.html) reports three instances of a pattern beginning at positions **2, 10, 17**. This is a premise for a conditional test, not verified recurrence data. The test here is ours, not a claim that the source proposes a continuous count. No sign values, character strings or solutions were taken from a transcription.

## Finite test

For the calculation assume one sign per line. Let s be 1 or 2; the five positions beginning at s must equal 1 through 5, respectively. Start with value 1+((j−s) mod 5) on line j (positive modulus). In the second case the first line thus has phase 5. Choose zero, one or two distinct paragraph breaks among the 25 internal gaps. After each break restart at 1 (R), or as a sensitivity test allow any first value (F). A redundant restart that leaves the phase unchanged is allowed. Each subsequent line increments the counter cyclically.

For each selected offset k in 0–4 require the same number at positions 2+k, 10+k and 17+k. Mask bit 0 means k=0. Offset groups need not have different values. This only asks about specified equalities, not all marks on the page. The cost is the smallest number of exceptions to those equalities, not edits to the manuscript. The five numbered positions cannot be exceptions. For each triple this is the number not sharing the fixed value, or three minus the maximum multiplicity if none is fixed. Each triple is disjoint from all other triples.

| Equal offsets | Minimum exceptions with 0 or 1 break | R, 2 breaks, s=1 | R, 2 breaks, s=2 |
|---|---:|---|---|
| Starts alone | 1 | (8,10) or (8,15) | (9,11) or (9,16) |
| 0,2,3,4 (mask 29) | 4 | (8,15) | (9,16) |
| All five | 5 | (8,15) | (9,16) |

Parentheses give line numbers *before* breaks for zero exceptions. Each four-offset mask, not only 29, gives the same R result. Under F masks 29 and 31 have 12 zero-cost break pairs each, for either s: the first after lines 6–9 and the second after lines 14–16, independently. Other four-offset masks can allow more under F.

A short explanation for mask 29: consecutive starts are eight and seven rows apart, neither divisible by five. Equal values at all three starts therefore require one break in each intervening stretch. The same is true for the last positions of the three blocks, restricting the first break to 6–9 and the second to 14–16. Resetting specifically at 1 requires the breaks to be congruent to s−3 and s−1 modulo 5, respectively. This leaves just one pair for each s. It does **not** establish a counting system; separate headings, labels, a later annotation or other models need not follow this rule.

## Verification and open test

Two separate implementations agreed byte for byte on the 10 input cases and 310 result rows. The two Zandbergen entries were read twice; the premise about the three starts was extracted once. After fixing the conditional prediction we sought explicit line numbers of the paragraph boundaries in public catalogue or paper descriptions. We could not establish both boundaries. No images or transcription files were used to fill this gap. Absence of verification is not a failed prediction.

In this directory, Node.js, offline, no writes:

    node cycles.cjs --toys
    node cycles.cjs --full

The two records in expected.jsonl are compact JSON with LF. The input rows are [s, number of breaks, free-start flag, all break sets, all phase assignments including breaks, surviving break sets, surviving phase assignments including breaks, SHA-256 of surviving [breaks, restart values, line values] rows]. Results per input, masks 1–31, are [s, breaks, free-start flag, mask, minimum cost, histogram of assignment counts at costs 0–10, distinct zero-cost break sets, digest of those sorted sets, per-break sorted support at zero cost]. Sorting is numeric lexicographic. The allocation counts are not historical probabilities.
