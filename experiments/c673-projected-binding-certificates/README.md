# C673–C677: contradiction proofs with no row-selection variables

This extends the synthetic two-branch fixed-relabeling method of C659–C665. The candidate geometry, alphabet and one shared order-preserving injective map are fixed before checking the model. The old result/method are pinned. No original candidate words or observed binding are read, so there is no manuscript satisfiability verdict.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c659-two-branch-fixed-relabeling/expected.jsonl ../c659-two-branch-fixed-relabeling/replay.cjs | diff - expected.jsonl
```

## C673: eliminate the selection variable for a single two-alternative row

A locally valid branch specifies a conjunction of directed binding variables. Suppose the two allowable choices give binding sets L and R. Requiring one branch is equivalent to imposing every pair clause (l OR r) with l belonging to L and r belonging to R. If neither entire choice holds, then each contains one false binding and the pair of those bindings falsifies a clause; if a whole choice holds, every clause is true. A single allowable branch gives positive unit clauses. No allowable branch is an immediate local contradiction. If an admissible branch were the empty conjunction, it would be true and contribute no clauses; the ordinary nonempty word rule normally avoids that case.

Keep the negative two-binding clauses for global conflicts (same input symbol and different output, or different inputs and the same output). The resulting 2-CNF requires no per-row selector variable. Each top-level formula pertains to at most two possible words per slot; projecting three or more choices generally produces longer clauses.

## C674: a row-support bound depends on the number of binding atoms

Let M be the number of distinct binding atoms required to express the valid arms. In the projected implication graph, only positive clauses from rows give arcs from negative literals to positive literals. Only global negative clauses give the other direction. Thus arcs alternate signs along any path.

In a nonlocal contradiction, there are implication paths from some positive binding literal to its negation and back. Choose simple paths; neither uses more than 2M−1 arcs. The positive-to-negative path uses at most M−1 row-derived arcs, and the reverse uses at most M. By retaining one originating row per row-derived arc and all globally fixed exclusivity clauses, the same contradiction survives on a subset of at most **2M−1** rows. This is an existence bound, not an exact minimum proof size. A locally infeasible row is already a certificate by itself and does not need M to be positive. The result applies to the registered row constraints, not deleting a physical line that also changes other candidate positions.

## C675–C677: compression trade-offs and what was checked

Row selector variables give a number of row-derived implication clauses linear in the number of required bindings in the two arms. Projection can require their product, but the variable count and the theorem above no longer depend directly on the number of rows. If a projected clause is shared by several row origins, retain at least one valid origin for a proof; when testing row omission, the clause remains present if any of its origins remains. No binding label or row address needs to be published to report the size of an independently checked proof.

For 1,536 synthetic tables, the projection agrees with an exhaustive explicit injection check. Among the 514 incompatible synthetic tables, 88 have no local empty-option row, and their extracted subsets all independently fail the exhaustive compatibility check. The largest of those synthetic subsets uses four rows; this is not a bound for the real problem.

If both registered character alphabets have at most 26 symbols, then M≤676 and any nonlocal contradiction in this projected model would have some row subset of size at most 1,351 (and of course no more than the number of eligible rows). That upper bound is not claimed sharp. It does not show the actual binding count, prove an incompatibility in any manuscript stratum, or justify calling an implicated glyph incorrect. No source reading, proposed map, manuscript proof subset or plaintext was found.
