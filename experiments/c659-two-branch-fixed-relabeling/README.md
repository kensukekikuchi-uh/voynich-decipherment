# C659–C665: from exact-copy counts to a testable fixed replacement model

The only empirical input is C605's published count of eligible gap-2 lower positions and their exact left-ordinal/right-ordinal matches. It concerns edited token ordinals, not original physical margins. Here ask a narrower new question: could every eligible lower word be produced from one of its two already admitted upper candidates by a single order-preserving, injective character map shared over a fixed scope? Existing exact-copy failures do not decide that question. The original candidate words and positions are not reopened.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c605-ordinal-exact-copy-ceiling/expected.jsonl ../c605-ordinal-exact-copy-ceiling/replay.cjs | diff - expected.jsonl
```

## C659: two anonymous tables with identical margins, but opposite simultaneous outcomes

Use abstract comparison triples (left source, right source, lower target), not a reproduction of manuscript rows or their geometry. Exact-left or exact-right rows are filled to reproduce each of the six archived count triples. In a nonmatching block, two rows have alternatives sharing start symbol a and targets sharing start symbol x; two have alternatives sharing start symbol d and targets sharing start symbol z. Because the candidates and target are single clean two-letter artificial strings, a single injective map with a→x and d→z and the corresponding second-symbol bindings can cover all rows in the first fixture. Joint satisfiability is checked by 2-SAT.

In the second fixture, exchange the targets of one a-row and one d-row. Every marginal list of word values in the three columns is unchanged; all candidates remain compatible with their target in length and in order-sensitive repeated-position shape locally. The exact left/right match counts also remain unchanged because these swapped targets were and remain in the nonmatching group. But now two rows each force the underlying symbol a to map to a different target symbol whichever side is chosen. No simultaneous fixed map exists. Thus exact rates, per-column vocabulary counts and local shape eligibility alone cannot decide the joint map question in the abstract triple model. This does not establish that either fixture can arise from the full historical line construction.

## C660: a simultaneous test with two registered alternatives per row

Use one Boolean choice per row and one Boolean binding claim for each proposed directed character pair. Reject a branch if it has the wrong length or if repeated characters would force contradictory or non-injective bindings internally. Choosing a branch imposes every binding in its partial map. For every pair of binding claims sharing one source and disagreeing on target, or sharing one target and disagreeing on source, add a clause prohibiting both claims. All implications and prohibitions are two-literal constraints. The resulting 2-SAT formula is satisfiable exactly when there is a selection whose partial maps have a single injective union. A satisfiable binding assignment also yields a possible mapping on the observed symbols, not a mandatory mapping for symbols the data did not constrain.

The result is only for two alternatives in a fixed analytic scope. Switching between six upper choices (three numeric gaps times two sides), permitting segmentation edits, allowing per-row keys, or imposing separate domain knowledge uses a different model. In the 800 small synthetic fixtures, the algorithm agrees with explicit enumeration of all 24 possible injections from a three-symbol alphabet into four target symbols, including satisfiable, unsatisfiable and empty-query cases. That is a check of the algorithm, not an experiment on the manuscript.

## C661–C662: a usable future measurement, not a recovered text

If eligible data later become available through an allowed route, fix the unit, positions, gap, normalization, alphabet and shared-key scope before testing. For the same target denominator, report exact left/right results, length eligibility and ordered shape compatibility, and separately the joint verdict (feasible, incompatible, or unassessed). Multiple feasible local choices cannot be treated as a global pass. Fitting an arbitrary key to an entire test block is not a held-out prediction: any predictive evaluation must freeze a trained map and choice rule first and keep unsupported symbols/positions separate. A contradiction would apply to the specified model only; feasibility alone would not establish copying, a physical ordering, the underlying language, or any word meaning. No actual fixed map or manuscript result is available.

## C663: restrict a one-row deletion diagnostic using a contradiction proof

For a 2-SAT contradiction, find a literal whose implication-graph component also contains its negation. Take a path in each direction, and label the clauses on those paths by any registered comparison row they depend on. The global injection-conflict clauses are held fixed. The two paths imply a contradiction even if every other row is absent. Hence there is no need to recheck any single-row omission **outside** this particular proof when asking whether omitting one entire registered comparison makes the model feasible. Omissions inside the proof are only candidates and must be tested; they can still leave another proof unchanged.

To retain the same meaning after an omission, keep all binding atoms and their global conflict clauses from the original model, and remove only the selected row's unit/implication clauses. Unused binding atoms can be false. The reduced formula has the same semantics as recomputing the comparison over the remaining registered rows, without choosing new arms. For efficient proof extraction one can find a conflicting strongly connected component and trace two paths in it; the replay uses a separate direct implication-path checker for its small synthetic tables.

## C664–C665: multiple contradiction proofs give a lower bound, not a diagnosed error

If there are k contradiction proofs whose sets of row dependencies are disjoint, any restoring row-omission set must meet every proof and therefore omit at least k rows. Global clauses can be shared without weakening this bound since they do not depend on any row. Repeatedly finding a proof after discarding all rows in a previous proof gives such a packing, though not necessarily the largest packing or the true minimum repair.

On all 403 originally incompatible tables among the 800 synthetic tables, the proof-supported one-row procedure agrees with direct enumeration of all one-row omissions and all explicit maps: 97 admitted a map after some one-row omission and 306 did not. The disjoint-proof lower bounds were cross-checked by examining all 36,876 synthetic deletion subsets below the corresponding bounds; none restores a fit. These are artificial implementation checks, not rates of errors in the old file.

An omitted row is not a changed word or glyph. This sensitivity does not show that one character could recover the missing row, that the row was inaccurate, or that the remaining assignments are unique. Choosing different candidate branches or changing admissible gaps/segmentation changes the model and its proof. No actual map, infeasibility certificate, omitted row or reading of the old manuscript has been determined.
