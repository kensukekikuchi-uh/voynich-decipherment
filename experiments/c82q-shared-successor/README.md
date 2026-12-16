# C82-Q | Sharing the next symbol with the order-three history

**Undecided.** The lower bound increased by 168,994,410 integer units, removing 22.18% of the earlier gap. It remains **0.54990 bit per scored position below** the manuscript comparator. Because this is a lower bound, it neither rules out a competitive assignment nor demonstrates one.

| Same branch | Integer units (1/65,536 bit) |
| --- | ---: |
| C78-L2 after eight sweeps | 2,387,192,305 |
| Enlarged scopes, before the new sweeps | 2,398,641,915 |
| After eight new sweeps | 2,556,186,715 |
| Direct order-three comparator | 3,149,012,472 |
| Gap remaining | 592,825,757 |

## Scope

This is a diagnostic on **one** previously studied branch, GZLG+ U of C61-L. The [G reference](https://hdl.handle.net/21.11113/4gssq.0) is Grimmelshausen's *Simplicissimus*, Borcherdt edition, [TextGrid metadata](https://textgridrep.de/browse/4gss0.0), first three books, 92,845 retained words. [ZL3b-n.txt](https://github.com/tobrien6/voynich-manuscript-research/blob/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw/ZL3b-n.txt) supplies ZL P0 words, G grouped units in forward order, training on odd B, evaluating even B. U contains the 2,400 held word occurrences of length at least two not in training and using only the 30 training symbols; 16,450 positions including one terminal event per word. Neither the other branches nor a natural-language prior is adjudicated.

## Proof idea

The scope of a C78 factor contained the **distinct source symbols** of its three-symbol history. The source alphabet is local to the target. All 26^30 assignment functions are allowed, not only injections. For a fixed assignment, the optimal context-independent alias weight for input i is its held count w(i) divided by the summed held counts of all inputs mapped to that letter. The bound allows this target-informed optimum and charges no key cost.

For every history with an out-of-scope successor, select its most frequent such successor, ties to the lowest training index. Add that variable when the history scope has size at most two. With three variables add it only to the first 96 histories ranked by decreasing winning count, then ascending original history index. This extends 409 histories, coupling 4,331 occurrences. The other histories are not discarded.

Let A be the earlier bound before redistribution, including exactly those selective refinements applied by C78, and T its value after redistribution. In a new factor, charge every in-scope successor its assigned reference cost plus the alias cost using the sum over just the in-scope inputs assigned to its letter. An input counts towards that mass even if it never follows this particular history. Floor each log cost independently. Removing the charged successors leaves a subcollection, so C78's prefix and entropy bounds apply to what remains, including its terminal contribution. Call the resulting sum B. It is a second valid bound on the original local cost, not an independent charge.

Initialize each extended entry to T + max(0, B − A). The old corrections T − A still sum to zero under every complete assignment. Eight alternating sweeps now share integer min-marginals across **all** occurrences of each variable, in both roles, preserving its total at every fixed output letter. For d factors and sum b of their conditional minima, assign floor(b/d) plus one to the first b mod d factors. This allocation is monotone in b and never decreases the summed minima. Compact signed storage is promoted before an update that would exceed range. No candidate assignment is pruned.

## Replay

Python 3 with NumPy, assertions on, one CPU. Supply authorized copies of the two files above, not a tree of unrelated transcriptions. In this directory, Bash:

```bash
set -o pipefail
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B couple82.py "$ZL_FILE" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

No network or writes. Lines are [synthetic checks, input receipt and extension counts], [old comparator, digest of all C78 rounds], and [extended initial bound, eight rounds, final bound, strict exclusion]. The assembled program reproduced all 863 output bytes using verified sources in memory. The original run required separate receipts before advancing. Small exact tests compared 46,096 row/assignment costs and 11,934 whole-table conservation checks. Independent implementation with a factored message representation matched the exposure, both old checks, every new round and the decision. Raw texts, score matrices and keys are not included.

Rule, pretest, prior replay, new score and independent comparison manifest SHA-256:
```
6bc7caf0344625227d1157e65d599c7736b9a2a3acfd2882826c966b97af9ae4
56655e0d9e38823776a7d67ed3f0babc5edca7e24f3437803a6d9971e030d911
ca0f357e62faa3fb7bf31a7824aa99f0053a8d6a93cfd0d3e27a5557728c82a2
9afca30e346db7e96729a94d6c2934470121c15cc5ff1434ebcd481cd17f6adf
a81a3dc50494a91429e8223875075ceb102bce8513df3098a8d2d4dda69a3e25
```
