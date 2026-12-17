# C212-S/F | What do the frequency descriptions actually imply?

**Among the six single-addition scenarios in [C211](../c209-overlap/), three fit the additional frequency constraints.** The number of shared spellings can still be 13 **or** 14. A list with 234 entries and 220 different spellings is an inference from the reported rounded summaries, not a newly inspected list.

## Source and units

Two readers separately checked the explanatory prose in [René Zandbergen, Some special properties of labels](https://www.voynich.nu/extra/labels.html), 17 December 2026. The definitions use Reference Transliteration 1b in Basic Eva, ignore uncertain spaces and keep a label of more than one word together. A singleton occurs once in the **particular list**, not necessarily once in the manuscript. The pharmaceutical list includes containers and plant parts. The comparison with running text, the first 234 zodiac tokens and the comparison with other documents are not inputs.

* Zodiac discussion: 299 observations, 238 singletons, maximum frequency 5, weighted statistic 4.8. The last four of the **30 highest-ranked types** and all remaining types are singletons. That is not a measurement that rank 26 repeats. It is also not a statement about the first 30 labels in manuscript order.
* Pharmaceutical discussion: 234 observations, maximum 3, weighted statistic 2.8, singleton share 89%. Rank 13 is already a singleton. We do not promote rank 12 to a repeated spelling by assumption.
* Overlap paragraph and notes 6–7: the older combined figures still use 233. See [C202](../c202-labels/) for the definitions and discrepancy. We do not assume the correction was actually a one-token addition.

With rank ceilings of 26 and 12 repeating types applied hypothetically to both older lists, their distinct counts must sum to 469 + 13 = 482. There are only two possible pairs, **263/219 or 264/218**. Applying both ceilings as equalities would instead give 264 + 219 = 483, an avoidable inconsistency.

## A conditional reconstruction of frequencies

Use ordinary rounding to the displayed precision and the reported weights 3/6, 2/6, 1/6 on the three highest frequencies. No rounding boundary is needed to decide between the retained solutions.

* The only possible top three are (5,5,4) and (3,3,2). The zodiac counts alone allow **52** different frequency vectors. The displayed 89% of 234 permits 208 or 209 pharmaceutical singletons. Exactly two triples and otherwise doubles among repeated types require an even number of remaining observations, giving 208 singletons, ten doubles and two triples, for 220 types.
* Now assume the older overlap counts are all correct and exactly one B token was added with no change to A. Removing a singleton, double occurrence or triple occurrence from the **new** B list would leave 207, 209 or 208 singletons, respectively. Only removing a singleton restores the old 207. Thus old B has 219 types and A has 263. This conclusion does not directly apply the newer weighted statistic to the earlier list.
* In A, **two** frequency vectors survive: 238 singletons and, in order of multiplicities 2 to 5, either (19,3,1,2) or (20,1,2,2) further types. The apparent paradox about rank 26 vanishes: under these assumptions only 25 types repeat.
* The newly occurring B singleton can be absent from A, already a singleton there, or repeated there. None of these possibilities determines the true spelling.

## How much uncertainty remains?

There are 3,755 distinct combinations of the two older marginal vectors and an overlap matrix satisfying the old breakdown. A matrix counts shared spellings by their two frequencies, not by name. The [C209](../c209-overlap/) probability of at most t shared types under a **uniform split of all occurrences** is bounded as follows. Within-list singleton counts, weighting and rank checks restrict the possible original pools, **not** the random reassignments.

|Situation|t|Pools|Maximum tail, percent rounded|
|---|---:|---:|---:|
|Older figures|13|254|0.09489|
|Add a type new to both groups|13|254|0.09380|
|Add an A-only singleton to B|14|254|0.19168|
|Add an A-only repeated type to B|14|287|0.21729|

These are post hoc model diagnostics, not probabilities of a historical interpretation. An edit that changed or split other spellings need not obey any of the last three bounds. Page-level hand assignments and subject matter need not be exchangeable.

## Reproduction

The three old overlap classes give independent sums of matrix entries over disjoint cells. Fill these nonnegative integers in row-major order within each class and cap each at the residual row and column sums. A feasible matrix is always realizable by picking disjoint types of each marginal frequency and identifying one pair per matched slot. The residual row and column slots are private types. For the update, reverse one B occurrence, then check the old B singleton count and every place where restoration of that count is possible. No new spellings are inferred from the electronic text. Pooled spectrum tails use C209 polynomials, but are evaluated only on the resulting union of distinct spectra.


With sibling C202 and C209 directories retained, run in this directory using modern Node, offline:

    node check.cjs --toys
    node check.cjs --full

Both modes were checked in V8 with in-memory files. Direct toy enumeration involved 16 pairs of lists, 276 partial matchings reduced to 140 frequency matrices, 560 update comparisons and 46 marginal-vector checks. An independent implementation agreed byte for byte, including the digests of all distinct pooled spectra and of the minimizing and maximizing sets.

The one-line JSON contains [A vectors, new B vectors, rank-only older pairs, jointly feasible older vector pairs, reassignment rows]. A vector lists numbers of spellings by frequency from one up to the maximum. Reassignment rows use case −1 for the original and 0–5 as in C211. A two-element row [case,0] means that the update is infeasible, **not** that a tail probability was zero. Other rows are [case,U,H,t,feasible marginal-and-matrix combinations,old spectra,old/new spectrum pairs,scored spectra,digest of scored spectra,denominator,min,max]. C209 defines spectra, digests and extremum rows. Protocol SHA-256 c3b0a3a0d21b10c297b0f829614eb2e09e6327fbd0d2a2e207e2cbdfbbc88966.
