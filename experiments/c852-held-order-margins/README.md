# C852/C853/C856/C857: distinguish manuscript reference failure, known table recovery, and comparative scores

These are separate checks. C852 concerns exact label recurrence in already admitted text, C853 the old C34-J/C fixed readback, and C856/C857 conditional finite-table bounds based on the control sizes. They do not establish a manuscript reading or a shared direction for the two known control samples. No image, raw transcription, actual query string, or position-level match is copied or acquired.

## C852: a proposed common name need not be decided from a literal miss

Fix a row cohort, candidate-generation rule, text scope, normalization, and eligible query pairs independently of outcomes. Suppose the narrow proposal is that an independently adjudicated common referent necessarily causes the same form to be present literally in the admitted target body. Let a be the number independently judged to have that common referent, h the observed number of exact recurrences in the fixed group, and b an upper bound on the number of pairs whose actual complete recurrence could have been missed. At most h of the a confirmed pairs can be observed positive, and at most b other confirmed pairs can be falsely negative. Thus at least max(0,a−h−b) confirmed pairs violate this particular proposal; actual pair IDs are unnecessary for this lower bound. Given only these margins and no additional cross-coupling constraints, the bound is attained by placing min(a,h) true cases on observed recurrences and treating as many of the other true cases as allowed as missed positives. This is a mathematical completion, not an assignment of actual identities.

C246's two figure labels, compared against the same proposed body within each edition, have h=0/2 for all three editors. The threshold would be a≥b+1 within one fixed edition and scope. A separate older reported herbal comparison with h=1/22 would require a≥b+2; this is a scenario based on a reported count, not a new audit of that corpus. Do not pool the comparisons or treat the three editors as six independent referent checks. The same unreadable or accidentally omitted part of the predeclared body scope can affect more than one query pair, so b is a bound on affected pairs, not a count of holes. Material outside that predeclared scope is not a missed recurrence for this test. Neither a nor b is established for either case, and even a contradiction would concern mandatory literal recurrence, not whether synonyms, related plants, or other substantive connections exist.

## C853: the old known Czech control ranked directions, not a manuscript meaning

The C34-J/C README at fixed private archive commit `efeb66a2bd4d5fb6430227bf5bf2145866645766` was reviewed separately. For J's known Czech source, the target is the first two normalized words of the pre-withholding edited table-of-contents entry, both correct; the two editions share their editor. The other edition's initial 285 entries are partitioned into 25-entry blocks, odd for fitting and even for testing. The corresponding manuscript attempt uses odd/even leaves. The holdout checks first appearances of pairs not seen in training, transferring all optima without filling unknown symbols or reusing used positions. C is a separate follow-up fixed after J and gives an all-data bound, not an additional unseen test.

The two known control directions score 18–20 out of 37 and 12–17 out of 47. The first therefore has a higher overall observed rate for any choice of its score and the other direction's score in these reported ranges: the difference falls between 217/1739 and 496/1739, about 12.48 to 28.52 percentage points. This is a cross-marginal deterministic comparison of two different cohorts. It is not a matched comparison, a test of causal direction, an average over optimal tables or a probability of the old hypotheses.

In the manuscript side of J, the old record indicates zero retained pairs that occur in the chosen table even without order, across all optimal tables in 36 settings. That is a reference-membership failure under the specified method, not a known semantic miss, nor a count of candidates that a method could generate. Its semantic answer field is unknown, represented as −1 in the original documentation. C853 does not use original words, compare images or rerun the old archived scripts.

## C856: a marginal rate advantage need not generalize to comparable items

Hypothetically link k independently comparable query units from the two direction cohorts, 0≤k≤37, prior to looking at correctness. Assume no additional constraints on which score states coincide. With only the available totals, the number of first-direction successes on that k-subset is between max(0,k−19) and min(k,20). For the second it is between max(0,k−35) and min(k,17). Their difference has the two cross-extrema of these intervals, achievable by placing successes in the shared portion or outside it as permitted by each total. A tie remains possible at k=36, and the nominally lower-scoring direction can lead on some proper subsets with k≤35 (and k≥1). Only if all 37 first-direction units are comparably linked must its success count be higher, by 1–18. No such linking key or actual overlap count is claimed.

## C857: a report over optimal tables is not a stable item answer

Within either direction, **if each optimal table is scored on the identical query IDs with the same treatment of abstentions**, consider one table at the minimum score and one at the maximum. The shared correct set of the first direction's two tables can have 1–18 items, and the set of differing correctness states 2–36 in even steps. For the second direction those ranges are 0–12 and 5–29 in odd steps. These follow by intersecting two subsets of the fixed n items, with sizes equal to the two marginal correct counts. They do not count differing strings when both predictions are wrong or unresolved. Even for the first direction, another optimal table can eliminate all common successes in a margin-compatible three-table construction. The two extrema therefore do not establish a single independently verified answer that every optimal table gives. Fixed common IDs across tables, actual agreement, number of optima and item addresses are not verified by the metadata relay.

## Replay

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c243-herbal-label-anchors/expected.jsonl > observed.jsonl
cmp observed.jsonl expected.jsonl
```

This checks a fixed prior aggregate for the C246 margins and uses the frozen anonymous C34 numbers above. It examines every feasible integer margin in the two small recurrence scenarios and in C856; the conditional C857 interval is analytic. The old source, methods and tables are not executed. Synthetic finite tables do not supply missing plant identities, item correspondence or semantic truth.
