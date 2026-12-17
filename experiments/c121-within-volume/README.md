# C121-Q | Is the apparent forward advantage unusual?

**No, by the two registered cutoffs.** In [C119-O](../c119-order/) the forward strict score was 4 to 6 matches above the reverse score. Reordering the items within volumes regularly produces gaps at least this large. This is an exploratory follow-up using the same data, not a fresh replication of the underlying hypothesis.

| Version | Original forward/reverse | Forward control range and median | Forward at least as high, including original | Original difference | Differences at least as large, including original |
|:--|--:|:--|--:|--:|--:|
| ZL | 264/258 | 257–271; 262 | 66/200 | +6 | 14/200 |
| IT | 259/255 | 254–265; 259 | 103/200 | +4 | 35/200 |
| RF | 264/258 | 258–271; 264 | 101/200 | +6 | 17/200 |

## Fixed inputs and design

Source: [Chinese Wikisource contributors, revision 2490492](https://zh.wikisource.org/w/index.php?title=%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93&oldid=2490492), [CC BY-SA 4.0](https://foundation.wikimedia.org/wiki/ToU). The main runs checked the revision and content projections independently of the HTML wrapper. C121 wrapper: 140,663 bytes, SHA-256 28fbf9f779522efbefee629922a17e7bd6aeb61b6705e10132d4095f36ed34d3. This digital edition is a comparator, not a verified copy of [Stolfi's edition](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf). For the [three transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) see [C100](../c100-cohort/) for attributions and normalization: first alternatives, P0, the same 23 faces ending at f116r locus 30. They are not independent manuscripts.

Use the W1 comparison defined in [C102-B](../c102-capacity/): 359 first blocks with headings, possibly including annotation. Require **every** 主治 in a matched block to be rendered as one of the three strings daiin, dair or laiin, choosing afresh each time. Every other Han character can cover any 1–8 letters regardless of the character or its other occurrences. In other words, the lengths of all portions before, between and after these markers must simultaneously fit that one block. Further accidental marker-shaped substrings need not correspond to source markers. V counts each normalized unknown (#) as a letter but never uses it inside a marker.

Use V only. The manuscript stays in fixed order. Partition every row into exactly 330 segments, each one to seven whole rows on one face. Select 330 distinct positions from the 359-item order in increasing order. **Even incompatible segments must occupy a source position.** S is the maximum compatibility count. Re-optimize the partition and assignment separately for each order. Reversal reverses the entire item sequence across all three volumes, not the text inside individual entries.

Trial zero uses the original order. For each i=1 through 199, sort the original zero-based indices j within each of the three consecutive volumes (117, 120 and 122 entries) by ascending SHA-256 digest of the ASCII string C121-Q/i/j using decimal indices, no leading zeros and no newline. Concatenate those three lists. Use each trial in both directions for each version. The 200 permutations were distinct and all sort keys were untied. The upper count includes trial zero and all ties. The two checks are an upper count of at most 2/200 for forward S and for forward S minus reverse S, in all three versions. Neither check passes in any version. These are deterministic reference ranks, not historical p-values. They do not assess orderings that move items between volumes or identify a source.

## Checks and replay

The integer recurrence is C119's S, evaluated across the 30 possible skipped-slot counts. Pruning by the number of rows remaining only removes states that cannot finish. The representation keeps a negative sentinel too small to become nonnegative in 330 transitions. All 360 endpoint values were committed for every trial. The original-order scores and profile digests were verified against C119 before scoring the alternatives. An independent implementation scanning source items rather than segments reproduced both full records byte-for-byte.

Keep the sibling C119, C111/113 and C102 folders including expected files. In the same Python environment as C119, from this directory run with assertions enabled:

```sh
sha256sum -c SHA256SUMS
python3 -I -B within.py --toys
python3 -I -B within.py --aggregates
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B within.py "$WS_HTML" "$IVTFF_DIR"
```

The tests checked 240 small runs by brute force over 8,520 combinations. The combined offline replay's toys and arithmetic were checked in memory; the separate real runs used the same input bytes in RAM, not new local copies of the texts.

The two compact, sorted-key ASCII JSON lines in expected.jsonl end in LF:

1. C119 inventory digest, digest of all 200 forward index lists, and the six original scores with profile digests.
2. Per version: digest of all pairs of endpoint profiles, digest of all score pairs, forward, reverse, and difference summaries, and the two Boolean checks. Each summary lists original value, minimum, median, maximum, sum and number tied with the original among the 199 controls, then the upper count among all 200.

No raw texts, assignments, individual scores or source indices are distributed.
