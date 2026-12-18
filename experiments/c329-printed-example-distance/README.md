# C328–C333: how far is the printed Hebrew example from exact character rewriting?

**One or two character replacements suffice in the printed example under this deliberately permissive test.** None of the fifteen readings of the PDF's single unresolved slot needs more than two after fixing one common injective character relabeling and allowing arbitrary rearrangement within each word. This explains how the exact inconsistency found in C275 can coexist with a close structural fit. It does **not** verify that the ten words mean anything in Hebrew, that the same correspondences work elsewhere, or that the manuscript is Hebrew.

## What is the example?

[Hauer & Kondrak (2016), §5.4, printed p. 84](https://aclanthology.org/Q16-1006.pdf#page=10) give ten source groups and ten Hebrew groups before further spelling corrections. They report that a native speaker did not find that output coherent. We use the same PDF text-layer example as C275, not a new manuscript transcription. One extracted ASCII `N` has no secure Hebrew identity. Test each of the 14 Hebrew letters already visible in the target and one previously unseen abstract letter. Do not interpret that extraction as a known original glyph. Both sequences have 36 characters when counting the slot as one.

## Exact minimum replacements (C328/C329)

Check word lengths before any comparisons. The presented order in the inspected extraction has **no** compatible word alignment under this condition, while reversing its whole-word list has one. This tests two explicit orders; it does not infer the manuscript's reading direction. Under the permissive rule that words may be rearranged freely provided equal lengths align, 72 distinct assignments of word positions are possible.

A single relabeling must apply consistently to every source character and assign different letters to different source characters. Within each matched pair of words, literal character order can be freely rearranged and the remaining letters replaced individually. For a potential source symbol/target letter assignment, the number of retainable letters is the sum, over all matched words, of the *smaller* of the two letter counts in that word. Find the maximum sum over the whole injective assignment, then subtract from 36. Any assignment's score is attainable by pairing the retained letters in each word; no better score is possible under that assignment. There are at least as many observed target classes as source classes, so we need not add dummy outside letters: unused observed letters could realize all zero-score assignments to outside letters without lowering a maximum. The data and objective use no dictionary or semantics.

| Alignment | Compatible arrangements | Cases needing one replacement | Cases needing two replacements |
| --- | ---: | ---: | ---: |
| Presented extraction order | 0 | Not scored | Not scored |
| Reversed word list | 1 | 6 | 9 |
| Any assignment of equal-length words | 72 | 6 | 9 |

The minima, computed separately for each ambiguous-slot scenario, are the same across the last two branches. The group counts are properties of a selected **printed output**, not 15 independent manuscript examples. The counted replacements are not necessarily the spelling corrections proposed in the paper. The source algorithm and the uncertain manuscript reading are not being rerun.

## Does the best structural fit uniquely determine a letter assignment? (C330/C333)

For the single compatible reversed order, use an exact subset dynamic program to count every attaining assignment (not just one returned by an optimizer). Some different assignments are indistinguishable in this experiment: letters in the same side that have equal numbers of occurrences in each of the ten words can be exchanged. Count the distinct tables linking these source and target incidence classes, without treating arbitrary within-class arrangements as different structural options.

| Required replacements | Raw optimal assignments per slot scenario (number of scenarios) | Distinct incidence-class pairings per scenario (number of scenarios) |
| --- | --- | --- |
| 1 | 8 (3), 12 (2), 48 (1) | 1 (5), 2 (1) |
| 2 | 48 (8), 96 (1) | 2 (8), 4 (1) |

Even when only one table remains under a selected slot assumption, that is not a uniquely reconstructed spelling, a phonetic key, or a prediction on a new manuscript paragraph. The caveat is stronger than simply counting how many raw labelings tie: under the premised order, ten of the fifteen scenarios also have multiple different incidence-class pairings.

## A small, exact boundary on structural specificity (C331/C332)

Change the proposed output in a controlled way *after* observing the fit. Exchange two different known-letter groups of equal multiplicity between distinct words, disallowing collisions with an already present letter, and never move the N placeholder. This preserves the ordered length vector, every within-word pattern of letter counts, and the pooled frequencies of all letters. We enumerate all such exchanges and deduplicate ordered word bags; the family is not a random language baseline.

| Modified targets | Count | Lowest distance across the 15 slot scenarios |
| --- | ---: | --- |
| Global known-letter renamings of the original ordered bags | 18 | 1 for all 18 |
| Not global renamings | 210 | 2 for 81; 3 for 129 |

All 18 variants with a best case of one replacement are global letter renamings of the original ordered bags and preserve its all-scenario bound of two. None of the 210 structurally different controls keeps that bound across all 15 slot cases. Equality under global renaming is exact: match the multisets of each known letter's ten word-specific counts, with the placeholder fixed. This establishes specificity against **this family of single exchanges**, not against realistic alternatives in the target language or a separate text. The result still cannot check whether the printed words are meaningful.

## Offline reproduction

From §5.4, printed p. 84 of the linked paper, prepare a UTF-8 input of two lines: source groups first, then the uncorrected Hebrew output groups in the PDF text layer's presented order. Preserve the ASCII N extraction slot. Do not use the later proposed spellings, the English gloss, or an originally transcribed manuscript. Word order is pinned for this test; character order inside each word is not. A different extraction intentionally fails the canonical digests rather than being normalized into the expected outcome.

With Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$INPUT" | diff - expected.jsonl
```

Output includes only alignment counts, best-replacement and optimum-assignment histograms, and finite control counts. The last two C331/C332 vectors list [all variants in class, best-case distance ≤1, every slot case distance ≤2, both]. The wrapper was exercised through in-memory file/hash/stdout adapters. Raw target variants, actual assignments, manuscript images, printed source words and translations are not distributed.
