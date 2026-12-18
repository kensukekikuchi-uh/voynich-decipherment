# C842–C843: what a staged lookup preserves, and what it would still need

Use the same old two-word, 44-exposed-row comparison in each direction at f75r as C839/C840, and the same rule for an original singleton as C702. An answer is a candidate editorial row number, not a known physical coordinate or reading. No original source, candidate address, or label is reopened. The earlier C705 long-to-short strategy uses reservation by row. This check instead stages two matching rules on the same window size and never recomputes degrees after taking a reciprocal subset.

## C842: two anonymous fields are enough to finish the directed-stage counts, if they ever become available

On each direction's fixed 44-query cohort, L is included in E. The proposed policy returns L if nonempty, and otherwise returns E. Exactly one additional query gains a same-number row when using E rather than L throughout. To determine the directed staged results from the existing margins, it suffices to record:

1. Whether the one extra true hit came from an L wrong-only set, an empty L becoming a unique true E, or an empty L becoming an ambiguous true E.
2. The total number of wrong E row incidences over all queries with empty L.

Indeed, start with the nonempty L outcome counts and insert the E outcomes on the L-empty subset. For a transition coming from previously wrong-only L, the staged wrong-only count is E's wrong-only count plus one; otherwise it equals E's wrong-only count. The number of empty sets is that in E. The unique and ambiguous true counts start with the two L totals and gain a query only in the corresponding branch with empty L. The staged false-row incidence count is L's total plus field 2. No list of row IDs or actual candidate sets is needed to compute those directed summaries. This is sufficiency, not an information-theoretic claim of smallest possible disclosure. The two fields have not been obtained, and the procedure does not justify recovering stopped inputs. In the earlier C837 known-text early-stop control, the directed staged outcome categories were already known, leaving only the position-level equivalent of field 2.

The two fields do not determine **reciprocal** counts for the two directions. If reciprocal evaluation were the sole goal, the actual counts of both originally singleton same-number and off-number reciprocal pairs could instead be emitted without sharing any pair IDs, after freezing the two directional rule sets and endpoints. Those counts are also unavailable here.

## C843: the staged procedure preserves both families of original singletons, correct or not

For any query, if L had one candidate, the stage retains L. If E had one candidate, L is either empty or that same singleton by inclusion. The stage therefore also retains every E singleton. With degrees measured in the original directional lists, the stage's reciprocal singleton pairs include the union of the literal and all-E reciprocal singleton pairs, both same-number and off-number. So this policy does not decrease the number of off-number reciprocal singletons relative to either baseline, even though it can reduce the total number of wrong row candidates. The actual number of additional off-number pairs is unknown.

Let alpha-H and alpha-V be the binary indicators that the one newly gained true E result in each direction was both uniquely true and previously L-empty. The respective directed true-singleton counts are 36+alpha-H and 28+alpha-V over the common 44. Their possible intersection has lower bound 20+alpha-H+alpha-V and upper bound 28+alpha-V. In contrast the C702 always-E upper bound is 18, so the bounds force at least two more same-number reciprocal singletons for the stage than all-E, even before any uniquely true promotions. If L's true reciprocal count were known as T, the gain over L is at least max(0,20+alpha-H+alpha-V-T) and at most min(alpha-H+alpha-V,28+alpha-V-T). The replay confirms these anonymous true-singleton intersection endpoints; no actual pair identities follow.

An off-number reciprocal singleton needs one wrong-only original query at each endpoint. The H-to-V stage has at most three wrong-only queries, depending on whether the old wrong-only query is the new E truth branch (then it stays wrong under L-first). Thus at most three off-number reciprocal singletons can coexist with the at-least-20 same-number ones. The resulting lower bound 20/23 is a **same-number row-reference** fraction, not a semantic-read precision. There might be no wrong reciprocal pair at all, or it might increase compared with always E. Neither actual number nor the original manuscript characters is verified.

## Replay

```bash
sha256sum -c SHA256SUMS
node replay.cjs ../c839-editorial-fallback-policy/expected.jsonl ../c701-reciprocal-rows-and-shared-budget/expected.jsonl | diff - expected.jsonl
```

The wrapper pins the already-reviewed anonymous outputs and verifies the directional branch envelopes and abstract true-singleton intersections. It was tested with in-memory file, hash and output adapters. No old source-dependent code is executed. No original candidate strings, address, exact held reference word, or semantic reading is recovered. Independently verified manuscript readings: zero.
