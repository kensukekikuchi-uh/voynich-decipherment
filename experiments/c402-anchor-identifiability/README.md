# C402–C403: how many independently known word bags would resolve the fitted alphabet?

Even **if** all four training L words had independently established correct unordered plaintext letter bags, and **if** one fixed letter injection and free reordering within words were right, twelve active-symbol maps would still fit those known bags. This compares hypothetical additional evidence. No such plaintext anchors were established.

## Input and the intrinsic ambiguity (C402)

Run `node replay.cjs F75R` using the [held historical f75r file](https://voynich.nu/q13/f075r_tr.txt). The replay verifies the canonical historical H/V records and makes no additional retrieval. Use the four same-number H/V shared single-word L entries and the other two two-word entries as in C398–401. Ordinary types are strictly dot-bounded full letter sequences shared in the corresponding numbered P row by H and V, counting each distinct spelling once. Remove simple editorial comment marks from eligible L text and synchronization padding `!` only in otherwise eligible letter segments. No unknown symbol is reconstructed.

For each active source symbol, record the vector of its counts across the four training words. If two source symbols have identical vectors, assigning their two distinct target letters in either order gives the same four known bags. Eleven active symbols form eight classes, six of size one, one of size two, and one of size three. Four same-class symbol pairs remain unresolved, and the two class permutations give 12 active maps conditional on the four bags' compatibility.

An extra word whose symbols are all active could distinguish two such symbols if their counts in it differ. We can determine this from the source alone. It says which additional source-type bags would be informative **if** their correct contents were independently supplied. Include only fully exposed types and exclude exact training types. L counts refer to the additional word slots, not an assumption that their full phrases are all exposed.

| Extra candidate set | Candidates | Fully exposed | Types that separate at least one pair | Pairs separated by at least one candidate |
| --- | ---: | ---: | ---: | ---: |
| Four L word slots | 4 | 2 | 0 | 0 of 4 |
| Strict ordinary P types | 102 | 18 | 9 | 4 of 4 |

Among ordinary types the minimum is **three** extra known bags, and there are 13 distinct minimal sets. The deduplicated union with L has 105 types, of which 20 are fully exposed, and does not improve this. The candidate counts describe recorded word shapes, not confirmed labels or known meanings.

## Robustness to one unavailable or wrong word bag (C403)

Across the 18 eligible P types the sorted numbers of types that distinguish the four respective unresolved pairs are 1, 2, 7, 7. To see the limitation, regard each feasible active map as a codeword of its predicted extra bags. For any two distinct maps, some target letter receives a different source symbol in the same class. Every extra bag that distinguishes those two source symbols has a different count for that target letter. Conversely, exchanging just the pair with the smallest count achieves exactly that many differing bags. Thus the minimum Hamming distance among these map predictions is the smallest pair separation count.

Losing an extra bag at a known location requires distance at least two to preserve uniqueness; correcting one arbitrary wrong extra bag at an unknown location requires at least three. Even all eligible ordinary types, with or without the two fully exposed L word slots, cannot protect against losing **one** added bag: one unresolved pair can only be separated by a single observed type. There is no robustness result for errors in the four original hypothetical bags, newly exposed symbols, or a different writing process. No candidate type, character-class membership, assignment, or plaintext is released.
