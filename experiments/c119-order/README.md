# C119-O | What changes if the item order must be preserved?

**In the primary comparison, at most 274–280 of the 330 segments can match in forward order, even if we allow unmatched segments to take no source slot at all.** If every segment must use a distinct slot, the maxima drop to 259–264. Reversing the source order does not restore the high unrestricted maxima in [C113-I](../c111-c113-assignment/).

## Model

Source: [Chinese Wikisource contributors, revision 2490492](https://zh.wikisource.org/w/index.php?title=%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93&oldid=2490492), [CC BY-SA 4.0](https://foundation.wikimedia.org/wiki/ToU). The main runs checked the revision and content projections independently of the HTML wrapper. C119 wrapper: 140,635 bytes, SHA-256 723aeccca3d734b41e0f2b3bdc262fc694051bfb299cd2fb529be75595070edf. This digital edition is a comparator, not a verified copy of [Stolfi's edition](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf). For the [three transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) see [C100](../c100-cohort/) for attributions and normalization: first alternatives, P0, the same 23 faces ending at f116r locus 30. They are not independent manuscripts.

Use the W1 comparison defined in [C102-B](../c102-capacity/): 359 first blocks with headings, possibly including annotation. Require **every** 主治 in a matched block to be rendered as one of the three strings daiin, dair or laiin, choosing afresh each time. Every other Han character can cover any 1–8 letters regardless of the character or its other occurrences. In other words, the lengths of all portions before, between and after these markers must simultaneously fit that one block. Further accidental marker-shaped substrings need not correspond to source markers. V counts each normalized unknown (#) as a letter but never uses it inside a marker. Sensitivity U declares an entire segment containing # eligible for **every** block.

Divide the entire row sequence into exactly 330 groups of one to seven full consecutive rows, never crossing a face. No source entry index can be reused. Compare the sequence of the 359 items (+) and its reversal (−); neither changes the internals of an item, the manuscript order, or the language of the texts. H is the maximum number of compatible pairs with unrestricted item order, certified in C111/113. F maximizes the size of a strictly increasing subsequence of compatible pairs, **ignoring** all other segments and allowing any number of omitted items. S maximizes the compatible count while assigning all 330 segments in order, including incompatible assignments, so exactly 29 items go unused.

| Model | Transcription | H | F+ | F− | S+ | S− | H−F+ | H−F− |
|:--|:--|--:|--:|--:|--:|--:|--:|--:|
| V | ZL | 330 | 279 | 275 | 264 | 258 | 51 | 55 |
| V | IT | 329 | 274 | 273 | 259 | 255 | 55 | 56 |
| V | RF | 330 | 280 | 276 | 264 | 258 | 50 | 54 |
| U | ZL | 330 | 304 | 301 | 296 | 294 | 26 | 29 |
| U | IT | 330 | 280 | 278 | 266 | 263 | 50 | 52 |
| U | RF | 330 | 286 | 282 | 271 | 266 | 44 | 48 |

For **any** assignment attaining H, at least H−F compatible pairs must be discarded before the rest can be monotone: the survivors, on the very same segmentation, would constitute a feasible solution for F. These bounds exceed 29 in both directions for all three V cases. U does not replicate this threshold in ZL. H−F is not a count of physical page moves, swaps, source omissions or scribal errors. The result is conditional on this comparator and marker rule; it neither establishes real ordering nor proves that even one segment has been translated.

## Exact recurrence and checks

At segment count d, row endpoint r and source prefix size j, store the best compatible count. For the last segment [a,r), F can abstain at the previous layer and prefix j, or use source item j at prefix j−1 only on a match, adding one. S must consume that slot and add its compatibility bit. Both permit skipping source item j via a prefix maximum. At d=0 only r=0 is feasible and scores zero for every prefix. S retains only j=d through d+29: a path any further ahead cannot have sufficient source slots left. This is an integer computation. For both objectives a maximizing path was recovered and its coverage, index order and eligibility checked directly against the literal strings, including the incompatible assignments for S. No uniqueness is implied.

A separately written solver produced the same endpoints and scores, including all 360 entries in each of the final F and S profiles as checked by their digests. The deterministic witness hashes happened to match too; the replay verifies the witnesses rather than requiring arbitrary tie choices. It checks 160 small instances against 118,648 combinations, including 3 strict losses from requiring all the slots and 157 ties.

## Offline verification

Retain the sibling C111/113 and C102 folders unmodified, including C102's expected-b.jsonl. From this directory supply the C102 local inputs. Reference environment: Python 3.12, NumPy 2.3.5, lxml 6.1.1, SciPy 1.17.0 for the sibling import; assertions required. No optimizer is used by the two recurrences.

```sh
sha256sum -c SHA256SUMS
python3 -I -B order.py --toys
python3 -I -B order.py --aggregates
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B order.py "$WS_HTML" "$IVTFF_DIR"
```

The research run used RAM for raw inputs and preregistered preflight, recheck and scoring separately. The export combines those stages with a local reader. The toy and aggregate checks were exercised in memory with the pinned dependencies; the packaged local CLI has not been replayed with separate external files. Missing input checks are unresolved.

The three lines of expected.jsonl are compact ASCII JSON + LF: (1) [C111 preflight SHA, W1 item sequence SHA, per-transcription candidate string array SHA]; (2) main scores; (3) independent scores. Each score row is [H,F,S,H−F,F−S,H−F>29,F final-profile SHA,S final-profile SHA,F witness SHA,S witness SHA]. In witnesses, each record commits to a zero-based row start, segment length, and zero-based original item index (−1 for an F abstention). No original texts, paths of assignments, per-item results or key material are included.
