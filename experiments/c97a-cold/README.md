# C97-A | Closing the last twenty substitution bounds on U

**All 20 outstanding bounds strictly exceed D.** With the disjoint 51 in C86 and GITP+ in C94, that excludes all **72/72** registered comparisons (four references × three transcription versions × three unit conventions × two within-word orientations). This result concerns predictive cost under one family of maps. It does not give an optimal key, rule out a language, or settle different transcriptions, references or transformations.

| Reference | C86 | C94 | New here | Still open |
|---|---:|---:|---:|---:|
| M | 12 | 0 | 6 | 0 |
| G | 12 | 1 | 5 | 0 |
| L | 12 | 0 | 6 | 0 |
| I | 15 | 0 | 3 | 0 |

All twenty are P cases. One crossed at the end of sweep 1, fourteen at sweep 2, and five at sweep 3. The smallest certified excess here is 14,567,491 (GRFP+) and the largest 144,529,035 (LZLP+), in units of 1/65536 bit over the full U positions including word ends. These are lower bounds, not achieved costs or per-position effects. Only the twenty cases were rescored. The earlier cases remain in their own records.

## Decision and scope

Use the retained P0 words, original transcription-specific segmentation, odd numeric ZL B labels for training and even labels for evaluation. K is the first 48 most frequent training units (or fewer if unavailable), using first-seen order for ties. R uses individual transcription letters. G groups the specified bench forms and digraphs; P additionally groups iiin/iin/in/eee/ee with the exact greedy spelling rules in the code. The final + or − is within-word orientation. U counts **all occurrences** of evaluable words of length at least two not seen in training and entirely in K. The distinct-type test W, a different requirement of C61, is not evaluated here. A U failure alone suffices to rule out the joint advantage.

The external model generates lowercase a–z or the end marker at each position, given three units padded with start markers. Use add-one at order zero, and recursively add eight times the shorter-context distribution at higher orders. Histories are mapped by the same table as the successor. Multiple manuscript symbols may map to one letter. No erasures, variable-length outputs, contextual changes to alias rates or resegmentation are allowed. The internal comparator D uses the same smoothing in transcription units including one extra unknown symbol, without an alias layer. It rounds each position's cost upward.

## Constructing the bound

For a fixed table and global U symbol counts w, the likelihood-maximizing alias rate for j is its count divided by the sum of counts in its letter class. This grants the model knowledge of the test sample. Unobserved classes contribute nothing. For each history make a tensor on its distinct participating variables. Where possible include the most frequent remaining successor (smallest K index on ties); for histories already containing three distinct variables, do this only for 96 highest-priority histories. The full space of assignments is covered by overlapping factors, not enumerated globally.

For a local assignment, let q be the external distribution and S_i the mass of its i highest-probability nonterminal letters, padded by zeros. For positive successor counts a_i in descending order, with sum n and length d, take the larger of:

1. sum of a_i times floor(log2(i/S_i));
2. n times floor(log2(1/S_d)) plus sum of a_i times floor(log2(n/a_i)).

Here every floor is **after** multiplying the logarithm by 65536. These are lower bounds by the top-i capacity inequality and by the entropy inequality. Score terminal counts once. Also compute the corresponding bound on successors not represented by the local variables, adding for represented successors their exact letter cost and a lower alias cost using only represented class mass. Keep the larger valid bound. These operations use directed integer rounding.

- For a history, fix the assigned letters of its distinct history variables and at most one C86 extra variable. Let W(s) be their total global weight already assigned to letter s. Pair the remaining observed followers in descending local frequency, breaking ties by rank, with a final singleton if necessary. For each group minimize its sum of letter costs plus the alias cost of follower i, log2((W(s) + weight of that group's members assigned s)/w(i)), weighted by local count. Other free groups can only increase those denominators of the alias probabilities. There is no charge to a zero-count follower. Ends of words contribute once. All occupied letters plus the two best unoccupied letters suffice because a group uses at most two distinct images.
- At each assignment take the larger of the original raw bound and this new raw bound. The paired bound uses the original, not yet redistributed, local scores. No C86 or C92 shifts are carried into this calculation.

## Simultaneous residual charges

Let V be the distinct history variables and F the old factor scope, either V or V with a single additional variable. For each assignment of F let B be the paired raw cost, A the larger of B and the earlier raw bound, and a=A−B. In a group P of one or two residual followers let E be its minimized joint cost. For member i let m_i be its minimum when treated alone with F fixed. E is at least the sum of those single minima because sharing an output letter can only increase the alias cost.

- For any image z of i compute l_i at V rather than F: its local count times the sum of the floored letter cost at z and the floored log ratio of (mass at z from V plus the global weight of i) to the global weight of i. This is a lower bound on i's own term.
- For its partner t use m_t, or zero for a singleton. The extra charge is max(0, l_i − max over extensions F of [a + E − m_t]). It depends on V and i only.
- If exactly one charge fires, true cost in P is at least l_i + m_t. If both fire, the sum of charges is at most l_i + l_t − 2a − E. This follows from E ≥ m_i + m_t and using the actual F in place of the maximizing extension to bound each charge from above. Either way a group with active charges pays for E, all its charges, and at least one a. Uncharged groups pay at least E. If no charge fires, retain the already valid A. This proves validity after adding the charges to A, including when several groups fire. Each subsequent redistribution has zero net effect at every full assignment.

Pool by sorted scope V plus i. Prioritize already present scopes, then ascending arity, descending total local count, then lexicographic order. Take whole scopes if they fit both a 43,869,696 new-cell budget and a 131,609,088 cell generation budget. Add into the first existing factor on each scope after restoring the correct axis order, or append one new factor per new scope. Do not delete duplicates.

Redistribute integer costs on shared faces of degree 3, then 2, then 1. For a fixed face value subtract each tensor's conditional minimum, sum those minima and redistribute by quotient and remainder in fixed factor order. Every global assignment keeps exactly the same total and the sum of separate minima is nondecreasing. Sweep face order forward and backward on alternate rounds. Test the initial sum and each **full** round end only. Stop when the sum strictly exceeds D (excluded), or after round sixteen (otherwise undecided). No timeout is treated as exclusion.

## Independent check
A separate implementation obtained the same six entry rows and six D rows, then all twenty final rows byte for byte. All 44 rounds, intermediate shared-face bounds and both increment digests per case are included. The staged computation verified entries and D before scoring, securing each completed case separately. The offline version replaces two interactive checks with the corresponding fixed digests. Its syntax, output formatting, scope, monotonicity, first crossing, arithmetic and combined checksum were checked against the recorded outputs, not by an additional full run from local copies.

SHA-256 in order: rule, entry manifest, comparator manifest, result manifest, combined result as a sorted compact ASCII JSON dictionary plus LF, independent comparison note:
```
b159884152921af089fa0268d1654c712bba063220b8b247186fd0d8a7747c4d
5a6aaa622f40a5a41cddd5f29cd247c03f6dc89ab2d84188e27146b9b3a1d63c
4fb7bbd875d1ccc9ecaebf7a121e367ed3e96759e6db44ddb54b2d6f133ec053
aacdc55e1e037df33ea2b6a40a51355b28f517595cee970f2bc72fec540bfa69
b547c6fefc40a9e2475b9d392cb9b77312bd05fcee78ce27210b47caf859ba9b
db06c3d0789a8c417a0589fdd77d3719b997e8837eef2240574992971cc53ea9
```

## Inputs and offline replay

Use a private directory with authorized copies. Do not redistribute the texts.

- [Three pinned MS transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) (the same manuscript, not independent corpora): place ZL3b-n.txt at the root of INPUTS, IT2a-n.txt under structure/ and RF1b-er.txt under calendar/. Source-specific signs and transcription conventions are not asserted to be authorial.
- [Promptuarium medicinae](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm), Magdeburg 1483, Seidensticker edition, hosted by Gießen. Personal, research, non-commercial use only. Keep the full header. HTML wrapping can vary, but the preformatted witness and parsed sequences must match.
- [Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0), [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data). Pinned checks of the source and parsed divisions are in the script.

- L: [AlCorpus 0.4.0](https://zenodo.org/records/21065898), Avic_Canon_la.xml in the release ZIP. Latin books 1–3 for the predictor. Input XML choice handling and normalization are checked before fitting.
- I: [Serapione, Ingianni edition](https://www.pluteus.it/wp-content/uploads/2013/10/serapione.pdf), Biblioteca Medicea Laurenziana, Gaddiano 17. See [Pluteus terms](https://www.pluteus.it/testi/). The pinned PDF text layer and font/position filter give 254,943 token positions; use the first 125,000, of which 124,968 normalize to nonempty words. The manuscript sources and editions are not redistributed here.

Python 3.12, Unicode 15.0, NumPy 2.3.5, PyMuPDF 1.26.6 (fitz). Use one CPU with sufficient memory. From this folder in Bash, assertions on, no downloads or intended file writes:

```bash
set -o pipefail
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B cold97.py "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" "$ALCORPUS_ZIP" "$SERAPION_PDF" | cmp - expected.jsonl
```

The 22 lines are the entry table, comparator D (column index 1), then one result dictionary per condition. A result is [raw C86 sum, C92 increment diagnostics, paired-or-better sum, residual diagnostics]. The fourth field comprises positive residual count, sum, maximum, number of affected members, residual stream digest, sum before sweeps, triples after degree 3/2/1 per sweep, final bound, D, bound minus D and strict-exclusion flag. No keys, original text, probability tensors or word-level scores are included.
