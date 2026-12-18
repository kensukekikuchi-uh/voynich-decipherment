# C458–C460: long-distance repeat opportunities and missing-window sensitivity
The known comparison's one-word variants can require spans of at least **100 normalized words**, even in chapters long enough to test shorter contiguous groups. None of the screened f75r branches could expose two windows **within one recorded fragment** at that distance. For the published known exact repeat's 39-start separation, the f75r padding H branch is also too short within a single recorded fragment even allowing unreadable intervening cells. These are opportunity comparisons, not a proof that f75r lacks recurrences, and not a decipherment.

Run `sha256sum -c SHA256SUMS` and `node replay.cjs ../c404-four-word-recurrence/expected.jsonl | diff - expected.jsonl`. The replay reads only the byte-pinned previously audited C404/C406/C407 aggregate. It does not read the historical file or Latin edition and emits no word, chapter identity, fitted mapping or actual location.

## Longer variants in the known Latin comparator (C458)
A normalized chapter with n possible starts and at least one eligible nonoverlapping one-word-difference pair has a shortest start gap d. A group of K consecutive starts is positive somewhere in that chapter precisely when n≥K and d<K. A window-start interval of length d+1 fits inside a K-start group whenever the whole chapter is long enough; its absolute position does not matter.

The reference has 12 chapters with at least one such pair (C406). At K=61, 80, 96, 115, the counts of chapters with any positive K-start group are 7, 8, 8, 10 (C407). Among the ten widest positive chapters, the count not positive at each tested smaller width is bounded by the two marginals and the common universe of 12. These chapters necessarily also have enough starts for the smaller width, so their smaller-width non-detection is due to gap, not chapter length.

| Smaller K | Widest-positive chapters negative at K | Shortest gap in those chapters | Shortest span in normalized words |
| ---: | ---: | ---: | ---: |
| 61 | 3–5 | 61–114 | 65–118 |
| 80 | 2–4 | 80–114 | 84–118 |
| 96 | 2–4 | 96–114 | 100–118 |

Each chapter's pattern of ones across widths is contiguous, possibly empty, since smaller widths can miss its gap and larger widths can exceed its length. An exact enumeration of the abstract four-column presence marginals over 12 chapters gives 20 distinct frequency profiles of the 11 possible interval patterns including the empty pattern. Both endpoints in each count bound are attainable at this abstraction, not necessarily jointly with all other prior aggregate statistics or real word geometry.

## How many variants might be missing in the checked manuscript slots? (C459)
In each C404 arm the E admitted four-word starts have distinct literal types (zero exact matches across all eligible pairs). They contain e observed pairs differing in exactly one word slot (e = 0,0,0,1). Let U be the count of unscored starts. For any unscored type, group its observed Hamming-one neighbors by which of the four slots differs. If a group has k elements, it contributes choose(k,2) of the observed one-word-difference pairs. Since k≤1+choose(k,2), one unscored type has at most 4+e observed neighbors. Hence a ceiling on all variant position pairs is e+(4+e)U+choose(U,2).

This can be sharpened because large counts of unknown-to-unknown variants constrain the arrangement of cross pairs. Suppose d of the choose(U,2) unknown pairs are not one-word variants; this includes equal types. Remove one endpoint of every such pair, obtaining at least U−d mutually adjacent unknown types. Another lower bound follows by putting the unknown vertices in a uniformly chosen order and keeping each vertex if it precedes all its neighbors in the nonvariant graph. The kept set is independent in that graph, with expected size equal to the sum of 1/(degree+1), at least U²/(U+2d) by Cauchy–Schwarz. Thus a clique at least as large as the maximum of U−d and the ceiling of that ratio exists in the variant graph. The degrees in the nonvariant graph are integers summing to 2d. If q=floor(2d/U), r=2d−qU, discrete convexity of 1/(degree+1) gives the additional expectation lower bound (U−r)/(q+1)+r/(q+2), by balancing all degrees as nearly equal as possible. The replay takes the maximum of the three integer clique lower bounds.

Any such clique of size c≥2 varies in just one word slot, because a type adjacent to both ends of a Hamming-one pair must agree on their three shared slots. At most L=1+e observed types lie in this same one-slot family; any observed type outside that family has at most one clique neighbor. So the total cross-pair ceiling is min((4+e)U, E+(c−1)L+(4+e)(U−c)). Add e and choose(U,2)−d for the other pairs and maximize the ceiling over the possible d values. A clique of size below two gives only the initial cross-pair ceiling.

| f75r arm | U unscored | Basic ceiling for variant pairs | Sharpened ceiling |
| --- | ---: | ---: | ---: |
| Strict H | 60 | 2,010 | 1,950 |
| Strict V | 64 | 2,272 | 2,223 |
| Padding H | 25 | 400 | 400 |
| Padding V | 29 | 552 | 552 |

These are upper bounds on counts under arbitrary missing type assignments, not frequency estimates or counts known to be physically attainable. They ignore any surviving parts of the unscored words, overlapping-window consistency, and writing constraints. The two editorial witnesses are not pooled.

## Even an unreadable middle cannot make a fragment arbitrarily long (C460)
If two admitted windows in one recorded f75r fragment have start separation d, all d+1 candidate start slots between them, inclusive, were counted as slot opportunities in C404. C453 bounds the total admitted starts in a single such fragment, and at most all U unscored starts in a branch can be inside it. This gives d ≤ admitted-fragment ceiling + U − 1. The four branch ceilings are 67/72/34/41 for strict H/V and padding H/V, respectively.

Thus the known comparator's exact pair with separation 39 cannot be represented as a same-fragment opportunity in the padding H branch even if the intervening part is not entirely readable. A separation of at least 96, as found in the late-positive known comparator chapters of C458, is outside the same-fragment opportunity in every tested f75r branch. This is only a comparison of normalized start indices or editorial slot indices. It does not determine physical separation, rule out pairs across fragments or record numbers, or show that otherwise allowed comparison distances actually occur. No genuine word meaning is established.
