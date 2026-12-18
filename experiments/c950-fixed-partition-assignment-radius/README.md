# C950–C956: how far apart can optimal assignments be within a fixed partition?

The input is the anonymous projection of `experiments/c111-c113-assignment/README.md` and `expected.jsonl`, verified in private main at commit `3dcacea222926d511f8ed5d44e77f00aaa733633`. No earlier solver, original text, reference entry or physical position is read. C111 archived many index assignments at one selected partition under each set of rules; this analysis converts the factorial counts into lower bounds on assignment ambiguity at that same partition.

## C950: fix what is counted

Each witness partition is 330 nonempty intervals, each wholly on one face and with 1–7 consecutive lines. Its 359 reference items have fixed identifiers. An assignment is partial injective: one item at most per interval, and each reference index used at most once. Reference index order is not imposed. The old V maximum is 330 for ZL and RF, and 329 for IT; the U maximum is 330 in all three. Unassigned intervals are not part of an exchange group.

In one such fixed witness, the old count lower bound is 2^k from the product of the factorials of mutually disjoint exchange-group sizes. Every permutation within a group preserves the underlying optimum; the same set of items is used. When the main and independently authored implementations choose different fixed partitions, neither their groups nor counts are added.

## C951: convert count to a lower bound on active intervals

Let the nonsingleton groups have sizes g_1,...,g_t, and m be their total size. The product of g_i! is at most m!, by the multinomial coefficient. Thus m must reach the first integer for which m! >= 2^k. Main and independent give these separate bounds:

| Branch and edition | Matched intervals | k (main / independent) | At least this many active intervals (main / independent) |
|---|---:|---:|---:|
| V / ZL | 330 | 837 / 515 | 146 / 99 |
| V / IT | 329 | 815 / 501 | 142 / 97 |
| V / RF | 330 | 869 / 505 | 150 / 98 |
| U / ZL | 330 | 976 / 548 | 165 / 104 |
| U / IT | 330 | 879 / 509 | 151 / 98 |
| U / RF | 330 | 885 / 505 | 152 / 98 |

## C952: every admissible center has a distant optimum in the same orbit

Within each exchange group, forbid the interval-to-item pairs used by an arbitrary partial-injective center defined on the same partition. Among the mappable pairs in that group these are a partial matching, possibly empty, because the center is injective on the entries it uses. Extend this partial matching to a bijection on the group, then cyclically permute its targets to avoid every forbidden pair. Groups of size at least two allow this, and their item sets are disjoint. Combining these permutations gives a feasible archived optimum that disagrees with the center at each of the m active intervals; the distant optimum may depend on the choice of center. Inactive intervals are held at their witness values in this construction.

Count Hamming distance by intervals where the assigned index changes, including an unassigned interval as a separate value. The orbit's diameter is exactly m: two members cannot differ outside the active rows, and one groupwise cyclic permutation differs from the witness on all active rows. Its minimum enclosing radius among partial-injective centers on that same partition is also m, since every admissible center has a member at least m away and the witness itself is an admissible center at distance at most m from every member. The active assignments are therefore not just many tiny changes near one proposed assignment. For example, the weakest independent V witness still has an optimal assignment differing in at least 97 interval assignments from any one admissible center on its partition. No new reference item need be used; only the interval-to-index pairing changes.

## C953: bound the largest exchange group separately

Suppose n intervals are matched and every exchange group has size at most g. For an upper bound, unused matched positions can be placed in fictitious singleton groups, since 1!=1. The factorial product is maximized by packing groups of size g and one leftover group, giving (g!)^floor(n/g) times (n mod g)!. To see this, for two positive group sizes a >= b with a < g, move one position from b to a; the factorial product changes by (a+1)/b >= 1. Repeating packs the groups as claimed. The replay uses exact integer arithmetic and matched n (329, not 330, for V/IT).

| Branch and edition | Minimum largest group (main / independent) | Active minimum *if* largest equals that lower bound (main / independent) |
|---|---:|---:|
| V / ZL | 14 / 6 | 325 / 327 |
| V / IT | 13 / 6 | 328 / 318 |
| V / RF | 15 / 6 | 326 / 321 |
| U / ZL | 19 / 7 | 330 / 313 |
| U / IT | 15 / 6 | 329 / 323 |
| U / RF | 15 / 6 | 330 / 321 |

For a group each participating interval can receive any index in that group among archived optima. These are distinct or conditional bounds, not recovered group sizes. In particular, the unconditional active minimum and the largest-group minimum need not be attained together.

## C954: what could disambiguate the indexed structure

The bounds hold within already selected maximizing fixed partitions under the archived constraints; they do not compare which partition is actually right. A matching cardinality of 330 is not evidence of one indexed assignment, and distinct assigned indices do not ensure different words or independently correct semantics. A test between two of these candidates would require an independently judged exact correspondence on an interval where they predict different indices, held out from witness selection. Semantic validation would require evidence for meaning as well, not just an indexed correspondence. No such observations are supplied here.

## C955–C956: how many exact reference answers would resolve even one such orbit?

Consider a hypothetical answerer that, when given a specific interval, independently supplies its correct exact **reference index**. Assume those exact answers are consistent with some member of the single fixed exchange orbit, and the groups and their candidate item sets have already been specified. For a group of size g_i, receiving g_i-1 answers fixes the last by injection; if two or more are unanswered, switching two unused indices gives an undistinguished candidate. Thus even adaptively the exact minimum is h=sum(g_i-1) across the groups. This is a model of individually prompted complete index answers, not what is available in the archives, and it does not apply to questions with compound answers or a verified answer outside the orbit.

To bound h from the aggregate, set b_i=g_i-1. For positive integers a,b, (a+1)!(b+1)! <= (a+b+1)!: dividing the right side by the two left factorials gives binomial(a+b+1,a)/(a+1) >= 1. Merging all the b_i therefore gives product g_i! <= (h+1)!, so the first-column h bounds below are the C951 active minima minus one. If the largest group is capped at g, packing the b_i into piles of size g-1 with at most one leftover instead gives (g!)^floor(h/(g-1)) times ((h mod(g-1))+1)!. Its packing also uses the fewest rows for that many answers, h+ceil(h/(g-1)), which the replay checks against n. Applying that at the minimum possible largest group gives the separate conditional column.

| Branch and edition | Exact interval answers at least (main / independent) | If largest group equals its lower bound (main / independent) |
|---|---:|---:|
| V / ZL | 145 / 98 | 301 / 272 |
| V / IT | 141 / 96 | 302 / 265 |
| V / RF | 149 / 97 | 304 / 267 |
| U / ZL | 164 / 103 | 312 / 268 |
| U / IT | 150 / 97 | 307 / 269 |
| U / RF | 151 / 97 | 308 / 267 |

The smallest of the separate independent lower bounds is 96. This refers to exact individually supplied **indexed answers** under the stated orbit-and-query model. It does not count independent manuscript readings, imply answers can be obtained, or determine how many observations would be needed to reject a wrong orbit. A verified correspondence that lies outside all allowed group choices may reject the chosen orbit without identifying a correct one.

## Replay

`node replay.cjs | diff - expected.jsonl`

The replay uses only the anonymous numbers embedded from the pinned projection. It neither reads nor reconstructs reference entries, historical labels, chosen exchanges or plaintext.
