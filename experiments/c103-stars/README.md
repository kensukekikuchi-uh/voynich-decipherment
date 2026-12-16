# C103 | Marginal stars and the cost of matching the face counts

**Minimum number of catalogue stars left without a corresponding same-face start: 35 / 40 / 30** in ZL / IT / RF. This is conditional on an early-marker group selected from C102, not an observation of misaligned stars, a rejection of other segmentations or a decipherment.

## A. Which number is actually tabulated?

Two readers independently added the descriptions in [René Zandbergen's Quire 20 catalogue](https://www.voynich.nu/q20/). In face order 103r/v through 108r/v, 111r/v through 115r/v, then 116r:

    19 14  13 13  10 10  16 14  15 15  16 16
    17 19  12 13  16 15  13 12  13 13  10

The array in the script is the reference; the total C is 324 including the small companion at f106r. L removes the companion, giving 323. The last 10 are for all of f116r. They have not been verified against just the first 30 text lines used in our transcription sample. R removes these ten as well as the companion as an extreme sensitivity check. These are catalogue values, not new image measurements.

A star need not mark a distinct paragraph start: compare the catalogue's 16, 17 and 19 stars on f108v, f111r and f111v with its approximate 8, 6 and 8 paragraphs, versus 12 stars and 12 paragraphs on f114v. We did not establish a public crosswalk for the 330 starts of [Stolfi's proposed correspondence](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf). The catalogue and that segmentation are not the same quantity.

## B. Removing positional assumptions

See [C100](../c100-cohort/README.md) for transcriptions and [C101](../c101-markers/README.md) for the [Chinese Wikisource text](https://zh.wikisource.org/wiki/%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93), revision 2490492 (Chinese Wikisource contributors, CC BY-SA 4.0 as stated in the footer, [terms](https://foundation.wikimedia.org/wiki/ToU)). As in [C102](../c102-capacity/README.md), the HTML wrappers differed, but both implementations verified the same revision, parsed content and input commitments.

Reproduce the C102-B W1 (headings retained) and L0 (P0 lines, left alternative) results. The main case requires one daiin, dair or laiin per 主治, other characters independently producing 1–8 letters. Keep 330 segments covering every line exactly once in groups of 1–7 consecutive lines of one face. No extra per-face count restrictions. Consider separately:

- Layout only, no textual requirements.
- T: at least 290 segments able to encode an entry containing 主治.
- Early: at least 272 able to encode an entry with at most seven Han characters before its first 主治. This subset comes from the previous C102 result; this is a diagnostic, not a blind prediction.

For each face with s stars and m segments, contribute max(0,s−m) to E. Even allowing a star to match any single start anywhere on its face, E stars lack starts. The number of excess starts is 330−sum(s)+E; the absolute count discrepancy is 330−sum(s)+2E. Here any entry can be used over and over, and there is no actual ink-to-line alignment test. The count bounds are optimistic.

Given an E budget, maximize the group count over face allocations by dynamic programming, keeping the Pareto frontier of budget versus capacity for each partial total segment count. Combine the C102-B per-face maxima. A higher cost with no better coverage can be dropped. The first budget reaching demand is the reported minimum. Without a cost cap the result must equal the old N maximum.

| C: all 324 | ZL | IT | RF |
|---|---:|---:|---:|
| Minimum E, layout | 0 | 0 | 0 |
| Minimum E, T | 22 | 27 | 19 |
| Early capacity at E=0 | 237 | 232 | 242 |
| Early capacity, unrestricted E | 277 | 272 | 282 |
| Minimum E, early | 35 | 40 | 30 |
| Excess starts, early | 41 | 46 | 36 |
| Absolute discrepancy, early | 76 | 86 | 66 |

The early minimum is 35/39/30 under L and 31/34/26 under R. Under C, letting any segment containing # count as compatible gives just 1/33/22; allowing deletion gives 6/11/1 and allowing arbitrarily long nonempty outputs gives 5/10/1. None determines which stars or paragraphs are linked. The three transcriptions concern one manuscript.

## Offline check

From this directory, Python 3.12 with lxml 6.1.1; supply the authorized HTML and transcription files from C100. No retrieval or writes.

```bash
set -eo pipefail
sha256sum -c SHA256SUMS
python3 -I -B discrepancies.py "$WS_HTML" "$IVTFF_DIR" | cmp - expected.jsonl
```

Compact sorted-key ASCII JSON plus LF, SHA-256. Line one gives three digests: the prior B positions, 18 selected B row digests, and the C/L/R arrays. Line two uses C102-B keys. Each result indexes layout/T/early then C/L/R; cells give [demand,minimum E,excess starts,absolute discrepancy,capacities for budgets 0/6/12/24/48/unlimited,full capacity-vector digest]. −1 means infeasible. Exhaustive small-case checks, the prior output replay and independent agreement cover the numerical outputs. Packaging checks covered syntax, artificial examples and the frozen byte commitments, not another full local extraction.
