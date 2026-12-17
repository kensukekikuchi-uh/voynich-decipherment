# C192-B | Can long deletion runs rescue a 3% start budget?

**Not on their own.** On the most permissive of the fixed three-way corroboration tests, the 3% start model below still gives a conservative tail bound at most 10⁻¹⁵. Consecutive deletions can continue arbitrarily. In contrast, knowing only that each original separator has an unconditional 3% chance to disappear does **not** suffice for this argument.

This is a post hoc stress test of a necessary condition for literal coverage. It neither tests statistical resemblance nor says how a medieval scribe, a modern program, or the manuscript actually worked. It does not supply a reading.

## Fixed inputs and model

Use [C107](../c107-budgets/) and [C110](../c110-corroboration/) as committed at 0b925f0 and 466060d. The program checks their aggregate fingerprints, **not** the raw transcriptions or the original dual certificates. Under the three-dictionary envelope (156 whole entries, 156 prefixes, 156 suffixes; all splits), L is a certified lower bound on the number of constrained observed groups not producible as one token, even choosing dictionaries after seeing the result. F applies to pure groups, D to multiplicities corroborated in at least one other transcription on the same locus, S to those corroborated in both. S is one histogram with three denominators. Unconstrained groups cost nothing. These measures share data.

Fix the original nonempty rows and token streams before any deletions. Within each row, process original separators left to right. At the first one and immediately after each retained separator there is an opportunity to **start** a deletion run. At any other separator both continuation and termination are unrestricted. A singleton row has no opportunity. Observe N groups in R rows after deletion, including impure groups. Let A be the number of opportunities and K the number of starts. In each row A is at most one plus its retained separators. Thus A ≤ N. A group requiring multiple tokens spans at least one deletion and its own distinct run, even if it spans many deletions. Hence K ≥ L.

Write pᵢ for the probability to delete at an opportunity conditional on the entire past. It may vary adaptively. The assumption is a **pathwise** budget Σpᵢ ≤ pN almost surely. A budget ≤ pA or a pointwise cap p is sufficient but unnecessary. This differs from both a hard cap on the realized number of deletions and an unconditional marginal probability.

## Proof with a random number of opportunities

For a fixed θ > 0 multiply the wealth by (1+θ Xᵢ)/(1+θ pᵢ) at an opportunity (Xᵢ is the deletion indicator), otherwise by one. Opportunities are predictable, so each factor has conditional expectation one. Over the fixed original separator stream the product has mean one. On each realized path, pad the A probabilities with N−A zeros and apply arithmetic ≥ geometric mean to the denominator factors. Then

    Mθ = (1+θ)^K / ∏(1+θ pᵢ) ≥ (1+θ)^L / (1+θ p)^N = Eθ.

Use the seven preselected θ = 2^k for k = −4,…,2. By Markov and a union bound, U = min(1, 7 / max Eθ) has Pr(U ≤ α) ≤ α for 0 < α < 1 under this model. This is a bound for the fixed rule, not a conditional probability given N. No randomness model for the observed manuscript, no multiplication of nine rows, and no correction for selecting this project after previous experiments are claimed.

For up to e subsequent edits (replace a group, split one into two nonempty groups, or merge two adjacent groups within a row), use the pre-edit bounds N+e and max(0,L−2e). For the same original dictionaries at most two bad observed groups per reverse step need be charged, regardless of the edited content. Use the D/S bound only as a lower bound for **all** groups, without assuming corroboration survives edits. The budget still refers to the latent pre-edit count.

## Integer results

t means U ≤ 10^(−t) at p=.03, no edits. b is the largest numerator on p=b/10000 still giving U ≤ 1/200 with no edits. e is the largest edit allowance giving the same cutoff at p=.03. The optima are separate; no positive e is promised at the tabulated b.

|Base|Filter|N|R|L|t|b|e|
|---|---|---:|---:|---:|---:|---:|---:|
|ZL|F|31585|3885|1875|158|542|398|
|ZL|D|31585|3885|1700|105|490|312|
|ZL|S|31585|3885|1291|22|367|111|
|IT|F|33455|3884|2437|315|673|645|
|IT|D|33455|3884|1761|99|480|313|
|IT|S|33455|3884|1291|15|347|81|
|RF|F|33002|3885|2611|409|733|738|
|RF|D|33002|3885|1916|152|531|396|
|RF|S|33002|3885|1291|17|351|88|

## Why marginal deletion rates alone are different

For each row of the table take B = N−R+L original separators across R rows. Number them on a flattened circle used **only to sample positions**. With probability q = 3B/(100L), choose a uniform cyclic shift of L non-neighboring positions 0,2,…,2L−2 and delete just those. Otherwise delete none. Here 2L ≤ B and 0 < q < 1. Each original separator is deleted with probability qL/B = 3%. On the first outcome the normal row boundaries are respected, K=L and exactly N groups remain. That outcome has probability about 36.5% to 71.7% across these tables. This is a counterexample about a **count event only**. It need not generate any observed spelling, dictionary fit, or witness to the actual lower bound.

## Reproduction

From this directory with modern Node and the two adjacent aggregate packages, offline and read-only:

    node check.cjs --toys
    node check.cjs --full

The first command checks all outcomes in small row layouts, including adaptive probabilities, long runs, singleton rows, exact rational wealth, circular masks, boundaries and edit inequalities. The second also derives the nine rows and checks the full output with integer powers. Logs merely suggest a search location: both integer neighbors are certified. For θ=a/q and p=b/10000, t, b and e reduce to comparisons of 7z(10000q+ba)^N against [10000(a+q)]^L (10000q)^(N−L) for z>1. The comparator includes equality.

expected.jsonl (compact JSON lines) is the input array [base,filter,N,R,L] followed by results [B,[q numerator,q denominator],[t,b,e],seven [t,b,e] rows]. A missing b or e is −1. The main calculation and independent check match on both lines and all 63 grid entries, including their endpoints. The packaged JS was also exercised in V8 with an in-memory file adapter, not a fresh native Node installation. No source rows, manuscript text, candidate dictionaries or historic code are bundled.
