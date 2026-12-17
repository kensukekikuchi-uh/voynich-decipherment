# C208-R | How many spellings would a repeating set of roles need?

**If every zodiac label is just one of 30 repeated roles, at least one role needs eight or more different full spellings.** Restricting each role to a single spelling leaves at least 209 occurrences that cannot be covered. Even eight spellings per role are too few if additional published totals from the comparison with pharmaceutical labels hold.

This is about **whole labels**, not digits, endings or names embedded in longer labels. It assumes one common vocabulary per role across the list. No position is interpreted as an actual degree, planet, weekday or person. No order or equal number of occurrences per role is assumed.

## Bounds requiring no random model

Use only the [C202](../c202-labels/) aggregate for [Zandbergen's label discussion](https://www.voynich.nu/extra/labels.html), with multiple words in a label kept together.

* **Tier I.** Of 299 zodiac labels, 238 occur once within that list. The 61 others have at least one and at most 30 further distinct spellings. Thus the total D is between **239 and 268**.
* **Tier II, conditional.** If there are 469 different labels in the combined list and 13 common to the two lists, the two distinct counts must sum to 482. In the other list, 207 spellings occur once. Either 233 or 234 total observations allow at most 220 different spellings there. So D must lie between **262 and 268**. The source discusses a change from 233 to 234, not a verified replacement for every combined statistic. Keeping the other numbers fixed is a sensitivity calculation only. The checker builds abstract multiplicities compatible with the reported overlap breakdown for each D in this range. These are not recovered lists.

With r roles and at most k whole spellings per role, D cannot exceed rk, even with overlap. At least max(0,D−rk) label occurrences would have to change or be exempted. At r=30 and k=8 this is at least **22 occurrences** in Tier II. A zero lower bound does not establish a matching assignment.

|Number of roles r|Minimum k from support, I / II|First k above 0.5% in the independent-draw test, I / II|
|---:|---:|---:|
|30|8 / 9|16 / 24|
|15|16 / 18|32 / 49|
|10|24 / 27|48 / 75|
|7|35 / 38|69 / 108|

## A different question: independent draws

Fix any sequence of roles before drawing. For each role allow its own arbitrary probabilities on at most k spellings, unchanged across occurrences. Draw all labels independently. We maximize the probability of **at least d distinct spellings** over both the probabilities and the assignments of roles to slots; d is the lower limit in each tier. We do not require replicating the singleton and overlap statistics at the same time. This is a deliberately generous tail bound, not the probability of observing the full data.

For 30 roles, even the largest possible probability of reaching 239 distinct labels is **0.4922%** at k=15; at k=16 it reaches 2.9767%. For 262 distinct labels, the transition is from **0.3667%** at k=23 to 0.9759% at k=24. The 0.5% cutoff is an exploratory benchmark. These are not historical probabilities. Deliberate avoidance of repeat words, extra descriptive material and position-dependent writing all lie outside this test.

### Why the maximum is exact

1. Give roles disjoint spelling sets. Renaming a shared spelling differently in each role can only increase the distinct count.
2. Within one role, condition on which draws fall into two spellings and on all other draws. For m positive draws into this pair and a relative first probability x, both occur with probability 1−x^m−(1−x)^m. This is maximized at 1/2. Averaging the largest and smallest probabilities repeatedly converges to uniform, and all the finite probabilities are continuous. Zero probabilities are allowed initially.
3. The maximizing role sizes differ by at most one. To prove this, let p_n(j) be the chance of j occupied spellings after n uniform draws. Its transition from i stays at i with probability i/k and moves to i+1 otherwise. Every ordered two-row, two-column minor of this transition is nonnegative: a strictly crossed pair of moves is impossible. The rows p_0 and p_(u−v) in that order also have nonnegative minors for u≥v. Apply the same transition v times. Expanding each minor of the product as a sum over ordered pairs of intermediate states preserves nonnegativity. Thus p_u(j)p_v(i) ≥ p_u(i)p_v(j) for j>i.
4. Take loads a≥b+2. Compare adding a final draw to either role after a−1 and b draws respectively. If current distinct counts are X and Y, adding to the smaller load gives an advantage (X−Y)/k in the chance of increasing the total. For any target, only the case one short matters. At a fixed X+Y, pair (j,i) with (i,j); the inequality above makes the mean advantage nonnegative. Other roles are unchanged. Iterate to balance the loads.
5. Count ordered draws by the same transition with integer multipliers i and k−i, convolve over roles and divide by k^299. A larger allowed k includes every smaller model, so the maximum is nondecreasing. Locate the cutoff with integer comparisons of 200 times the numerator against the denominator.

## Offline verification

Keep the sibling C202 directory. In this directory, modern Node:

    node check.cjs --toys
    node check.cjs --full

Both paths were checked in V8 with in-memory files. The toy tests include 357 load vectors, 39,095 ordered arrays, 1,428 comparisons of tail distributions with different weights or spellings shared across roles, and 6,600 minor checks. An independent calculation by inclusion-exclusion and packed integer polynomial products gave the same eight rows, including exact numerator and denominator digests.

One JSON line contains [summary, rows]. The summary is [N, zodiac singletons, d1, d2, upper D, upper other-list types for 233 and 234]. Rows are [r, d, minimum k, lower bounds on exemptions at k=1/2/4/8, last k with maximum tail ≤0.005, receipt there, receipt at next k]. Receipts contain the SHA-256 of the unreduced numerator and denominator separately (decimal ASCII with LF) and floor(10^12 times the fraction). Protocol digest f8d2da77d3f9e6e3ef1650ec4fcc91e9863f1d2b5844e3a51ca7a54a238b2464.
