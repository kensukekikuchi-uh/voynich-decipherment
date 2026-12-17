# C125-E | Variable-length unknowns and no limit on rows per entry

**A single nonempty output string per Han character still cannot encode 330 of the 359 comparator entries** under the complete-row, single-face assumptions below, even if every transcription placeholder can independently conceal any string (including nothing). This is a conditional upper bound on coverage, not a decipherment or a test of the author's later 243-item proposal.

| Title included, whole-face relaxation | ZL | IT | RF |
|---|---:|---:|---:|
| Matched orientation, left ends | 359 | 359 | 359 |
| Matched orientation, right ends | 322 | 311 | 311 |
| Minimum omitted, same orientation | 37 | 48 | 48 |
| Opposite orientation, smaller bound | 308 | 306 | 306 |
| Same orientation, one free exterior symbol at each end | 327 | 315 | 319 |
| Opposite orientation, same slack | 359 | 359 | 359 |

These are upper bounds except the omissions, which are lower bounds. Same orientation requires 8, 19 and 19 omissions beyond the allowed 29. Removing the titles instead gives same-orientation upper bounds 187, 185 and 185 without slack. No branch above certifies that its bound is attainable. The last row is uninformative.

## What was allowed

Use the exact input of [C117](../c117-endpoints/) and [C102](../c102-capacity/). Choose any distinct entries in any order. Each is assigned one nonempty interval of complete rows on one face, with no row reused; unused rows or entire faces are free. There is **no seven-row cap**, fixed rate, injectivity, paragraph-tag constraint, star requirement or special marker rule. Every Han character always emits the same nonempty string. The right-end test views the input and the corresponding output from the other end. The interior is not solved. In sensitivity r=1, a row endpoint can skip zero or one output character, independently at each tested end. The test is permissive if slack is present at both ends: it never subtracts slack from the total room available.

Source: [Chinese Wikisource contributors, revision 2490492](https://zh.wikisource.org/w/index.php?title=%E7%A5%9E%E8%BE%B2%E6%9C%AC%E8%8D%89%E7%B6%93&oldid=2490492), [CC BY-SA 4.0](https://foundation.wikimedia.org/wiki/ToU). The main runs checked the revision and content projections independently of the HTML wrapper. C125 wrapper: 140,663 bytes, SHA-256 28fbf9f779522efbefee629922a17e7bd6aeb61b6705e10132d4095f36ed34d3. This digital edition is a comparator, not a verified copy of [Stolfi's edition](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/papers/voynich/2026-02-10-sps-is-sbj.pdf). For the [three transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) see [C100](../c100-cohort/) for attributions and normalization: first alternatives, P0, the same 23 faces ending at f116r locus 30. They are not independent manuscripts.

## Why the upper bound holds

1. Build the trie of source prefixes shared by at least two entries, including the root; reverse source characters for suffixes. A node at depth h must emit at least h common output letters. These h-letter prefixes must extend the parent's chosen prefix by one letter. Neither unique codes nor decoding boundaries are required.
2. From any proposed row end look as far as the opposite end of the face, stopping immediately before the first `#`. Its continuation is unconstrained if there was a `#`. Extra rows seen in this look-ahead are harmless: a genuine interval for an entry with k characters must have at least k emitted letters before it can end. The Q sensitivity instead sees only the endpoint row with a free continuation and ignores capacity across rows.
3. Enumerate the observed prefixes at each depth, including the slack alternative when allowed. Pad short observations to maximum depth with a fresh sentinel to supply a representative path. Once a real path leaves the observed prefix tree, any remaining compatible rows already have unconstrained tails: a longer exact observation would have supplied that prefix. Continuing down any one descendant of the last represented prefix retains those rows and the parent-child relation. The sentinel is not a plaintext or a wildcard in exact matching.
4. For any fixed threshold j from zero through maximum depth, reserve every row with an unconstrained continuation and fewer than j known letters in its shortest option. Remove it from the endpoint test and restore one **global** slot per reserved row, not one per prefix. This bounds all assigned entries using such endpoints, even though letting the remaining intervals run across reserved rows may overcount further.
5. For each source node g, output prefix t and distinct source length k there, count the maximum number of disjoint shortest intervals reaching k letters or an unknown from compatible, unreserved starts. A true interval can only be longer. The maximum is exact for that relaxed demand: scan starts backwards, accepting a feasible interval when it ends before the previous accepted one (latest-start interval scheduling). Add the number of entries at g shorter than k. The minimum of these bounds and the node size is A(g,t).
6. Bottom up, B(g,t) is the lesser of A(g,t) and the number of entries local to g plus the sum over shared children of their largest B compatible with extending t. Children may compete for the same endpoints, but ignoring competition only enlarges the upper bound. L drops the extension consistency while retaining the child size bounds. Add the reservation once, cap at 359, minimize across j, then take the smaller of the two applicable endpoints. Different sources of relaxation need not yield ordered aggregate bounds when their reservation families differ.

## Replay

From this directory, Python 3 with NumPy, no network:

```sh
sha256sum -c SHA256SUMS
python -B endpoints.py --toys
python -B endpoints.py --aggregates
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B endpoints.py HTML_PATH IVTFF_DIR
```

Use unmodified sibling scripts. The source-mode computation uses the pinned methods in the same way as in the in-memory run; the two offline check paths were tested in memory. Expected compact JSON + LF: line 1 is C117 input digest plus observations indexed by transcription, output side and F/Q. Each entry is [row count, free-tail count, original-row-order digest]. Line 2 has 96 keys: W1/W0, transcription, source side L/R, output side L/R, F/Q, slack 0/1. Fields: max depth, representative trie size, per-j [reserved,L root,B root], overall L and B, digest of the per-j arrays of [max A,L,max B] in shared-node order. Unequal traversal orders are not counted as evidence.

Preregistration SHA-256 `dc8cd1e3f36354a0654b187d5cea71ec00847d7014b0e89e1aba9d695cdad4b8`. Independent implementation, common preflight and result files exactly equal, including 12 observation digests, 1,032 reservation/root triples and 96 inner digests; comparison manifest `561dd81a354bf975b163ddd95d91665683ebf911b8e82d5946c685772b482a1e`. The primary synthetic checks included 1,344 interval, 206 prefix/completion and 1,152 encoder comparisons. The original and helper checks do not establish any correspondence, reading or meaning. No source text, key or position-level result is included.
