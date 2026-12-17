# C199-P | Uniform deletion when the row lengths are unknown

**If at most 8% of the original line-internal separators were removed by choosing a uniform subset of fixed size, the IT rendering would require an unusually large number of distinct runs of removals.** Its count must be at least 2,437, and the probability of reaching that count under this model is at most 0.5%. This is not a deterministic exclusion of 8%. Nor does it test every process that sometimes omits separators.

The distinction matters: removing three consecutive separators gives one long group, not three groups that cannot be written as single tokens. This test fixes the *number* of deletions and examines their concentration. [C192](../c192-bursts/) made a different assumption, a bound on the conditional probabilities of *starting* runs.

## Fixed inputs and exact thresholds

Use [C116](../c116-construction/) at a8dec3f, retaining its W counts and its imported C107 lower bounds L for the 156 whole-token, 156 prefix, 156 suffix budget. The test does not rederive the dictionary bounds. A token is one whole entry or one prefix joined to one suffix. As before, literal coverage is required for all constrained pure groups; each impure group in a construction uses one unconstrained token.

Fix a starting stream and R nonempty rows before deletion. For a fixed D, all subsets of D of the B original internal separators have the same probability. Do not condition further on erasures by row, observed spellings, or the ability to fit a dictionary. Row breaks are never erased. There are N=B−D+R observed groups. The three renderings have shared material, and these diagnostics were designed after seeing earlier counts.

|Rendering|N|R|L|Last D with bound ≤0.005|Bound there|Bound one deletion later|Rate cap on 0.01% grid|
|---|---:|---:|---:|---:|---:|---:|---:|
|ZL|31,585|3,885|1,875|1,959|0.00451649|0.00613319|6.60%|
|IT|33,455|3,884|2,437|2,583|0.00415607|0.00524661|8.03%|
|RF|33,002|3,885|2,611|2,786|0.00487323|0.00601811|8.73%|

The displayed probability bounds are rounded **up**. They are bounds on a necessary event for a fixed threshold, not probabilities of a manuscript, of a language or of any particular historical implementation. For the observed N and R an 8% cap implies D≤2,571 in IT. The table does **not** certify a 0.5% tail bound for RF at 9%. These limiting budgets are not minimum loss rates for literal coverage.

## Why this test applies to any row layout

Every observed group requiring more than one original token needs its own nonempty run of erased separators. Thus a stream generated within the dictionary envelope would need at least L runs to explain the recorded shortfall. Write 1 for removal and 0 for retention. Count transitions only within rows. K is the number of runs of ones, and J=D−K counts all adjacent 11 pairs, including overlaps.

Write Z_n=sum x^D z^J for a single row of n separators. If one e_i=0 and one e_j≥2, cut the positive row once to supply both rows. This can only decrease J for the same binary sequence and therefore increases every payoff (K−u)+ weakly. Continue until all rows are positive (B≥R). For a,b≥1 split the string lengths into a−1, a separating symbol, b−1. Denote by U,V sums for strings of length a−1 ending in 0,1, and by u,v sums for strings of length b−1 starting in 0,1 respectively. The empty string belongs only with 0. Then Z_{a+b−1}=(U+V)(u+v)+x(U+zV)(u+zv) and Z_a=(1+x)U+(1+xz)V, similarly Z_b. Subtraction gives
Z_1 Z_{a+b−1} − Z_a Z_b = x(1−z)^2 Vv.

Multiplying by the other row factors, the coefficient of x^D z^{D−u−1} after division by (1−z)^2 gives the difference of total (K−u)+ payoffs, nonnegative for every integer u. Divide by choose(B,D), which does not depend on the row cuts. Repeatedly take two parts >1 to produce 1 and a+b−1. This ends in R−1 singles and one long block. Direct tail dominance is false: D=3 on two 2-rows has K=2 always; on lengths 1,3, K=1,2,3 occur 1,2,1 times.
For fixed R,N and B=N−R+D, order those singletons first. Insert a 1 into a uniformly chosen one of the B+1 gaps in the full string. Each output has D+1 equally counted predecessors (distinguished deleted 1), hence uniform. In the long block adding a 1 cannot lower the run count. Inserting before a singleton shifts the old final singleton to the front of the long block, and increases the singleton contribution by 0 or 1. Prepending a bit cannot decrease the long block count. Thus K at the extreme layout is stochastically nondecreasing in D and so is the infimum of all hinge upper bounds with fixed m.
Let U(D,m) be the smaller of 1 and the minimum of E_*[(K−m+h)+]/h for 1≤h≤m, where the star denotes the extreme layout and (x)+ = max(0,x). All 1≤h≤m provide P(K≥m)≤E[(K−m+h)+]/h. The forward increments of the numerator are nondecreasing, so this ratio is minimised at the first h where it fails to decrease, or h=m. Cap with 1. If the extreme E[K]>m, all h ratios exceed one. If m>D, h=1 gives zero.
For s=R−1 isolated separators and M=B−s in the last row, the number of outcomes with k≥1 deleted in the long row and j adjacent deleted pairs is choose(s,D−k) choose(k−1,j) choose(M−k+1,k−j). Choose the singleton deletions, a positive composition of k into k−j runs, and the k−j occupied gaps around M−k zeros. For k=0, only j=0 is possible with choose(s,D) outcomes. This proves the included adjacent-ratio calculations in the M≥2D, s≥D regime. Tests use direct binomials otherwise.

We ask where it last certifies U(D,L)≤1/200. The largest integer b such that D/(N−R+D)≤b/10000 implies D≤D₀ satisfies b(N−R+D₀+1)<10000(D₀+1). The strict inequality excludes the next integer D. All conclusions are conditional on the same R,N and each stated D. The auxiliary thresholds h bound an expectation mathematically, not a search among observed arrangements.

## The constructions are not the necessary condition

Each of the two dictionary constructions in C116 comes with a shortest segmentation. There K=C exactly, where C counts groups split into multiple tokens.

|Rendering|First D / C|Upper bound U(D,C)|Second D / C|Upper bound U(D,C)|
|---|---:|---:|---:|---:|
|ZL|2,213 / 2,142|6 × 10⁻¹²|2,223 / 2,111|0.00513165|
|IT|2,917 / 2,788|10⁻¹³|2,862 / 2,709|2.28772 × 10⁻⁷|
|RF|3,132 / 2,987|10⁻¹⁷|3,102 / 2,904|1.0902055 × 10⁻⁵|

**At exactly these six deletion counts, U(D,L)=1 in every case.** The smaller values in the table describe how spread out deletions would have to be to match or exceed these particular constructions' run counts. The constructions were selected after observing the spellings. Neither their counts C nor their arrangement of deletions are necessary for all possible dictionaries or segmentations. A small value in this table does not reject the deletion process.

## Reproduction

Offline, using modern Node and the adjacent C116 expected.jsonl:

    node check.cjs --toys
    node check.cjs --full

Both paths were exercised in V8 with an in-memory file adapter. The small tests include 665 row layouts, 26,979 comparisons of excess counts, 16,316 insertion checks, exact small combinatorial distributions and 60 threshold tests. A separate implementation verified the proof and agreed byte for byte on the two aggregate lines. No spellings, source rows, fitted dictionaries or separator coordinates are bundled.

The first JSON line is [rendering,N,R,L,C₁,D₁,C₂,D₂] rows. The second is [rendering,D₀,b,U(D₀,L),U(D₀+1,L),U(D₁,C₁),U(D₂,C₂),U(D₁,L),U(D₂,L)] rows. Each U record contains the smallest minimizing h (0 for a binding cap strictly below all ratios), largest nonnegative integer t such that U≤10⁻ᵗ (−1 for U=0), ceiling of 10¹²U and SHA-256 of the reduced decimal numerator, slash, decimal denominator and LF. All threshold comparisons, ratios and hashes use integers. The range checked ends at the first construction's D, past the first failing point in every case.
