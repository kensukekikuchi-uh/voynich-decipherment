# C633–C635: several false location hits under a fixed random assignment

This is another inference from the C248 anonymous Macer chapter-retrieval table. The fixed control has 77 indexed known chapters. A wrong match is an accepted match at a different chapter index, not proof that the corresponding plant is unmentioned elsewhere. A single evaluation draws an assignment uniformly from the fixed-point-free permutations of those indices. We do not read the edition or produce sample match positions.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c247-known-herb-names/expected.jsonl ../c247-known-herb-names/replay.cjs | diff - expected.jsonl
```

## C633: probability bounds for at least k false location hits

At least k hits in one assignment implies some k wrong accepted edges were jointly taken. They must have distinct query and target indices. Ignoring the target collision restriction only increases the number of candidate edge sets. Given row degrees d, the number of k-edge subsets with distinct query rows is the elementary symmetric sum of degree products. From the margins we know M edges across w occupied rows. The symmetric sum is maximized by balancing those degrees: with all other rows fixed, the terms in two chosen degrees depend on their fixed sum and on their product multiplied by a nonnegative coefficient. Moving a unit from the larger to the smaller cannot lower that product until the two differ by at most one.

A compatible k-edge set removes k query rows and k target columns. In the remaining (77−k) indices on each side, at least max(0,77−2k) forbidden diagonal positions remain. Its joint selection probability is therefore at most the exact inclusion–exclusion count with that many forbidden cells divided by the number of all original derangements. Multiplying by the balanced edge-set count and using a union bound gives the following rounded-up ceilings for a single artificial assignment; the events are not assumed independent:

| Hits in the same assignment | Exact | Ending-relaxed |
| --- | ---: | ---: |
| At least 2 | 2.597% | 21.109% |
| At least 3 | 0.175% | 4.399% |
| At least 4 | 0.00804% | 0.669% |

The replay returns full integer arithmetic with outward-rounded parts-per-billion probabilities. The bounds are not the unknown true tail values.

## C634: multiple prespecified evaluations need a higher threshold

If L evaluations are specified in advance and each has the same per-evaluation marginal null bound, a family-level false-hit upper bound is at most L times the single-event bound, whether or not the experiments are independent. The lowest threshold these calculations can certify for a family probability of less than 1% is:

| Prespecified evaluations in the family | Exact | Ending-relaxed |
| --- | ---: | ---: |
| 1 | 3 hits | 4 hits |
| 10 | 4 hits | 5 hits |
| 100 | 4 hits | 6 hits |

This is a calibration conditional on this deliberately wrong indexing mechanism and the pinned Latin archive. It does not validate a few manuscript matches obtained by changing the eligible label definition, choosing a favorable dictionary, or browsing multiple unmatched pages.

## C635: a search that chooses the best assignment is not one random draw

The previous C599 result guarantees that **some** entirely wrong assignment has at least two hits for either rule, even before knowing the detailed accepted pair locations. Therefore a small probability for two hits on one random exact-rule assignment is not a p-value for an analyst who can search all possible wrong assignments and report the best. These are different selection procedures. No actual historical permutation, linguistic semantics, or manuscript reading is inferred.
