# C117-E | Can one stable, nonempty code per Han character fit the item endings?

**At least 44, 48 and 48 of the 359 source items would have to be left out in ZL, IT and RF respectively.** The model would allow only 29 omissions for 330 assigned items. This follows from the repeated *endings* alone, without assuming any particular word, marker, or phonetic value. If every row containing an unknown is allowed an additional whole-item exemption, ZL is **not** excluded by this test.

## Assumptions

Source: [Chinese Wikisource contributors, revision 2490492](https://zh.wikisource.org/w/index.php?title=%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93&oldid=2490492), [CC BY-SA 4.0](https://foundation.wikimedia.org/wiki/ToU). The main runs checked the revision and content projections independently of the HTML wrapper. C117 wrapper: 140,669 bytes, SHA-256 4fcc454bc9a6d050fde08ee89c20d802fe40023f3cf336724b5b420690d74f59. This digital edition is a comparator, not a verified copy of [Stolfi's edition](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf). For the [three transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) see [C100](../c100-cohort/) for attributions and normalization: first alternatives, P0, the same 23 faces ending at f116r locus 30. They are not independent manuscripts.

Use the first blocks in [C102-B](../c102-capacity/) with headings (W1), possibly including annotation; W0 excludes headings. Assign 330 distinct source entries to nonoverlapping segments, each of one to seven complete consecutive P0 rows on one face, without an order requirement. Each Han character yields the **same** string every time, of length at least b. Concatenate outputs without omissions or insertions. Different characters may have identical strings. There is no upper bound on code length. The primary test uses b=1 and counts each normalized unknown (#) as one literal symbol (V). A sensitivity test U adds as many whole-entry exemptions as there are rows with # (61, 8 and 9), regardless of how many symbols are involved. Both are conventions, not image readings.

| Headings | b | Prefix only ZL/IT/RF | Suffix only ZL/IT/RF | Combined upper bounds | Minimum omissions |
|:--|--:|:--|:--|:--|:--|
| Yes | 1 | 359/359/359 | 315/311/311 | 315/311/311 | 44/48/48 |
| Yes | 2 | 359/359/359 | 133/133/128 | 133/133/128 | 226/226/231 |
| Yes | 3 | 359/359/359 | 78/78/73 | 78/78/73 | 281/281/286 |
| No | 1 | 184/184/184 | 315/311/311 | 184/184/184 | 175/175/175 |
| No | 2 | 102/97/100 | 133/133/128 | 102/97/100 | 257/262/259 |
| No | 3 | 82/73/82 | 78/78/73 | 52/55/52 | 307/304/307 |

These are upper bounds on the number of source entries that could be used, not achieved matches. They test a different and stronger model than C119's occurrence-specific, freely variable spellings. They do not exclude context-dependent spelling, abbreviations, nulls, another edition, another line layout or an unrelated language.

## Bound

For each side form a tree of all shared prefixes, reversing both strings for suffixes. Include the empty root. For a prefix g of h Han characters, every retained entry in this group must have the same first b·h output letters t. For any threshold k, at most the entries shorter than k can avoid needing a segment with length at least b·k. Of the eligible segments beginning with t and reaching that length, at most f can have disjoint row ranges. Earliest-finish interval scheduling gives f exactly. Consequently, for a fixed t, each k bounds the retained count by

    number of group entries shorter than k + f(t, b·k).

Take the minimum over the distinct group lengths k and the group size, then the maximum over possible t (zero if none). This is a valid capacity even when independent best choices at different nodes do not agree. Set capacities on the prefix tree going down and on the reversed suffix tree going up. Link each entry's deepest nodes by a capacity-one arc, combining identical links by addition. Any valid assignment induces a flow. Verify an integer maximum flow and a cut of the same capacity. For one-sided bounds lift nonroot capacities on the unused side. None of the relaxations requires actual simultaneous attainability.

## Offline replay

Keep the pinned C102 sibling. Supply its four input files locally, under the same environment with assertions enabled. From this directory:

```sh
sha256sum -c SHA256SUMS
python3 -I -B endpoints.py --toys
python3 -I -B endpoints.py --aggregates
python3 -I -B endpoints.py "$WS_HTML" "$IVTFF_DIR"
```

The main and independently implemented preflight and score records matched byte-for-byte, including 36 capacity digests and all 18 flow summaries. Synthetic checks cover noninjective and variable-width encoders, reversed sides, disjoint intervals, threshold constraints, and all subsets on small instances. Toy and aggregate checks of the combined replay ran in memory. The observed runs used verified input bytes in RAM rather than external files read by this packaged CLI.

The first LF-terminated compact ASCII JSON record in expected.jsonl contains the C102-B inventory digest, entry and shared-prefix inventories by direction, then row, segment and unknown counts with their segment digests. The second record gives, for each heading/version/b key: left and right capacity vector hashes, common root capacity, left-only, right-only and joint flows, 359 minus joint flow, and the two strict comparisons against 29 and 29 plus the unknown-row count. No original texts, keys, individual spellings or matches are included.
