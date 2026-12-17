# C209-X / C211-A | Could the two label lists be a random division of one pool?

**Conditional on all the older reported counts, at most 0.217% of uniform divisions have 13 or fewer spellings in common.** The result is sensitive to what is taken as given. If only the three pooled totals are used to constrain the spectrum, the maximum exceeds 1%. If the old figures are consistent and the only change was to add one pharmaceutical label, the worst case among *all* ways to do so is below 0.454%. We do **not** know that this was the correction.

These are exact conditional calculations with an exploratory benchmark of 0.5%, not a probability of any particular meaning or historical process. The lists are different kinds of labels in different places. Dependence between neighbors, the distribution of topics, the hands that wrote them and the way labels were transcribed could all violate uniform reassignment.

## The question

Use the printed combined counts in [Zandbergen's study of labels](https://www.voynich.nu/extra/labels.html), as recorded in [C202](../c202-labels/). A is the zodiac list of 299, B the pharmaceutical list including containers. A multiple-word label is kept together. The article discusses **234** pharmaceutical labels and flags an earlier error, but the combined paragraph still uses **233**. Do not mix the sections or regard 532 as a verified current total.

Fix a hypothetical pool of N occurrences belonging to U different whole spellings, H of them occurring exactly once. The remaining spellings have some multiplicities, not given by these three counts. Split **occurrences**, not spellings, uniformly into 299 slots in A and the remainder in B. Let T be the number of distinct spellings represented on both sides. Bound the inclusive probability that T is no greater than the reported or hypothetical overlap t. Each candidate pool is evaluated separately. The bounds make no assumption about the relative chances of the pools.

## C209: how much does the additional information matter?

For the older N=532, U=469, H=428, t=13:

|Restriction on the possible pool|Number of spectra|Min / max percent, rounded|
|---|---:|---:|
|Only N, U, H|1,002|0.00319 / 1.02975|
|Also admits an observed division matching the older within-list and shared counts|666|0.00455 / 0.21611|

The second row uses the published 238 and 207 singletons and the 13 shared spellings: seven once each, three once in only one list, the last three repeated in both. The restriction is only an existence test on a possible pool. **The random reassignments are not conditioned on 13 shared spellings or on the within-list counts.** Otherwise this would test something different, or nothing at all. The bound is conditional; selections made after seeing the summaries are not a preassigned experiment.

## C211: changing one entry

Start from a division satisfying the second row. Add just one B occurrence. The shared threshold becomes 14 if and only if its spelling was exclusive to A. For each possible new pool split all **533** tokens afresh; do not retain the old division during randomization.

|Prior occurrence(s) of the appended spelling|New U / H / t|New B singletons|Old → new pairs / distinct new spectra|Max %, pooled numbers alone|Max %, attainable by one addition|
|---|---|---:|---:|---:|---:|
|None|470 / 429 / 13|208|666 / 666|1.02138|0.21381|
|At least two in B, any in A|469 / 428 / 13|207|3,118 / 874|1.02138|0.21380|
|One in B, one or more in A|469 / 428 / 13|206|2,810 / 850|1.02138|0.17991|
|One in B only|469 / 427 / 13|206|666 / 666|0.71621|0.14257|
|One in A only|469 / 427 / 14|208|666 / 666|1.67865|0.40064|
|Two or more in A only|469 / 428 / 14|208|2,382 / 720|2.32074|0.45378|

The two rows with identical pooled numbers share one C209 unrestricted calculation. All six cases can arise from each of the 666 older spectra, possibly under different divisions. A new B singleton count of 207, **if independently confirmed** with the other assumptions, would leave only the second case. Substitution, resegmentation or more than one edit are not covered. No reconstructed label list was used.

## Why the calculations cover all possibilities

For a fixed spectrum the sample space consists of subsets of N−299 B tokens; all have the same weight. Each type of multiplicity m contributes binom(m,j) x^j for j in [0,m] and y when 0<j<m; thus extract all coefficients y^0 through y^t and x^(N−299). We may drop all y powers above t since they cannot decrease. Compute singleton contribution by one final binomial summation. No independence among the sampled token flags is assumed. To see that the search has no omissions, begin with U−H types of size 2 and add N−H−2(U−H) units in nondecreasing order; cross-check the number of profiles by counting partitions with part size ≤ U−H (conjugation). The append scenarios depend on whether an old token belonged to both, only A, only B, or neither, and whether it was a singleton. In the three types of one-sided singleton overlaps, a B singleton contributes 0 to the B-repeat count and an A singleton leaves m−1 for B. A shared nonsingleton on both sides contributes 2 through m−2. Seven size-two types supply the doubly singleton overlaps. The remaining pure types can contribute 0 or m. Bit arithmetic checks whether a B-repeat count of 26 can be achieved; this forces the remaining A-repeat count 61, since exactly 17 repeated-pool tokens must be singletons on one side or the other. There are at most ten such singleton tokens on either side, so the remaining marginal singleton demands are nonnegative and sum to 428. They can always be supplied from the pooled singletons. This tests the existence of one such observed split, not a condition imposed on reassignments.

The appended token changes at most one non-singleton pooled multiplicity. To test a chosen old pooled multiplicity m >= 2 for a case, remove it, take each split a+b=m, reduce the three shared counts by the correct class and the target of 26 repeated-in-B occurrences by b iff b>=2. The C209 feasibility bitset for the remaining types answers each residual. For singleton additions there are always enough private types. Count old/new spectra once each by old vector and structurally distinct changes, then deduplicate new spectra. Recompute tails conditional only on their new pooled multiplicities.

## Offline reproduction

Keep the sibling C202 directory. In this directory with modern Node:

    node check.cjs --toys
    node check.cjs --full

Both paths passed in V8 with in-memory files. Toys include all 66,962 ordered subset assignments on 138 spectra up to size ten, 3,656 coefficient checks and 1,491 marginal-feasibility checks. The distinguished-type extension checked 5,568 bitsets, including 4,337 empty cases. An independent implementation reproduced every output byte on each stage. No fresh readings of the manuscript or labels are involved.

The first line of expected.jsonl contains the two older calculations (first and last) with the five pooled-only sensitivities in between. Each row is [N,U,H,t,additional restriction flag,spectrum count,denominator,min,max]. Line two has one row per case above: [case index starting at zero,U,H,t,new B singleton count,old spectra count,pair count,new spectra count,spectrum digest,denominator,min,max]. Each extremum is [numerator,floor of 10^12 times the fraction,number of ties,tied spectra digest]. The exact integers for numerators and denominators are decimal strings. Each spectrum lists multiplicities at least two in ascending order. A digest is SHA-256 over compact JSON of the outer array sorted lexicographically on **integers**, plus one LF.

Protocol SHA-256: 1ef9204e4507b3d708d106378737afe92c9cd91862ff313a3293f965bfde6b62 and d14bba23158acaeb0d7f1105914a75a42f305250793bf4ce622711de5ba37301. The correction experiment was designed after the broad bounds; it is not an independent observation of the transcription.
