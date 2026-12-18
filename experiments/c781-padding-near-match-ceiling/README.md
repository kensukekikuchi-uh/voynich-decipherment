# C781–C786: a padded-body enlargement cannot rescue all four labels

Audit the previously pinned f75r historical records through frozen aggregates and method bytes only. The body pool remains complete words in the same numbered P record of both H and V. A "record" below is one (numbered row, normalized spelling) pair. A one-substitution result means same-length literal comparison in the fixed order, not one substitution followed by free letter rearrangement. No source word, original image or manuscript reading is recovered.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c379-short-entry-letter-coverage/expected.jsonl ../c379-short-entry-letter-coverage/replay.cjs ../c757-small-common-label-permutations/expected.jsonl ../c343-label-specificity-controls/replay.cjs ../c750-l-label-shapes-and-overlap/expected.jsonl ../c744-shape-order-and-fit-symmetry/expected.jsonl | diff - expected.jsonl
```

## C781–C782: compare the same scope before and after removing synchronization padding

C343 and C379 pin the same canonical normalized P/L historical record projection. Their single-word body paths have the same fragment and dot rules, and intersect normalized word spellings by the same P number. C379 accepts otherwise eligible letter cells with padding and removes the padding within those cells, while C343 requires only letters. Every old strict shared record therefore remains in the enlarged set with the same spelling. At length five there were 59 strict records. The enlarged C379 ordinary-control denominator is 240 incidences against four same-length L labels, hence 60. The padded pool adds exactly one record at length five, not necessarily a new literal type or a distinct P number. The label spelling rules in these two comparisons are unchanged.

Even the wider body-word inventory cannot give a same-bag match to any of the four single labels. C380 examined 420 slot/order choices and none had complete trigram coverage. If an eligible body word used the whole same bag, that exact permutation would supply all its own trigrams to the inventory and pass. Thus the conclusion covers exact literal copies and literal anagrams, not combinations of edits and rearrangement.

## C783–C784: a single additional record cannot supply a one-position variant for too many labels

No strict record is one position away from any of these labels, so only the added record can supply a new one-substitution hit. Fix a candidate spelling. If that candidate were one position away from each of the three B labels, all three pairs of B labels would be at most two character positions apart. Each B has five different symbols, so every pair would have to share at least three symbols and their overlaps would sum to at least nine. The prior anonymous source-profile bound is eight, which excludes this case even under any possible within-word arrangement of the old bags.

The remaining possible way to reach three labels is the first label A plus two of the B labels. The argument works even for unordered bag-distance-one matches, and therefore also excludes literal one-position matches. A has four distinct symbols, and a B within bag distance two of A must contain at least three of them. If either of the two B words contains all four A symbols, their union outside A can contain at most three distinct symbols. Otherwise each has exactly three A symbols. If the common candidate has five distinct symbols, a one-substitution change from A retains its four original symbol types and adds a fifth type; both B words then include that same new type. If it has four distinct symbols, each of these two all-distinct B words must contain that four-type support, including at least one shared type outside A. A candidate with at most three distinct symbols would not be one change away from either B. Thus in every case the two B words cover at most three of the seven active symbols outside A. The remaining B word alone would contain at least four symbols absent in the other three words. Those four symbols would have identical four-slot count profiles, contradicting the old maximum profile-class size of three.

Therefore regardless of the identity of the additional record, at least two of the four labels still lack a one-position match in the enlarged body pool. This is a partial exclusion and does not establish whether the added record actually recovers anything.

## C785–C786: separate a shared substitution from independently changing each label

The four source bags and hence the four ordered strings are distinct. Any one shared order-preserving injective map must produce distinct output strings. Under the one-position allowance the added candidate can therefore rescue at most one of the four labels under such a shared map. If all four can be matched somehow in this padded scope, there are at least six changed positions in total with independent letter edits in each label and at least seven for one shared injective map. These counts are necessary minima under that narrow fixed-length comparison, not actual changes assigned to the manuscript or evidence for a single translation.

The replay also covers all 1,110 anonymous profile tables allowed by the earlier structural deductions and tests their radius-one bag neighborhoods. It verifies that a common candidate bag can be a one-change neighbor of at most two labels in every such table. It need not be a spelling the body actually contains. The program does not search the new body word, recover candidate values, or certify any relation to a physical text location.
