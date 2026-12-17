# C111-T and C113-I | A single partition with no reused source entries

**The exact maxima are 330, 329 and 330 matches out of 330 segments in ZL, IT and RF respectively. Even on one fixed partition, each of the three tests admits more than 2^500 distinct assignments attaining its maximum.** This counts source **indices**. It is not an estimate of how many readings are plausible. These tests certify the limits of a deliberately weak correspondence rule, not Chinese text, translation, or the identity of any particular paragraph.

## Precise question

Source: [Chinese Wikisource contributors, revision 2490492](https://zh.wikisource.org/w/index.php?title=%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93&oldid=2490492), [CC BY-SA 4.0](https://foundation.wikimedia.org/wiki/ToU). The main runs checked the revision and content projections independently of the HTML wrapper. C111 wrapper: 140,635 bytes, SHA-256 723aeccca3d734b41e0f2b3bdc262fc694051bfb299cd2fb529be75595070edf. C113 wrapper: 140,669 bytes, SHA-256 4fcc454bc9a6d050fde08ee89c20d802fe40023f3cf336724b5b420690d74f59. This digital edition is a comparator, not a verified copy of [Stolfi's edition](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf). For the [three transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) see [C100](../c100-cohort/) for attributions and normalization: first alternatives, P0, the same 23 faces ending at f116r locus 30. They are not independent manuscripts.

Use the W1 comparison defined in [C102-B](../c102-capacity/): 359 first blocks with headings, possibly including annotation. Require **every** 主治 in a matched block to be rendered as one of the three strings daiin, dair or laiin, choosing afresh each time. Every other Han character can cover any 1–8 letters regardless of the character or its other occurrences. In other words, the lengths of all portions before, between and after these markers must simultaneously fit that one block. Further accidental marker-shaped substrings need not correspond to source markers. V counts each normalized unknown (#) as a letter but never uses it inside a marker. Sensitivity U declares an entire segment containing # eligible for **every** block.

Partition all rows into exactly 330 nonempty segments of 1–7 consecutive rows within a face. Do not constrain the number per face. Each segment can match at most one eligible source index; each index can be used at most once. No order is imposed on the source indices. The objective is the number of matched segments; an unmatched segment still takes space. At 330 matches precisely 29 source entries are unused, at 329 there are 30. The earlier subset-specific bounds need not correspond to a single simultaneous partition. The tests here require one.

## Two certificates

1. **C111 upper bound.** For each index choose a nonnegative integer price p[j] no larger than the positive scale D. Let t be a signed integer and r[e] the largest D−p[j] over eligible indices for row interval e, or zero if none. Compute Z by summing, over faces, the maximum of the sum of r[e]−t over complete allowed partitions of each face, with no count restriction. Any feasible assignment with m matches satisfies

       D m <= sum(p) + 330 t + Z.

   Each assigned index spends its price at most once, and the subtracted count price is added back exactly 330 times. The replay can use a floating-point LP to find the prices, but evaluates the rounded certificate **only** by integer sums and independent forward and backward dynamic programs over every interval. No assertion of LP optimality is needed. Both calculations found for IT/V: D=10^9, sum(p)=62D, t=0, Z=267D. For the other five cases the trivial price p=0, t=D suffices.

2. **C113 construction.** The main calculation uses a binary row-interval cover and iterates matching cuts. For any subset S of source indices at least |S|−(359−target) selected intervals must touch S. A maximum bipartite matching, and alternating paths from unused indices, give witnesses or new cuts. The other implementation used a flow construction grouping equal eligibility masks. A solver's status or time limit is not a certificate. Each side checked all boundaries, full coverage, index uniqueness, and each match again on its actual strings with a separate direct marker and length test. Both reached every bound. The main search allowed 24 calls per new partition, within the preregistered ceiling of 200 across cases and 10,000 branch nodes per call. Full V witnesses can be reused on U.

## Ambiguity without changing the cuts

Find disjoint groups of assigned segments. Check every segment against every assigned entry within its group, both by the eligibility mask and by direct string tests. Any permutation within a group preserves feasibility, so the product of the group factorials lower-bounds the number of different assignments. No unmatched segment participates. The blocks themselves need not be contiguous. The preregistered threshold was 2^32 in all three V cases. Below k is the floor of the base-2 logarithm of that integer product; **at least** 2^k assignments exist on the respective witness partition.

|Transcription|V maximum|V k, main / independent|U maximum|U k, main / independent|
|---|---:|---:|---:|---:|
|ZL|330|837 / 515|330|976 / 548|
|IT|329|815 / 501|330|879 / 509|
|RF|330|869 / 505|330|885 / 505|

The two implementations chose different witnesses. This is not a discrepancy: required agreement was on the common preflight, the upper bounds, attainment, and the ambiguity threshold, not the chosen partition or the size of any particular product. Do not add or multiply the bounds across implementations or across transcriptions. C111 and C113 share the same candidate intervals and manuscript. A numerical fit with freely chosen widths and order is not a decipherment; conversely one abstention in one transcription does not reject every proposal involving Chinese. Restrictions on additional recurring phrases are a separate question, e.g. [C112](../c112-variants/).

## Offline replay and scope

From this directory keep the pinned sibling C102 code and its expected-b.jsonl. Supply the C102 local files, not a network location. Tested components: CPython 3.12, NumPy 2.3.5, SciPy 1.17.0 (HiGHS), lxml 6.1.1. Do not disable assertions.

```sh
sha256sum -c SHA256SUMS
python3 -I -B coverage.py --toys
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B coverage.py "$WS_HTML" "$IVTFF_DIR"
```

The main research run used in-memory inputs, with preflight, regeneration and score stages separated. The export recombines those functions, replacing retrieval with local reads and requiring known hashes. The dependency and combined artificial cases were exercised in memory; the four aggregate lines were cross-checked including arbitrary-precision factorials. The packaged directory CLI was not run on separate local originals. Different solver versions may choose different assignments, or may fail to rediscover one under the call budget. In the latter case the replay is unresolved, not negative. No source texts, witness spellings, keys, or item-level correspondences are included.

The four compact ASCII JSON lines of expected.jsonl are:

1. [C102 preflight SHA, face row counts, per-case [eligibility mask vector SHA, intervals, nonempty intervals, distinct masks, incidence edges]].
2. C111: [D, sum(p), t, Z, certificate numerator, capped integer upper bound, shortfall, prices SHA, interval rewards SHA, face maxima SHA].
3. C113 main: [upper bound, witnessed count, bound reached, witness SHA, decreasing group sizes, exact factorial product, k, threshold passed].
4. C113 independent: same schema. Parse with arbitrary-precision integers.

The replay checks the common targets and certificate arithmetic, not equality of solver-dependent witness digests. The SHA digests commit to private intermediate objects, not standalone proofs. The witness must be reconstructed with the inputs.
