# C105 | Two recurring markers without assuming their spellings

**What survived.** Of the pairs of candidate spellings that can clear the ordered two-marker test on all three transcriptions, 327 of 2,959 also clear a repeated-gap capacity test. This reduces the search space without identifying a reading. The 327 pairs are *not* 327 translations or even 327 demonstrated joint placements.

## Scope and inputs

* Same public comparator as [C101](../c101-markers/README.md), [Chinese Wikisource, revision 2490492](https://zh.wikisource.org/w/index.php?title=%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93&oldid=2490492), Chinese Wikisource contributors, CC BY-SA 4.0 ([terms](https://foundation.wikimedia.org/wiki/ToU)). The digital edition is not established as the source used by the author of the [2026 draft](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf). These are new necessary conditions, not the draft's own test. HTML wrapper in the three primary runs: 140635 bytes, SHA-256 723aeccca3d734b41e0f2b3bdc262fc694051bfb299cd2fb529be75595070edf. The parser checks revision, displayed records, headings and projected rows independently of wrapper changes.
* Same three IVTFF files and attribution as [C100](../c100-cohort/README.md), pinned to [this tree](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw). These transcriptions are alternative encodings of one manuscript, not independent samples. We use the 23 surviving faces from f103r to f116r (omitting f109/110), numeric P0 loci, through locus 30 on f116r. We keep the first alternative, discard separators, keep a-z and use one # per unresolved unit under C100's normalization. One proposed segment is 1–7 contiguous whole lines of a single face.
* Read the source as C101 W1, headings included. To test a subset of 330 entries of 359 we permit dropping any 29 and reordering the rest. We do **not** enforce the existence of a full 330-segment partition. The two target strings A and B must be stable, with lengths at least one and two respectively. Different sources may collide. No stars, glossary or guessed target marker restrict this search.

## Three steps

1. Among ordered source patterns consisting of a character a and a later adjacent pair b not containing a, count at most one vote per entry. The unique winner is 味 followed by 主治, present in 318 entries. We use first a and then first following b. At least 289 of these entries must survive. On a face count the maximum number of line-disjoint intervals containing a candidate string by its minimal occurrence intervals, taking the earliest finish greedily. If a string fails the raw overlapping count, no extension can meet the threshold. V requires 289 intervals and no # in A or B. U grants one extra exemption per line containing # (61/8/9 on ZL/IT/RF), leaving the same literal matching in retained intervals. Three earlier spellings are flagged only as diagnostics.
2. For each pair require both non-overlapping strings in order in a single interval. For some one of the 19 observed (x,z) pairs, with x source characters before a and z between the markers, A's offset must be in [mx,8x] and the gap in [mz,8z]. The primary minimum m is 1; m=0 is a separate sensitivity. Intervals can reuse any source shape, not their target lines. Greedy maximum counts are calculated in parallel by bitsets over pairs.
3. For the m=1 survivors require each distinct source gap g to have at most h stable outputs G (primary h=1, additionally h=2,3). There are 60 gap types; 225 of the 318 entries have one of just 16 two-character gaps. A fixed output G of width z through 8z can serve at most f(G) line-disjoint segments containing A+G+B. For this bound we drop prefix-offset and remaining-length constraints. We supply arbitrarily many optimistic extra outputs of capacity 1, even if absent. For the i most frequent source types, at most hi outputs are possible, so the excess of their cumulative demand over the top hi capacities is a lower bound on losses. Take the largest positive excess or zero. Compute per z and sum (different groups of source entries); compare to the same bound pooling all z, counting each G only once. Use the larger bound, less the 29 or 29+u exemptions and clipped at zero. Passing means only that this additional shortfall is zero. Maxima for different G may still reuse lines. Output strings and assignments are not retained.

| Primary V | Eligible A | Eligible B | Ordered pairs tested | After step 2 | After step 3 |
|---|---:|---:|---:|---:|---:|
| ZL | 110 | 95 | 10450 | 3057 | 337 |
| IT | 110 | 94 | 10340 | 3044 | 342 |
| RF | 111 | 96 | 10656 | 3034 | 336 |

Among the pairs that clear all three versions the maximum combined length falls from 8 to 6. Common counts after step 3 are 327/527/681 for V and 361/586/749 for U, in order of h=1/2/3. The cross-version comparison requires literal spelling agreement, an additional convention rather than an essential property of a translation.

## Reproduce offline

Supply lawfully obtained local inputs; the program does not fetch any data or create a corpus. Run from this directory with Python 3.12 and lxml 6.1.1, assertions enabled:

```bash
set -eo pipefail
sha256sum -c SHA256SUMS
python3 -I -B markers.py "$WS_HTML" "$IVTFF_DIR" | cmp - expected.jsonl
```

The directory argument must contain ZL3b-n.txt, IT2a-n.txt, RF1b-er.txt. The six output lines are preflight and result for each step, canonical sorted-key compact ASCII JSON plus LF. In the result of step 1 each version records the enumerated-pool digest then V and U [maximum width, counts by width, A count, B count, digest, diagnostic flags]. In step 2 each version/mode/minimum reports [pairs tested, maximum, ties, survivors, distinct A/B, maximum A/B/combined widths, histogram from 3 through 12, all capacity digest, passing digest]. In step 3 each version/mode gives [input pairs, statistics digest, three verdicts]; verdicts are [least added shortfall, ties, survivors, distinct A/B, maximum combined width, histogram, survivors digest]. The second dictionary in each of steps 2/3 describes intersections, not additional evidence.

Preflight and scores were frozen separately in the research runs. Two implementations reproduced the shared aggregate results and digests; tiny exhaustive partitions, overlaps, width and edge cases and finite supply assignments check the bounds. The offline script combines those stages, checks their signed values and runs synthetic self-checks. No independently established segmentation, dictionary, plaintext, meaning or historical transmission is inferred.
