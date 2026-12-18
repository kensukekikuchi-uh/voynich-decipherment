# C456: how dispersed are the admitted four-word starts across historical P numbers?
Without recovering particular P numbers or manuscript text, the C404 aggregate forces the admitted four-word starts to be distributed across at least **16–24 out of 46 historical P records**, depending on the notation version and branch. No one such record can hold more than **13–18** admitted starts. This supplements C453's within-fragment calculation; comparing the total number of eligible starts with a contiguous comparison block does not match their arrangement.

Run `sha256sum -c SHA256SUMS`, then `node replay.cjs ../c404-four-word-recurrence/expected.jsonl | diff - expected.jsonl`. It reads only the exact-byte-pinned C404/C406/C407 aggregate, not its underlying historical files. The original admitted-window rules, including the separate `!`-padding branch, are unchanged.

For a historical P number r let w_r be the number of admitted starts in all its recorded fragments. The aggregate total W is the sum of the w_r, and the sum B of the C404 sameOverlap and sameDisjoint strata is exactly the number of within-P-number pairs. Thus B is the sum of choose(w_r,2) over the 46 available numbers. This uses both kinds of pair, regardless of textual overlap, because both windows bear the same historical P number.

For fixed W and at most k nonempty numbers, the smallest possible B is attained by spreading W across as many allowed numbers as possible with sizes differing by at most one. Moving one window from a count a to a count b with a≥b+2 reduces the pair count by a−b−1, which proves the balancing claim. This gives the minimum number of occupied P numbers consistent with B. In the opposite direction, after placing m starts in a hypothetical largest number, at least choose(m,2) pairs are spent there and the remaining W−m starts must fit across at most 45 other numbers, with the same balancing bound. Checking all feasible m gives the upper bound on a single historical P record.

| Branch | W | B | Nonempty P numbers, at least | Eligible starts in any one P number, at most |
| --- | ---: | ---: | ---: | ---: |
| Strict H | 61 | 89 | 16 | 13 |
| Strict V | 80 | 117 | 21 | 14 |
| Padding sensitivity H | 96 | 157 | 23 | 16 |
| Padding sensitivity V | 115 | 225 | 24 | 18 |

The replay also independently verifies sharpness using abstract integer weights only. It marks each possible total pair count attainable with k positive abstract row weights summing to W, adding choose(m,2) when a new weight m is appended. It verifies separately that the lower and upper endpoints each have an abstract weight assignment achieving the exact aggregate B. This is not a reconstruction of historical row weights; eligibility, adjacency, recorded fragments, and other manuscript constraints could make abstract witnesses unattainable on the actual page. The two extrema need not be realized in the same assignment.

For descriptive concentration, the optional index W²/(W+2B) equals the reciprocal squared mass sum for the distribution of starts across the recorded numbers. This is not an independent sample size, a p value, or a geometric distance. A P number can span multiple recorded fragments; the P numbering is not an independently measured physical layout. No new readable word, exact recurrence, or plaintext is determined.
