# C957–C963: adding reference order would narrow a fixed assignment orbit, but that order is not verified

This audit uses only the C111 fixed-witness counts already relayed in `experiments/c950-fixed-partition-assignment-radius/README.md` (SHA-256 `d67c42edd28027fcdd11d89e001e0ac147942aaade0e3f78ba77f25850c83a51`) and `expected.jsonl` (SHA-256 `4167eef5b2ee0ad4259905798962bdba59699428070cda8e180e526660f8263e`). The archived assignments impose no reference index order. The hypothetical order tests below distinguish how restrictive an extra premise would be from inheriting proof of that premise.

## C957: freeze both orders before testing

In one fixed witness orbit, both the matched interval set and the set of reference items used stay fixed. Use n=329 for V/IT and n=330 otherwise; ignore the fixed unmatched V/IT interval for the order test. Suppose an external witness supplied one ordered list of the matched intervals and one linear ordering of the reference indices. With no exceptions, at most one member of the orbit assigns the ith reference item to the ith interval in a fixed direction. If a fixed external circular order is available instead and the start and direction are not specified, at most 2n members could obey exact cyclic order. Neither model assumes that an arbitrary reordering or an order selected after the fit is evidence. At most one does not show that the orbit contains even one.

## C958: upper-bound how many assignments can follow order with exceptions

Let e be the number of matched interval/item pairs that may be removed before checking order. A candidate that can be brought into order by removing fewer than e pairs can also be brought into order by removing exactly e; remove any additional retained pairs. Count ways to choose e omitted rows and e omitted item identifiers, then biject those omitted sets in e! ways. The retained linear ordering gives at most one pairing. Therefore the number of members that can obey the fixed linear rule with **up to e exceptions** is at most

choose(n,e)^2 * e!.

For the circle with unknown start and either orientation, multiply this bound by at most max(1,2(n-e)), for the two directions and possible start among retained items. These upper bounds do not need the unknown exchange-group identities. Multiple descriptions of the same member are counted more than once, and the bound counts possibilities outside the actual orbit too. No inference of attained order or real mistakes comes from these upper bounds.

In each witness there are at least 2^k distinct optimal assignments in the fixed orbit. Whenever the relevant upper bound is below 2^k, **some** optimal member fails that order rule even at the allowed number e. Here are the largest e for which this counting certificate succeeds; the absence of a certificate above a threshold does not show that every member then fits.

| Branch / edition | Fixed linear e, main / independent | Circular either orientation e, main / independent |
|---|---:|---:|
| V / ZL | 72 / 41 | 71 / 40 |
| V / IT | 69 / 39 | 69 / 39 |
| V / RF | 75 / 40 | 74 / 39 |
| U / ZL | 86 / 44 | 85 / 43 |
| U / IT | 76 / 40 | 75 / 39 |
| U / RF | 77 / 40 | 76 / 39 |

These numbers describe disagreement **with one fixed externally supplied order for that test**. An arbitrarily chosen reference permutation could make any single assignment increasing. The table neither shows that all optima violate one historical order nor gives a minimum error count for the actual manuscript.

## C959: one independently answered rank comparison would be informative but local

Consider two distinct intervals in one exchange group and an independently fixed **linear** ordering on its distinct reference indices. Compare whether the assigned first index comes before or after the second. Swapping just these two assigned indices gives a bijection between the two outcomes within the full exchange orbit. For r comparisons of pairwise vertex-disjoint interval pairs, each pair within a group, the r swaps commute and independently flip the outcome bits. Exactly one out of 2^r parts of the full orbit satisfies any given answer pattern. This is a fraction of a conditional mathematical candidate set, not a probability for the true historical order, and it need not hold after other filters or for overlapping pairs.

## C960: the measurement to ask for is not a new scoring rule

A sequence rule can serve as independent validation only if the relative order of pre-fixed, candidate-discriminating intervals and reference entries was established without selecting the interval assignment to optimize it. A physical reading order and an independent reference order would still need a reason to correspond. No such paired ordinal answers, known reference entries or verified meanings occur in this archive. This is a possible cheaper disambiguation question than a full index answer, not evidence for a language.

## C961–C963: an exact test if two anonymous ordered class lists become available

The count bound does not tell whether there is a compliant member in a particular orbit. That can be decided exactly without inspecting word tokens if someone authorized can provide two class-ID lists for the **same** witness. Assign each exchange group one anonymous ID. Give each invariant matched interval/item pair its own singleton ID, never a common singleton marker. In independently frozen matched-row order, write each row's class as list A. In independently frozen reference order, write each of the fixed used items' classes as list B. These two lists must have identical ID multiplicities and length n. No class spans another witness. If the multiplicities differ, the projection is invalid, not a failure of the candidate reading.

An increasing partial matching of intervals to reference positions must match like classes and therefore corresponds to a common subsequence of A and B. Conversely, take any common subsequence and align its selected matching-class index pairs. The unselected rows and unselected items of each class remain equal in number, so they can be bijected arbitrarily inside their class, producing a full member of the fixed orbit. Thus the fewest matched pairs that must be omitted to satisfy a fixed directed linear order is **n minus the length of the longest common subsequence** of A and B. For a fixed circular reference order with unknown start and orientation, maximize this subsequence length over rotations and reversals of B. Any first retained item can serve as the start before omission, so doing the rotation first does not forbid a legitimate later cut. This does not allow changing the row order as an additional fitting step.

If the minimum is zero, the order is possible in at least one orbit member; this does not demonstrate a historically true correspondence. If a rule requires zero exceptions and the minimum is positive, that rule is infeasible **in this orbit with these independently supplied orders**. Other partitions and other groups remain separate questions. The projection needed is just the two class-order lists, not characters or names, but it is not present among the anonymous C111 aggregates.

The replay checks illustrative anonymous lists and all 350 matching-histogram pairs of binary lists of length one through five. A separately enumerated set of actual rank assignments gives the same exact minimum in each such small pair, also allowing rotations and reversal. The examples are artificial and do not recover any manuscript order.

## Replay

`node replay.cjs | diff - expected.jsonl`

Integer arithmetic tests the upper bounds against the archived powers of two. A separate artificial fixture verifies the ordered-class algorithm. The replay never accesses the text, the reference, or source-dependent earlier code.
