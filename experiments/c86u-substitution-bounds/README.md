# C86-U | What a free substitution cannot accomplish on unfamiliar words

**51 of 72 conditions are excluded; 21 are undecided.** For the excluded conditions, even the best one-unit-to-one-letter table with unrestricted context-independent alias probabilities cannot beat the manuscript's own order-three predictor on the specified U test. This is a lower bound on model cost, not a decoded reading, a search for plausible words, or a rejection of any historical language.

| Reference | R both ways | G both ways | P forward | P reversed | Total excluded |
|---|---:|---:|---:|---:|---:|
| M | 6/6 | 6/6 | 0/3 | 0/3 | 12 |
| G | 6/6 | 6/6 | 0/3 | 0/3 | 12 |
| L | 6/6 | 6/6 | 0/3 | 0/3 | 12 |
| I | 6/6 | 6/6 | 0/3 | 3/3 | 15 |

Each block tests the same three transcriptions, not three independent manuscripts. Zero exclusions do not imply a working key. For unresolved conditions the signed lower bound minus the internal comparator ranges from −275,451,612 to −37,809,446 in units of 1/65536 bit. These are bounds, not best attainable external costs. For excluded conditions the margins range from +7,592,599 to +550,334,641 units. The G/ZLG+ case was examined earlier; its new calculation is not independent supporting evidence.

## Decision and scope

Use the retained P0 words, original transcription-specific segmentation, odd numeric ZL B labels for training and even labels for evaluation. K is the first 48 most frequent training units (or fewer if unavailable), using first-seen order for ties. R uses individual transcription letters. G groups the specified bench forms and digraphs; P additionally groups iiin/iin/in/eee/ee with the exact greedy spelling rules in the code. The final + or − is within-word orientation. U counts **all occurrences** of evaluable words of length at least two not seen in training and entirely in K. The distinct-type test W, a different requirement of C61, is not evaluated here. A U failure alone suffices to rule out the joint advantage.

The external model generates lowercase a–z or the end marker at each position, given three units padded with start markers. Use add-one at order zero, and recursively add eight times the shorter-context distribution at higher orders. Histories are mapped by the same table as the successor. Multiple manuscript symbols may map to one letter. No erasures, variable-length outputs, contextual changes to alias rates or resegmentation are allowed. The internal comparator D uses the same smoothing in transcription units including one extra unknown symbol, without an alias layer. It rounds each position's cost upward.

## Why the certificate works

For a fixed table and global U symbol counts w, the likelihood-maximizing alias rate for j is its count divided by the sum of counts in its letter class. This grants the model knowledge of the test sample. Unobserved classes contribute nothing. For each history make a tensor on its distinct participating variables. Where possible include the most frequent remaining successor (smallest K index on ties); for histories already containing three distinct variables, do this only for 96 highest-priority histories. The full space of assignments is covered by overlapping factors, not enumerated globally.

For a local assignment, let q be the external distribution and S_i the mass of its i highest-probability nonterminal letters, padded by zeros. For positive successor counts a_i in descending order, with sum n and length d, take the larger of:

1. sum of a_i times floor(log2(i/S_i));
2. n times floor(log2(1/S_d)) plus sum of a_i times floor(log2(n/a_i)).

Here every floor is **after** multiplying the logarithm by 65536. These are lower bounds by the top-i capacity inequality and by the entropy inequality. Score terminal counts once. Also compute the corresponding bound on successors not represented by the local variables, adding for represented successors their exact letter cost and a lower alias cost using only represented class mass. Keep the larger valid bound. These operations use directed integer rounding.

Redistribute integer costs on shared faces of degree 3, then 2, then 1. For a fixed face value subtract each tensor's conditional minimum, sum those minima and redistribute by quotient and remainder in fixed factor order. Every global assignment keeps exactly the same total and the sum of separate minima is nondecreasing. Sweep face order forward and backward on alternate rounds. Test the initial sum and each **full** round end only. Stop when the sum strictly exceeds D (excluded), or after round eight (otherwise undecided). No timeout is treated as exclusion.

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
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B bound86.py "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" "$ALCORPUS_ZIP" "$SERAPION_PDF" | cmp - expected.jsonl
```

Six compact JSON lines: preflight with toy tests, D on U, followed in order by separate results for M, G, L and I. A result row contains [initial sum, triples after degree 3/2/1 in each round, last sum, D, difference, exclusion flag]. Across all 232 rounds, 46 exclusions occurred at the end of round one, two more at round two, and one apiece in rounds three, five and six.

The original computation was staged and recovered in blocks as public inputs became available. M/G/I were sealed first, L separately; the full input receipt matched the three-source projection. An independent implementation checked all 72 initial values, 696 intermediate values and stopping criteria. The unpartitioned offline wrapper was compiled and all report figures and ordered checksums verified from the staged outputs; it was not rerun from local originals. No words, keys, model matrices or per-word costs are distributed.

Protocol SHA-256 (main, execution schedule), primary full-input and D manifests, four result manifests (G,I,L,M), independent comparison receipt, combined result digest (single sorted dictionary + LF):
```
a1676e4b9eda46f6eaa8edcbc285a41096622b69462f79d66428ad5901ce1322
4455bc7678a8d7c965ec84a1b1389e01de5076b6a1fabd7bafa340d67da0aac5
3993368af9b0ece570780c730ce44354e578fcdd580cfac8010717f01638e09f
27ad8664780132c0009001702c7c7ed5299de23e78525972d5e86ad6a34cbc06
ab2291c8e15fd0ff83376e914d5d66d2120f8e774a37180b06327cf804774801
5b4d66c864e8a4a277b3dfa0cec4cf5538641b2ccd869858bdf16f73316c37e5
433fa1bd856015b70ac8d957aa1a05ad59200b8ca1e8e143b0484047019daae5
e63ca217ff479d44d16a805994345d45e432f1ce134ce623a3d998d32edbe02c
1083b9ba11e9ff38e973bacf3e4d97f0e1d8c152486cf8e4b0e678b6bf81f8e5
2faa410e040ce7cf26296db187ebe03fd0814a41a54a0e0c92bdc20917d120bd
```
