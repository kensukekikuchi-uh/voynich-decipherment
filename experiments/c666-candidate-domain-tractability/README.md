# C666–C672: why widening the candidate set changes the general decision problem

C659–C665 gave a two-alternative check for one injective character map with fixed word order. Here, an abstract computational distinction justifies treating a wider candidate set as a new test. In the following **general problem**, the finite alphabets can grow with the instance and candidate words are supplied directly. We do not claim that the fixed manuscript alphabet, actual upper/lower position geometry, or any particular Voynich instance is hard. The only prior input is the recorded two-branch method aggregate.

```sh
sha256sum -c SHA256SUMS
node replay.cjs ../c659-two-branch-fixed-relabeling/expected.jsonl ../c659-two-branch-fixed-relabeling/replay.cjs | diff - expected.jsonl
```

## C666: express an ordinary Boolean clause using exactly-one choices

For an ordinary three-literal clause (a or b or c), create independent fresh selectors p, q, r and slack bits t₁, t₂, t₃. Impose exactly-one(p,q,r) and exactly-one(p,not a,t₁), exactly-one(q,not b,t₂), exactly-one(r,not c,t₃). In binary arithmetic the first implication row says p+t₁=a, so it permits p=1 only if a=1 and a slack bit exists whenever p≤a. The other two work the same way. Thus the four new constraints can all be met exactly when the original clause is true. Each new exactly-one constraint contains three distinct Boolean variables. Each original clause adds six variables and four constraints.

## C667: map each exactly-one constraint into three candidate words

For every Boolean variable i, choose two distinct source symbols sᵢ⁰ and sᵢ¹ and a unique target symbol uᵢ. A variable row has target uᵢ and two one-symbol candidates. Its accepted candidate occupies uᵢ; injectivity prevents the other symbol from mapping there. Use reserve target symbols for unused symbols if a total permutation of equal-sized alphabets is required.

Each signed exactly-one constraint on distinct variables i, j, k has exactly three satisfying Boolean triples. Its row has target uᵢuⱼuₖ in that order and one source candidate for each satisfying triple, using the corresponding source variant for each variable in order. Each arm is locally a clean partial injection. A globally shared injection can satisfy the row only if it uses the same variable choices as the variable rows. Conversely every satisfying Boolean assignment extends to an injection fitting all those rows. Thus starting with N variables and M ordinary clauses yields N+10M rows of at most three candidates, with alphabet size polynomial in the input.

## C668–C669: what the distinction does and does not imply

A candidate injection can be checked against every supplied row in polynomial time. The reduction from ordinary 3-SAT therefore makes the general at-most-three-alternative model with growing alphabet NP-complete, even though each branch is locally valid. The at-most-two-alternative case with the same injectivity and fixed order assumptions reduces to 2-SAT as before. This is not a hardness or timing result for a fixed small alphabet or for candidates derived from actual manuscript geometry. In particular, studying each of several gaps separately can preserve the two-alternative architecture but does not answer the different hypothesis where a row may choose among all gaps together.

The replay checks 72 artificial Boolean formulas, including satisfiable and unsatisfiable examples, and compares evaluation of the expanded constraints with candidate-row coverage for 1,617,408 artificial truth assignments. It opens no manuscript words and returns no decipherment, physical orientation or historical key.

## C670: solve by branching only on rows with genuinely wider choice lists

After rejecting locally impossible candidate arms, coalesce arms that impose the same partial map. This preserves existence of a joint map, though not the number of different orientation choices. An empty resulting list already makes the model infeasible. A row with one or two remaining arms can stay in the exact two-clause solver. For each row with three or more, branch on its remaining choices, maintaining the union of any bindings already fixed. Discard a branch only if its union is not a partial injection or the remaining exact test rules it out. At each leaf use the ordinary two-alternative test after fixing the branch bindings; equivalently exclude each narrow arm that disagrees with a fixed binding.

If there are r wide rows of sizes K₁ through Kᵣ, this checks at most the product of their sizes in two-alternative leaves, at most 6ʳ under a six-alternative design. Per-leaf formula construction and its graph test add polynomial work. Finding a locally simplified short candidate list would therefore matter in practice; the actual r and sizes in the manuscript are not known, and the exponential bound is not a runtime promise. This method does not treat choosing among gaps per position as equivalent to independently trying a fixed gap across all positions.

## C671–C672: preserve the distinction between incompatibility and exhaustion of a budget

One successful branch establishes existence, not a unique map or a historical process. An incompatible verdict requires every branch to be eliminated by the defined constraints. The fixture solver has a limit on expanded search nodes in addition to the mathematical leaf bound. If it stops while a branch remains untested it reports unassessed, not incompatible. In 1,024 additional artificial candidate tables of one to six arms, this hybrid procedure agrees with exhaustive enumeration of all 24 injections on a three-to-four-symbol alphabet. A deliberately tiny two-node budget leaves 284 of those synthetic tables unassessed without giving a contradictory verdict on completed cases.

For any future real test, freeze candidate generation and the scope in which one map must be shared. A feasibility pass on known targets is not held-out prediction; a selected map and choice policy would need to be frozen before scoring independently held-out targets. No actual data were available for this feasibility or budget check.
