# C682–C686: how to test two label queries with one shared character map

This is a conditional method based on C678–C681's archived direct-herbal-label comparison. Both existing one-word label proposals point to the same candidate larger page; neither source token was found unchanged in that page's admitted body. The archived counts are only occurrences and eligibility. No first or second source spelling, target word type inventory, or independent plant identity is available in this analysis. Word divisions and the pairing of the two query slots are held fixed.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c678-two-labels-shared-name/expected.jsonl ../c678-two-labels-shared-name/replay.cjs | diff - expected.jsonl
```

## C682: the ordered condition is the equality pattern across both words, not just within each word

For a nominated pair of candidate words, a common order-preserving injection exists exactly when the individually aligned lengths agree and the equality relation between **all positions of the two words together** is identical on the source and candidate sides. The forward implication follows from consistency and injectivity. For the reverse, send each source letter to the corresponding target letter at any of its occurrence positions; the matched equality relation makes the assignment well-defined and injective. Once the two ordered words fit, the map on their active symbols is unique, but its extension to inactive symbols is not determined.

Two individually admissible patterns are not enough. In an artificial example with source `ab,ac`, targets `xy,xz` work; `xy,zx` have unchanged word lengths, equally permissive per-word patterns and one letter shared between the words, yet require two different images of the source first letter. They fail the ordered test.

## C683: the analogous test for freely permuted letters uses the full multiset of two-slot profiles

If letters can be rearranged within each word without crossing its boundary, summarize each letter by its counts in the two word slots. The nonzero two-component vectors, as a multiset, must agree. This is sufficient because matching letters only within each equal-vector block yields an injection preserving both per-word count distributions, after which the orders can independently be rearranged. In this model the previous `xy,zx` candidate now passes. But equal per-word multiplicities plus the same number of shared letters still do not suffice: `aab,aac` versus `xxy,yyz` have those local properties; the one common letter occurs (2,2) times in the sources and (1,2) in the candidates, so no common bag-preserving injection exists. The examples are artificial, not positions from the book.

## C684–C685: feasible maps, paired output types and measured spelling differences are distinct

The number of active injective maps for a fixed feasible bag pairing is the product of the factorials of the multiplicities of its equal-profile classes. In the ordered case at most one active map fits a fixed nominated output pair. The actual body type count U was not saved; the two-label search over ordered type pairs is at most U², bounded here by 2,500, 3,721 or 2,704 using the respective token totals. Those are type-pair ceilings, not actual compatible counts or counts of two independent sites. The two words draw on the same candidate body. A future allowed check could score all such pairs while retaining only aggregate overlap and compatibility counts.

Because each source token had zero unchanged occurrences in the admitted body, any successful **ordered** two-word assignment must change at least one character occurrence in each source word. If their source symbol sets are disjoint (not established), it must change at least two distinct active source bindings. Those are not counts of historical edits and do not constrain unused alphabet values. If arbitrary rearrangement within a word is allowed, an unchanged count bag could match an anagram despite the ordered exact zero, so the same lower bound on changed character identities does not follow.

## C686: verification and limits

The replay compares the ordered and bag criteria to direct enumeration of active injective maps on 1,536 small synthetic examples. It tests both matching and nonmatching pairs and ambiguity in the bag case. No cross-word letter pattern, actual paired-key result, or correct label name is available in the manuscript archive. Unavailable target or label data are not an empty word and do not count as a negative.
