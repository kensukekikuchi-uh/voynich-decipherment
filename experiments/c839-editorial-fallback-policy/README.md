# C839–C841: a first-nonempty rule on archived f75r editorial position searches

Use only C341/C342 anonymous counts and the archived wrapper read statically. The source query is the first admitted ordinary-word window at a numbered historical row. All eligible windows in a comparison version are searched, but candidate **row numbers**, not windows, are the returned items. We score whether the same numbered row is returned. This is editorial localization across two representations of one page, not a reference for a true word or its original position. Except where stated, restrict to queries whose target row is eligible under the older protocol.

## C839: two words, with separate measures of set inclusion and a useful unique answer

The literal rule L tests exact token sequences. The E rule tests ordered word bags under an injective character remapping within the compared window. On the same query and target windows, L is included in E by the identity map. Consider the fixed two-stage policy “return L if nonempty; use E only when L was empty.” The table summarizes the possible outcomes from the anonymous margins on each exposed 44-query population:

| Direction | Same-number candidate under the two-stage policy | Same number only, two-stage policy | Same number only, always E | Wrong candidate row incidences, two-stage policy | Wrong row incidences, always E |
|---|---:|---:|---:|---:|---:|
| H to V | 39–40 | 36–37 | 21 | 7–24 | 39 |
| V to H | 30–31 | 28–29 | 18 | 10–22 | 32 |

Always E returns one more same-number hit than literal L in each direction, so the staged policy can forgo at most one same-number hit. At least 15 or 10 previously unique correct L queries acquire a wrong alternative under full E. The staged policy avoids those additions. It preserves at least 15 or 10 more unique same-number returns than always E, but adding a true row to an originally wrong-only set can be useful if the candidate-answer procedure uses other evidence. No overall preferred policy or error correction is implied by the count of extra candidates.

The reverse direction has one additional original query with no eligible same-number target. In the old full 45-query count that query was empty under L and returns exactly one wrong row under E; it would add one such incidence to the staged summary. It is not scored as independent evidence against a same-location correspondence.

## C840: the unique extra same-number candidate leaves three anonymous branches

In either direction there is exactly one query that gains the same-number row under E. If L already contained only wrong rows, the gained truth must enter as an ambiguous result; the staged rule never reaches it. If L was empty, the result can be either uniquely correct or correct with rivals, all admitted by the staged procedure. The previously unique true L sets that have acquired rivals under E number the increase in E's ambiguous-true count, minus one if the new true result itself was ambiguous. These old nonempty queries account for a matching minimum number of wrong candidates that the staged rule avoids.

For exposed H to V, the three branches have staged wrong-row incidence ranges 8–24, 7–23, and 8–24 in that order. For exposed V to H the ranges are 11–22, 10–21, and 11–22. The stage's uniquely correct count rises by one only in the middle branch. The endpoint and intermediate wrong-row counts are feasible in the anonymous nested-row-set model tested by the replay. This does not reconstruct which queries realize the branches or their true physical locations. A reduced number of false candidate rows also does **not** imply fewer wrong-only queries. Compared with always E, the staged wrong-only count stays the same or rises by one, when it suppresses the newly available true row of a previously wrong-only query.

The scenario differs from the known-Latin planted-error comparison in C837, where stopping at the first nonempty baseline drastically reduced gold-set recovery. Neither environment calibrates manuscript semantics. This is also different from the earlier policy of trying longer versus shorter windows: the window size is fixed within each comparison here.

## C841: with this archived four-word cohort, waiting to try E1 does not change any returned row set

C342's E1 permits one letter substitution under the same window-level remapping, with the literal rule necessarily included. On the 22 exposed four-word queries in each direction, every nonempty L is a singleton correct numbered row (18 H to V, 16 V to H). E1 returns no wrong row for any of these queries. It therefore returns exactly the same set on every nonempty L query. For each empty L query, run E1 as a fallback and keep its output. The staged procedure returns **exactly the same candidate row set for every query** as always using E1 on these exposed cohorts. It only needs E1 at four of 22 and six of 22 queries respectively; three and two of those fallbacks recover a row. The remaining one and four fallbacks do not return a row. This is a count of calls in the conditional procedure, not a speed measurement, a result at unexposed positions, or a guarantee that the set of candidate windows within a matching row is unchanged.

## Replay

```bash
sha256sum -c SHA256SUMS
node replay.cjs ../c341-real-record-boundary-transfer/expected.jsonl ../c341-real-record-boundary-transfer/replay.cjs | diff - expected.jsonl
```

The two previous files are hash-checked; the earlier replay is not executed with source inputs. The documented signature and window-selection rules were reviewed statically. The replay verifies the anonymous set-margin feasibility and exact fallback counts with in-memory file, hash and output adapters. No real row strings, letter assignments, or externally adjudicated meanings are produced. Independently reproducible manuscript readings: zero.
