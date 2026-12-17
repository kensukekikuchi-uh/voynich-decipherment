# C213-U | Does low overlap survive a control for within-list singletons?

**No, not by the 0.5% diagnostic.** In the older comparison, if we keep 238 and 207 spellings occurring exactly once in their respective lists, the chance of 13 or fewer common spellings is **at least 6.90%** for every compatible pool. This is a different question from [C209](../c209-overlap/), which freely reassigned the tokens without preserving those two counts and found an upper bound of 0.217% on the same 666 pools.

## What changes

Fix a pool of N distinguishable occurrences with given whole-spelling multiplicities. Choose 299 occurrences uniformly for the zodiac list A, the rest for the pharmaceutical list B. Now **retain only divisions giving exactly the stated singleton count within each group**. Among those divisions ask how often the number T of different spellings that occur on both sides is at most t. Each pool has its own denominator, not the total number of divisions. The probability is a diagnostic under the model, not a posterior probability about the manuscript.

The five sets of permissible pools are exactly the older restricted set in C209 and the four nonempty sets in [C212](../c212-ranks/). For each, the rank or shared-type breakdown used to screen the original pool is **not** imposed on the split. T is not fixed. Nor do we fix both marginal **distinct** counts: doing so would force T by inclusion-exclusion. We only fix the number occurring once and the number of tokens on each side in addition to the pooled spectrum.

|Pool family|B total / singletons|t|Pools|Possible T across all pools|Range of conditional tails, % rounded|
|---|---:|---:|---:|---:|---:|
|Old, compatible with overlap breakdown|233 / 207|13|666|9–19|6.90–100|
|Old, also compatible with the rank-based update|233 / 207|13|254|9–18|9.72–83.43|
|Add one new spelling to B|234 / 208|13|254|9–18|9.71–83.42|
|Add an A-only singleton to B|234 / 208|14|254|10–19|9.27–82.80|
|Add an A-only repeat to B|234 / 208|14|287|9–19|13.34–89.94|

Not one candidate had constant T. A value of 100% means all permitted T were at most t for a particular pool, not that all T necessarily matched the reported figure.

### Why the two diagnostics differ

In the older count, of the 445 occurrences that are within-list singletons, 428 are singletons in the combined pool under **any** division. The extra 17 must come from shared spellings. Each contributes at most two, so even before checking their multiplicities there must be at least nine shared spellings. The extra information changes both the range of possible values and their weights.

The earlier diagnostic measures global departure from uniform partitioning. Here, once the two within-list singleton counts are taken as given, the low overlap alone no longer crosses the same benchmark. That does not explain why there are those singleton counts or prove that both sets of labels come from a single language or naming scheme. Neither makes labels independent of page, writer or subject. These are post hoc alternatives over the **same** [published aggregate](../c202-labels/); the nature of the reported change from 233 to 234 is unresolved.

## Reproduction

The pooled singletons each contribute one within-list singleton, independent of which side they enter. For the pooled types occurring m>=3 times, placing j tokens in B contributes: (a) j repeated-in-B occurrences if j>=2, else 0, (b) one within-list singleton iff j=1 or m-j=1, (c) one B singleton iff j=1, and (d) one shared type iff 0<j<m. Multiply the weight by binom(m,j) and aggregate states with equal four totals. Keep total (a) <=26 and total (b) <=19, safe for all five target scenarios. There are no negative updates. Each state gives only one possible count of split doubles q: q=(singleton A + singleton B - pooled singletons - total(b))/2; only one count of doubles entirely B, f=(B-singleton B-total(a))/2; and only one number z of pooled singletons entirely in B, z=singleton B-total(c)-q. If these are feasible, multiply by binom(#doubles,q)*2^q*binom(#doubles-q,f)*binom(#pooled singletons,z). The number shared is total(d)+q. All occurrences are distinguishable. Compare exact fractions, not their floored representations. Check small cases by direct enumeration, including impossible assignments and fixed T.

An implementation guard on the first attempt incorrectly capped the extra singletons at 18. The A-only singleton addition requires **238 + 208 − 427 = 19**. An assertion stopped that attempt after the old replay, before a complete conditional score. The replacement uses the maximum over the registered inputs and matched the original synthetic checks and all input receipts. Protocol, inputs and target thresholds did not change.

Keep C202, C209 and C212 in their sibling directories and run in this directory using modern Node:

    node check.cjs --toys
    node check.cjs --full

Both modes passed in V8 with in-memory inputs. In addition to the older checks the conditional test compared 23,954 individual assignments on 96 small spectra, including 11,480 impossible, 2,023 constant and 102 variable conditional cases. A separate implementation using two subproducts and complementary coefficient matching reproduced the pool digests and all output bytes.

The single JSON line contains five rows, in the order above. Fields are [case, pool count, number at or below 1/200, number with T constant, smallest minimum T, largest maximum T, smallest maximum T, largest minimum T, per-pool digest, minimum, maximum]. Per-pool rows contain the sorted multiplicities of two or more, exact unreduced numerator and conditional denominator as decimal strings, and the smallest and largest T. They are sorted lexicographically on integer spectra and hashed as compact ASCII JSON of all rows plus LF. Extrema give floor(10^12 times the probability), tie count and SHA-256 of the similarly ordered array of tied spectra. The calculation compares fractions by cross multiplication before display rounding.

Protocol SHA-256 5f8de397771eed6c342122860f1de3b8f95287f5134cd3ddb63be2232309007e. No individual labels, new transcription, reinterpreted historical counts or images were used.
