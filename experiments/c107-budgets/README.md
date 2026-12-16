# C107 | How often must a three-dictionary generator join tokens?

With at most 156 spellings in each dictionary, **more than 5% of the original separators would have to be removed** in each of the three fixed P0 transcriptions. This remains true when the dictionaries, the text, and all split points are free. This is a lower bound under fixed transcription and token assumptions, not an estimate of historical deletion rates or a decipherment.

## Model and motivation

A pre-deletion token is either an entry in an unrestricted set U, or the concatenation of an entry in P and an entry in S. Every token is nonempty. Both split endpoints, including an empty prefix or suffix, are allowed as a relaxation; role vocabularies may overlap and collisions are allowed. One token need not correspond to a plaintext word. The only further operation is deleting within-line separators, possibly several in a row. We distinguish a deterministic removal cap from an independent per-boundary probability.

The motivation is Michael A. Greshko (2025), [The Naibbe cipher: a substitution cipher that encrypts Latin and Italian as Voynich Manuscript-like ciphertext](https://doi.org/10.1080/01611194.2025.2566408), *Cryptologia*, and [the author's repository](https://github.com/greshko/naibbe-cipher/tree/5145f526b52741a6dca14201147f687e62c7162e). The paper offers a model that mimics characteristics of the manuscript, **not** a claim to have read it. Here we test a different, stronger requirement: literal coverage of the observed groups with the stated budgets. Failure of literal coverage does not refute statistical resemblance or other systems.

The source check (S) is separate from the numerical runs. At that commit, [naibbe_v2.py](https://github.com/greshko/naibbe-cipher/blob/5145f526b52741a6dca14201147f687e62c7162e/naibbe_v2.py) has six nominal 26-letter tables and uses 0.03 as a deletion probability, not an upper limit on the number removed. Its SHA-256 is 8a28fc7677a9a117ad79e8060b42059eb17069bea58d82ccf7ef1f0747ea06b7. [The CSV](https://github.com/greshko/naibbe-cipher/blob/5145f526b52741a6dca14201147f687e62c7162e/references/naibbe_tables.csv) (SHA-256 4e7cfd54b7ec66515d39a51e11ec97e8e19b643b0b189124eebc3982e707dcec) contains 414 data rows. Excluding J/K/W from the ASCII alphabet gives 138 slots per role and 137/138/138 distinct spellings. The full 156 per role is primary; the latter counts are only a sensitivity check. No author code, tables, plaintext or ciphertext is distributed or needed by the program. We read the generating rules but did not verify a public before/after ciphertext pair. Tests of known outputs here are synthetic.

## Results

| P0 | Groups N | Pure occurrences | Pure types | A bound | B bound L | L/(N+L) | 3% tail, upper | Safe edits | Edits needed under a hard 3% cap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL | 31,585 | 28,491 | 6,010 | 329 | 1,875 | 5.604% | 5.50e-138 | 400 | ≥457 |
| IT | 33,455 | 33,383 | 6,892 | 856 | 2,437 | 6.790% | 5.25e-288 | 647 | ≥713 |
| RF | 33,002 | 32,425 | 7,095 | 1,123 | 2,611 | 7.332% | 4.13e-361 | 740 | ≥808 |

L counts groups that cannot each be a *single* pre-deletion token. Every such group requires at least one missing boundary. With D actual deletions, there were N+D tokens and at most N+D original within-line boundaries. Thus removal fraction ≥ D/(N+D) ≥ L/(N+L). No claim that L is attainable. A hard 10% cap is not excluded by these bounds. For the small Quire 20 subset A alone gives zero in every version; B–D concern the full P0 sample only.

**Input:** see [C100](../c100-cohort/README.md) for attribution and [the fixed transcription tree](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw). Input SHA-256 values are checked before use. W takes all P0 loci of the specified form, treating the two explicit illustration breaks as separators, removing remaining angle-bracket material, and splitting on periods and whitespace. Only groups entirely made of lowercase ASCII letters constrain the dictionaries. Other groups count once in N and receive free coverage. Q takes f103r–f116r except missing leaves 109/110 and stops at text locus 30 of f116r. The versions are alternative transcriptions of one book, not independent witnesses. These results rely on the observed segmentation, including how a doubtful group was counted.

## Proofs and checks

**A. Split graph.** For each pure type w with count n, put weight a=min(n,m), m in {1,2,4,8}, on every possible edge from a prefix to its complementary suffix. A U dictionary can account for at most 156m weight. For each threshold t, peel vertices of weighted degree at most t, charging their incident edges to them. In the residual graph assign edge mass to its two endpoints up to t per vertex. An integer flow and an equal cut measure the unassigned weight δ. Any choice of at most 312 endpoints covers at most 312t plus δ. We may replace δ by the smaller of δ and the residual type weight (once per type). This only upper-bounds coverage; different splits can pay for the same type more than once. We maximize the resulting lower bounds over m and all useful integer t.

**B. Count each type at most once.** Use f=n for occurrence weighting (F), or f=1 for a type diagnostic (T). For each split e=(w,i,j), select a nonnegative amount x_e at most the mass of prefix i and suffix j. The sum of x for w plus singleton mass u_w cannot exceed one. Nonnegative singleton, prefix and suffix variables have separate budgets bU,bP,bS. Any discrete dictionary gives a feasible point, so the minimum weighted uncovered mass R in this fractional program lower-bounds the discrete problem.

We use floating-point optimization only to propose integer arrays. At positive scale d take integers 0≤a_w≤d f_w and, at every split, 0≤z_e≤a_w. Put T=Σa_w, α=max a_w, β=max_i Σ_{e at i}z_e, γ=max_j Σ_{e at j}(a_w−z_e). Then

    I = T − α bU − β bP − γ bS ≤ d R.

Indeed, weight each type's uncovered fraction by a_w rather than d f_w. The credit given to singleton mass costs at most α bU. Split each edge's credit across its endpoints in amounts z_e and a_w−z_e times x_e, and bound x_e by the corresponding endpoint variable. This proves the inequality for any such integers, without assuming numerical optimality. Conversely, take nonnegative integer arrays U,P,S with their sums at most d times their respective budgets. Then

    J = Σ_w f_w max(0, d−U_w−Σ_{e in w} min(P_i,S_j)) ≥ d R.

Fractional credit can be cut off at one per type without violating any constraint. Hence L=max(0,ceil(I/d)) is safe, even if J is not attained by a discrete dictionary. Both a primal implementation (scale 10^11) and a separately implemented dual (10^12) verified feasible integer envelopes. Across 12 cases their intervals intersected and ceilings agreed; each width was below 0.01 occurrence. These are independent implementations of the same bound, not independent data.

**C. Independent deletions.** Let M be a fixed initial token count, B≤M its number of within-line boundaries, and D distributed as Bin(B,0.03) for independent erasures given the original sequence. For S(n,k)=Pr[Bin(n,0.03)≥k], S(n+1,k+1)≤S(n,k) and S(n,k)≤S(n+1,k). For *every* outcome N=M−D and L≤D, so

    S(N+L,L) ≥ S(M,D) ≥ S(B,D).

The last random variable is a valid discrete upper-tail p-value. The first is therefore conservative despite L depending on the observation. This is not a probability conditional on N. We required all three versions to clear 1/200, never multiplied their probabilities. The idealized design requires the included lines to be fixed independently of erasures. There is no probability guarantee for dependent errors, editorial regrouping, or a specific pseudorandom implementation.

For up to e corrections, one operation may replace one group, split one into two, or join two in the same line into one, with arbitrary content. A fixed dictionary can benefit by at most one, one, or two uncovered groups, respectively. Use L'=max(0,L−2e), N'≤N+e, hence the conservative S(N+e+L',L'). The safe-edits column is the largest e still passing 1/200 by this argument, not an error count. Separately, the quantity 97L−3N can drop by at most 191 per operation (join: 194−3; split: 97+3; replacement: 97), giving the last column. Insertions, whole-line errors, and jointly changing all appearances of a symbol are not single local edits.

**D. Changing the role budgets.** The constraints on a and z did not use the budgets, so every one of the eight sets of charges per transcription remains valid under other budgets. For a hard 3% cap put m=floor(3N/97). Each set requires α bU + β bP + γ bS ≥ T − dm. Solve all eight inequalities simultaneously with integer budgets.

| Transcription | Minimum common ceiling at 3% | Tables of 26 needed | Extra slots total beyond 156 each | Minimum common ceiling at 5% | Ceiling to escape this 3% probability bound |
|---|---:|---:|---:|---:|---:|
| ZL | 226 | 9 | 150 | 173 | 219 |
| IT | 249 | 10 | 199 | 201 | 243 |
| RF | 262 | 11 | 227 | 215 | 257 |

The ceiling is a lower bound on the **largest** of the three role sizes, not on each one. Even eight tables of 26 spellings **per role** would not suffice for a hard 3% cap. The extra slots column allows arbitrary allocation of increases to the three roles; it is a separate integer problem. At 5% put m=floor(5N/95). In the last column m is the largest integer with S(N+m,m)>1/200; this column concerns avoiding rejection by this particular bound, not impossibility of a stochastic event. None of these budgets is shown to be sufficient. C and D are post-analyses of the same observations.

## Offline reproduction

Use Python 3.12 with NumPy 2.3.5 and SciPy 1.17.0 as in the numerical run. No networking or corpus writes. With assertions on, from this directory:

```bash
sha256sum -c SHA256SUMS
python3 -I -B necessary.py --aggregates
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B necessary.py "$IVTFF_DIR"
```

The last command needs lawfully obtained ZL3b-n.txt, IT2a-n.txt and RF1b-er.txt in the specified directory. It checks the full A digest and all split lists by digest, then solves B afresh. It requires integer certificates with narrow overlapping intervals and matching L and decisions, not bitwise identity of floating-point optimizer results. A solver or numerical failure is unresolved, not an exclusion. The first Python command runs synthetic tests and checks the arithmetic available from the frozen aggregates; it cannot check per-word witnesses. Verification of those feasibility constraints needs the corpus and a fresh run. No position lists, candidate spellings, or fitted dictionaries are included.

`expected.jsonl` is eight sorted-key compact ASCII JSON records with final LF:
1. A preflight: lines, N, pure occurrences, pure types, pure letters, positional and histogram digests.
2. A result: the four weight tests with t sweep digest and optimum, L, exclusions at 0/3/5/10%.
3. B preflight: A-input digest, type count, numbers of prefixes, suffixes, splits, and split-list digest.
4. Primal envelopes: method, success, d, T, α, β, γ, I, singleton/prefix/suffix mass totals, J, L, exclusions, and two array digests. Tag N means 156 per role, R is the CSV count sensitivity; F and T denote occurrence and type weighting.
5. Dual envelopes, same schema. Digests need not be equal to those on line 4.
6. C input: N, lesser certified L (both matched).
7. C result: N, L, probability summary, hard-cap edits lower bound, largest safe e (−1 if none), summaries at e and e+1. Each summary holds n, k, threshold decision, base-10 exponent, first 12 significant digits truncated, and the SHA-256 of the unreduced numerator as minimal unsigned big-endian bytes over denominator 100^n.
8. D result: N and three rows in order hard 3%, hard 5%, independent 3%. Each holds m, common ceiling, tables of 26 and of 23, extra slots if changing only one role, minimum total increase and the lexicographically first increment vector satisfying these eight inequalities at that minimum.

The separate implementations agreed on the aggregate A results, B interval intersections and ceilings, and byte-identical C and D counts. Tiny exhaustive dictionary, flow and budget cases, known synthetic joins, and exact binomial coefficient tests precede the corpus stages. No null distribution is claimed for manuscript production in general.
