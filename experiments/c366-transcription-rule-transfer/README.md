# C362, C366–C367: can one historical transcription predict a different one?

**All 22 comparisons producing the previously observed doubled-letter effect come from four short/long spelling types, not 22 different word forms.** Separately, an attempt to learn a portable normalizer from f75r yielded zero nonidentity rules with the required support. Applying rules learnt only from the few disagreements produced many new errors on a separate foldout.

## Repeated spelling differences (C362-E)

[Stolfi's editorial table](https://www.ic.unicamp.br/~stolfi/EXPORT/00-EXPORT/encodings/landini-marks.html) describes bang as alignment filler, not a letter. [The 1.6e6 explanation](https://www.ic.unicamp.br/~stolfi/EXPORT/00-EXPORT/98-12-28-interln16e6/) confirms that such fillers were inserted. The held files are compatible with the documentary conventions of that family; we did not match their bytes to the complete old release. The earlier one-slot comparison (C313) was hypothetical, never a palaeographic identification.

On the same C311/C313 anchored items in [f75r](https://voynich.nu/q13/f075r_tr.txt), removing the filler leaves a shorter written form relative to the unmarked version. The 22 old doubles have eight distinct numbered context anchors, one anonymous duplicated character class and four distinct short-vs-long spelling-pair types. For each of these four types the short side is found in two or three witness codes, but the longer rendering is always F. The comparison does not infer which copy or what original ink is absent. The separate C314 sample of 159 purely unmarked pairs contains no such exact one-doubled-letter difference; the selection on editorial marks may explain part of this contrast.

## Learn in body text; test on a different physical leaf (C366-V)

Use only the previous eligible f75r H/V body fragments: exact two-dot bounds, no bridging comments/unclear words or joining fragments. Remove only bang padding inside otherwise clean words. A same-numbered locus must have the same ordered flanking pure words exactly once in each witness before the middle is paired. There are **114** such centers at **38** numbered rows. **111** have equal length, **105** are identical. The same-length centers provide 516 position-aligned letters, with only seven changes.

Learn the two directions separately. Condition an alignment on the source character and whether it appears as a single-letter word, at the beginning, at the end, or internally. Use a nonidentity assignment only if it is the sole most frequent choice, would replace at least 75% of instances of that source role, and has support from at least three distinct training numbers. Otherwise copy. No alternative reaches even two distinct source rows; conservative training yields **no rules**. This is insufficient data for this prespecified learner, not failure of an applicable cross-leaf rule.

Test **at the same historic label position** on a separate leaf: [f68r1](https://www.voynich.nu/q09/f068r1_tr.txt), [f68r2](https://www.voynich.nu/q09/f068r2_tr.txt) and [f68r3](https://www.voynich.nu/q09/f068r3_tr.txt), the 63 individual-star positions, excluding the seven-star group and the curve. The clean H/V single-word condition applies at 56 positions; 51 words have the same length, 12 of these differ. Copy is exactly correct on 39 of 51 words and has 17 letter errors in 328 positions. The conservative model remains copy. The bodies and labels are different registers within the same manuscript, with separate but non-independent historical representations.

## What happens if unchanged examples are ignored? (C367-J)

Ten of the 17 disagreeing held character positions occur once as the same directed training alternative, but none recurs on two training rows. An exploratory strategy that simply chooses the most frequent observed nonidentity change (copy on ties) has this result:

| Direction | Attempted changes | Incorrect positions corrected | Already correct positions broken | Different wrong letter | Errors, copy → exploratory |
| --- | ---: | ---: | ---: | ---: | ---: |
| H→V | 150 | 10 | 138 | 2 | 17 → 145 |
| V→H | 65 | 6 | 59 | 0 | 17 → 70 |

This diagnoses a danger of learning from disagreements alone, not a claim that no better normalizer exists. No fitting to original ink, known sound, semantic wording, or held plaintext took place. Sufficient words with differing but independently established glyph readings would be required to fit a better rule.

## Offline verification

With Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f075r_tr.txt" "$DIR/f068r1_tr.txt" "$DIR/f068r2_tr.txt" "$DIR/f068r3_tr.txt" | diff - expected.jsonl
```

The wrapper checks canonical original record digests, runs through in-memory file/hash/stdout adapters and emits only aggregates. C366 `train` = [anchored centers, same length, identical, rows]; `held` = [both single admissible, same length, differing of same length]. The directional arrays are counts of eligible words/letters, copy/rule letter errors and exact word counts, changed words/letters, and recovered words. C367 adds sensitivity counts. No historical letters or word strings, individual anchors, raw transcriptions, images, or sound keys are distributed.
