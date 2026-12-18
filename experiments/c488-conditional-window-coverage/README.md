# C488–C493: distinguish cue opportunity, adjacent-letter coverage and longer context

These are finite diagnostic checks on already archived aggregate results. They do not decode a reading, certify an original word boundary, or re-open any data source. No external source file is opened and no predecessor replay is executed. Run `sha256sum -c SHA256SUMS` and then:

```sh
node replay.cjs ../c379-short-entry-letter-coverage/expected.jsonl ../c379-short-entry-letter-coverage/replay.cjs ../c426-reciprocal-positional-transfer/expected.jsonl ../c426-reciprocal-positional-transfer/replay.cjs ../c483-lexical-coverage-and-nesting/expected.jsonl ../c483-lexical-coverage-and-nesting/replay.cjs | diff - expected.jsonl
```

The program verifies all six admitted predecessor files by exact SHA-256. The predecessor method files are hashed only; the program executes no predecessor replay.

## The proposed additional cue check has no scored opportunity (C488)

A is a fixed boundary cue learned from one editorial subset, tested separately as its leading character A1 or full pair A2. C432's descriptive result of five A hits and no false positives was for shared editorial dots in its matched target chunks. It does not score chunks that editors divided differently. A check using the latter should not be described as new: archived C426 already tests the same cue in the C418 changed-cut, equal-stream intervals. Its strict held arm has no admitted interval. Its padding held arm has one such interval with seven interior gaps, one contested, and **zero A1 or A2 positives anywhere in the interval**. Narrowing this set to C432-style word eligibility or train-type exclusions cannot add an A positive. This does not estimate precision or identify which editor is right.

## If all the adjacent pairs occur, are their triplets also covered? (C489)

For any of the fixed L word slots of length at least three, a missing bigram belongs to at least one queried trigram. In any one reference inventory built from the same uninterrupted runs, that trigram must also be missing. So the slots with any bigram gap form a subset of the slots with any trigram gap. Subtracting their counts gives the number with no bigram gap but at least one trigram gap.

The joint full-word reference offers no bigram-complete single-word L slot. In the strict H, V and union pools and the three corresponding maximal-run pools, exactly three of four single-word L slots have a bigram gap, and the maximal-run union's gap set is included in the others. The **same lone bigram-complete slot** has a trigram gap in each strict pool. With maximal runs the gap disappears in H and the union, but V still lacks exactly one trigram position there: the entire single-word V pool has exactly one more missing trigram position than the maximal-run union has. This is a change in the comparison inventory, not a change in the slot or an editorial correctness verdict.

In multiword L components, among slots with all bigrams covered, the fractions with any trigram gap are 1/2 in the joint full-word pool, 3/4, 2/4 and 2/4 in strict H, V and union; and 0/4, 1/4 and 0/4 in the three maximal-run references.

## Ordinary-control rates conditional on complete bigram coverage (C490)

C486–C487 reconstructed only count profiles, not original words. For a given length use the same ordinary control definition as before: a distinct normalized word within a numbered P record, with that record excluded from the reference. Let q be the count, and v2 and v3 the numbers with at least one missing bigram and trigram. Across lengths the conditional statistic is (sum(v3) − sum(v2)) / (sum(q) − sum(v2)), and v2 ≤ v3 must hold at every length. Impose that extra inequality together with the earlier shared-length and exact weighted position totals, while still allowing missing-position assignments to each word to be abstract. For the single-word ordinary cohort it is exactly 2/27 (the unconditional tri-only proportion is 1/15). For the multiword-component ordinary cohort, the first joint length profile permits 6/133–11/112 and the second permits 6/145–11/95. Hence 6/145–11/95 is the pooled outer range. The label reference uses the full joint P pool, whereas each ordinary control excludes its own numbered P record; across other references the denominators and corpus breadth change too. The conditioned single-word label denominator is zero in the joint pool, so it has no matched conditional label rate. Do not treat these values as independent trials, a language classifier, or an estimate of the probability of a decipherment.

## Check which endpoints are feasible even as local position masks (C491)

Consider just abstract, independently positionable missing-window masks inside words of length ℓ≥3, not actual strings. Each missing bigram forces any trigram covering it to be missing. For b missing bigram positions in one word the minimum forced number is min(b, ℓ−2), attained by placing the gaps consecutively at an end. At a given length, if v2 words have at least one missing bigram and B such positions are missing, at most s=min(v2, floor((B−v2)/(ℓ−2))) of those words can have all ℓ−1 bigrams missing. That maximum is attained by filling s words, then distributing any remaining bigram gaps. If v3≥v2 words have a missing trigram, the smallest total missing trigram-position count is B−s+v3−v2 and the largest is (ℓ−2)v3, and extra positions can be added one at a time keeping those word counts. A separate enumeration over artificial mask cohorts of one to five words at lengths three through eight confirms the interval formula.

All C490 endpoints can still satisfy this stronger local constraint using the frozen totals for both cohorts and equal data at shared lengths. They are feasible as abstract window masks, not proven to coexist across actual spellings, repeated occurrences of the same substring within or across words, or unigram facts. The manuscript's original words, word order and meanings remain unverified.

## Further merging across P record numbers can erase the contrast (C492–C493)

Previous ordinary rates give one unit to each distinct (numbered P record, normalized word). Now hypothetically give one unit to each normalized word in the **admitted strict H/V joint P pool** regardless of P number. This collapses the already scored controls. It does not rescore after expunging all occurrences of the query word from its reference. This is not a claim about all words elsewhere on the folio. A normalization present in two or more P numbers cannot miss a queried bigram or trigram in any leave-own-number control: the identical complete word is already in another P number. Hence every control with a bigram or trigram gap is already a different pool-wide word type, and the two numerators are unchanged by merging across P numbers. The denominator can change.

At length ℓ, given q distinct (number, word) controls and v3 with a trigram gap, the type count u must satisfy v3 + ceil((q−v3)/46) ≤ u ≤ q: each trigram-incomplete type is unique to one number, and a trigram-complete type can inhabit at most 46 P numbers. Across all queried lengths the type counts sum to at most the strict joint P pool's 102 types. We allow otherwise unrestricted occurrence counts within this aggregate relaxation; these are not observed type counts. The real pool also requires the same substrings to behave consistently within and across words, and could further narrow the intervals.

| Pool-wide ordinary type metric | Single-word cohort outer range | Multiword-component cohort outer range |
| --- | ---: | ---: |
| Any bigram gap | 6/60 to 24/45 | 5/90 to 9/18 |
| Any trigram gap | 10/60 to 40/45 | 11/90 to 20/23 |
| Any trigram gap conditional on all bigrams covered | 4/54 to 16/21 | 6/85 to 11/14 |

A separate upper-bound check uses the multiword-component weighted count of 139 trigram-complete records. Two trigram-complete types cannot give 139: if either has weight one, the maximum is 46 + 92 = 138, and if both have weight two, the count is even. Thus there are at least three trigram-complete types. The weighted count 11 of trigram-only gaps corresponds to 6–11 types, because each type is used at most twice. This independently yields the upper bounds 9/(9+6+3), 20/(20+3), and 11/(11+3).

The same exact weighted inputs, shared-length constraints and v2 ≤ v3 are used. To bound the denominator in each cohort, assign at least the minimum type count at every other queried length before using the page-wide limit. For the conditional statistic, subtract the unchanged bigram-gap numerator from the type denominator. Each reported endpoint also admits a position-mask configuration under the C491 calculation, separately per metric and side, though the code does not reconstruct a corpus that realizes it. Ordinary single-word unconditional rates remain below the four-of-four label result even in this relaxation. In the multiword component cohort, the ordinary bound can **tie** the label's 2/4 for bigrams and **exceed** 3/4 for trigrams or 1/2 for the conditional rate. Thus C487/C490 does not imply a strictly smaller ordinary rate at the pool-wide word-type unit. It does not establish that the actual type-level pattern differs, that the two pools were symmetric, or that a reading was confirmed.
