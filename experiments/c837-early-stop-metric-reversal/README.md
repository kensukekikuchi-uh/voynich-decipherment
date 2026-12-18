# C837–C838: early stopping on a plausible candidate set can make an exact-answer system worse

This audit uses the earlier anonymous C339/C340 fixed known-Latin edition and its artificially shifted two-word queries. The experiment has an independently specified true *location* for each of 77 queries, one of 13,824 eligible positions per query. It is not a manuscript reading, a new Latin reparse, or a new planted error. The repair method S includes the unmodified shifted comparison N and permits undoing the synthetic displacement. Gold-set inclusion for S is therefore guaranteed by construction.

## C837: stop on the first nonempty candidate set

In the old output N returns wrong-only locations for 62 queries and no candidate for 15. S contains the gold in all 77 query sets, uniquely in six. The algorithm proposed for this calibration is: if N returns anything, keep its set and stop; otherwise use S. It returns a set containing the true location in exactly 15 of 77 cases, not 77. The six uniquely correct final sets are unaffected, since a query with any N candidate cannot have a singleton S consisting of the true answer: N never contains that answer and S contains all N candidates.

The staged algorithm keeps all 850 N false location pairs. Of the 15 N-empty queries, the six S-singletons contribute no false location, while the other nine contribute at least nine, so total false pairs are at least 859. A stronger upper bound uses the separate chapter margins without interpreting chapter overlap as truth. On those 15 N-empty queries, only the nine multi-candidate queries can contain a wrong chapter, and each has at most 76 wrong chapters. Across all queries S has 2,100 wrong query-chapter incidences, so at least 1,416 come from the N-nonempty group. N has 695 wrong query-chapter incidences, all in that group. Since N is nested inside S for each query, at least 721 of the S wrong incidences on that group are additional. Every additional wrong chapter necessarily contains at least one additional false location for its query. Those additions are all omitted when stopping at N. Thus the staged policy has at most 3,835 minus 721 = 3,114 false location pairs. Both endpoints can be attained in anonymous tables retaining the stated position and chapter margins and the nesting, without imposing the unavailable chapter-by-chapter candidate-location lists or capacities. The actual false sets have not been recovered.

In 1,064,448 binary query-location decisions, the staged method misses 62 golds and therefore has between 921 and 3,176 mistakes including its false candidates. The all-S method has 3,835 mistakes because it misses none of the golds but retains more false candidates. Thus **binary pair accuracy necessarily improves** by at least 659/1,064,448 when using the stage rule, even as exact gold-location inclusion drops by 62/77. The paired rate and the query recovery rate rank the same change in opposite directions. Nothing here treats one query's candidate set as a verified reading.

## C838: emitting a result as soon as the first set is a singleton

As a different policy, emit a location immediately if N has one candidate; otherwise test S and emit only if S has one candidate. This gives the same six correct emitted locations as using only S and abstaining whenever its set is not a singleton. Any N singleton is wrong. Their count k is not in the old aggregate, but k<=53: a singleton can give only one wrong query-chapter incidence, and each of the other 62-k nonempty N sets can give at most 76. The observed total is 695, so 695 <= k+76(62-k). This gives an anonymous bound 0<=k<=53, not an actual singleton count. Every integer in that interval has an anonymous table consistent with these margins. For both extreme stage bounds in C837 the replay independently constructs all 54 cases without inferring real candidate positions.

The early-emission rule thus can have precision as low as 6/59 under this bound, and never improves correct-singleton coverage for this specific gold-preserving repair. The more conservative rule emits only six target locations and they are all correct in the planted experiment. Those are properties of the fixed conditional control: when an early method does not actually preserve the gold, a singleton is not evidence of being right. A different corruption, language, source, or search rule may behave differently. We have no validation labels for the original manuscript.

## Replay

```bash
sha256sum -c SHA256SUMS
node replay.cjs ../c339-known-text-boundary-calibration/expected.jsonl ../c339-known-text-boundary-calibration/replay.cjs | diff - expected.jsonl
```

The previous replay is SHA-256 checked as static evidence for the candidate semantics and preserved nesting. It is not executed; its Latin input is not acquired or read. The new wrapper ran with in-memory file/hash/stdout adapters. Independently verified manuscript readings: zero.
