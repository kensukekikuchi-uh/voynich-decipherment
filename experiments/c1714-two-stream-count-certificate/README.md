# C1714–C1719: count how many of the old candidate assignments could be a two-stream interleaving

Anonymous pins only: C957–C963 manifest 8f45e153881957569a17436afba894ee519bfd2630fed8a5409d9c6e333bedd9 for the twelve independent (n,p) witness rows, and C1702–C1707 manifest 8403a82d155ebe60455617118c526526736e8e9ba3b1d2f7e11553df76a6ce09 for the bounded-stream model. In each witness a fixed set of n matched intervals and n used reference IDs admits at least 2^p distinct optimal assignments. Witnesses use separate underlying partitions and cannot be added. No actual row order, reference order or matched ID is available in these rows.

C1714. Suppose a linear row order and reference order are independently fixed. A candidate assignment is a permutation of n references in row order. A permutation can be partitioned into two order-preserving streams exactly when it has no decreasing chain of length three (C1702). Let D_n count all such permutations on n references, including permutations outside the archived witness orbit. The count is exact for the unrestricted space, not an orbit membership count.

C1715. To count D_n without obtaining any ordered IDs, track the length r of the longest increasing suffix in each accepted permutation. Insert the next largest rank anywhere. If it is followed by a decreasing pair, that new maximum makes a decreasing triple; otherwise insertion is allowed. Thus for a suffix of length r, the eligible insertions are immediately before its last j entries for j=1,…,r, or at the end. In the former cases the new suffix length is exactly j; in the latter it is r+1. Conversely deleting the largest rank from every accepted child gives exactly one accepted parent. Starting with the empty permutation, the recurrence gives 1, 1, 2, 5, 14, 42, 132, 429 for n=0,…,7. The replay also checks these counts by separate direct permutation enumeration.

C1716. For a budget e of removed interval/reference pairs, any feasible repair with fewer deletions can be extended to exactly e. Choose the e omitted row positions and e omitted reference IDs, allocate these IDs to those rows in e! ways, and use one of D_(n−e) accepted relative orders for the remaining positions. Therefore at most choose(n,e)^2 times e! times D_(n−e) assignments in the entire space can meet the fixed two-stream rule after up to e pair removals. The formula may count one assignment more than once. If only the reference order is circular with unknown start and either orientation allowed globally, and the row order is still fixed, multiply the bound by at most max(1,2(n−e)) choices on the surviving reference order. Both streams obey the same tested orientation.

C1717. When the applicable upper bound is below 2^p, at least one assignment in that fixed archived orbit must be incompatible with the rule at that budget. Largest budgets certified by this count (fixed linear / reference circular with either orientation) for the main witnesses are:

| Rule branch | ZL | IT | RF |
| --- | --- | --- | --- |
| V | 15 / 15 | 14 / 13 | 19 / 18 |
| U | 29 / 28 | 20 / 19 | 20 / 19 |

For each of the six independent witnesses this unrestricted-space counting certificate gives no budget, even zero. That is not a claim that its orbit all fits. Nothing is added across witnesses; the estimates are one-sided existence certificates under an extra order hypothesis.

C1718. The two-stream test allows more assignments than C958's one-stream test, so its unrestricted-space count certificate can only become weaker. A solver or historical report should not interpret a narrower feasible synthetic permutation class as proof of the orientation, of the presence of streams, or of any real sample's reference indices. A separate certificate using structure of the exchange groups may do more than the unrestricted-space count alone.

C1719. For each branch we still need independently verified matched intervals and reference orders, and which fixed candidates the test applies to. Counting cannot supply an empirical pass, an actual failed reference item, an identity crossing, or a reading. No old executable, original word, historical rank series or manuscript data is used by this replay. Run node replay.cjs and compare stdout to expected.jsonl.
