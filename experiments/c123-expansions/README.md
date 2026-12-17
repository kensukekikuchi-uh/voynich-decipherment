# C123-A | Is there a usable expansion target in the other two transcriptions?

**No split had enough targets for the proposed evaluation.** The other two transcriptions agreed on a longer form in at most 13 test cases per split. Just one case, in IT0, was expressible by the predeclared one-letter expansion without reusing the original character. None of the four rules recovered it. Applying the expansion rules indiscriminately changed many already-agreeing forms for the worse. This does **not** show an absence of abbreviations in the manuscript.

This is a deliberate change of task from an edition carrying paired abbreviation/expansion labels. Here the comparison string is just a transcription on which the two other files happen to agree. Shared editorial conventions and copying are possible. It is not an expanded text or a truth label.

## Data and rules

Use [C107](../c107-budgets/) full W rows and [C120](../c120-adjudication/) addresses. The letter sequence is the normalized transcription, not a glyph inventory. For each file separately train on the pure word types V of one numeric folio parity (0 even or 1 odd); predict on the other. Index central slots by face, locus and both immediate neighbors, allowing line-end sentinels but not impure neighbors or one-word lines. Require a unique slot in this file including impure centers when checking multiplicity. Predict only for pure centers not in V. No other file supplies training labels or chooses a forecast.

For a type u t v, require |u|+|v|≥3 and 1≤|t|≤4. Its frame is (u,v). N is the number of unique frames. A candidate x → y uses one letter x not in y and 1–4 letters y with at least one shared frame. Let a,b be their distinct frame counts and m the intersection size. Rank by the exact upper hypergeometric tail for N,a,b,m. This is a score, not an inference of random assignment.

For each x, H ranks all candidates and G ranks only lengths 2–4. Require a unique winner of length 2–4, m≥3, 10m≥a and Nm≥4ab; otherwise abstain with no fallback. FH and FG retain the same x's but use the expansion with most frames and lexicographic tie-breaking. Replace only when the word has exactly one occurrence of a registered letter. Freeze all predictions and regenerate before querying the other two files. Score only if both have a unique, pure, identical center at that address.

| Split | Forecast slots | Scorable | Longer | Admissible | H changes | H breaks an agreement |
|---|---:|---:|---:|---:|---:|---:|
| ZL0 | 2,128 | 1,453 | 1 | 0 | 191 | 184 |
| ZL1 | 2,229 | 1,525 | 0 | 0 | 674 | 653 |
| IT0 | 2,869 | 1,471 | 13 | 1 | 176 | 158 |
| IT1 | 3,062 | 1,541 | 9 | 0 | 672 | 631 |
| RF0 | 2,876 | 1,472 | 0 | 0 | 187 | 171 |
| RF1 | 3,079 | 1,519 | 0 | 0 | 672 | 631 |

Admissible means one replacement of one position with 2–4 letters excluding the original letter, before requiring training support. All changes on scorable slots were errors. Of those, only the subset in the final column removes a previously correct answer. Identical accuracy under a frequency control need not mean identical predictions.

The screen required at least 50 longer and 30 admissible occurrences in **each** split. Neither was reached in any split. The remaining screens require at least two registered letters, at least ten correct changes and no more errors than correct changes, recovery of at least one fifth of admissible cases, net gain above the corresponding frequency control, positive gain after removing any one comparable folio and at least 12 nonzero folio gains with a one-sided fair-sign tail ≤1/200. Net gain is correct changes minus lost agreements. These secondary calculations cannot turn an underpowered comparison into a qualified test.

## Reproduction

Keep the pinned C120 and C107 sibling code. Use local files and dependencies as in C120; assertions on. From this directory:

```sh
sha256sum -c SHA256SUMS
python3 -I -B expand.py --toys
python3 -I -B expand.py --aggregates
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B expand.py "$IVTFF_DIR"
```

The primary run checked 714 small exact-tail cases and toy substitutions, empty, tied and conflicting cases. A separately implemented run matched all three records byte for byte. The research runs used verified input bytes in memory. The combined offline adaptation was exercised in memory for artificial and aggregate checks, not separately launched from the packaged directory with original files.

The LF-terminated, compact ASCII JSON lines in expected.jsonl are dictionaries keyed by file and training parity:

1. Vocabulary size, eligible slots and their distinct centers and folios, vocabulary and slot hashes, N, number of substrings, all candidates and lengthening candidates, and the candidate-count table hash.
2. H and G dictionary sizes, rational ranking hash, hashes of H/FH/G/FG tables, and joint prediction hash.
3. Counts of unchanged / longer / other different / missing / multiple / impure / disagreeing reference pairs (missing takes priority, then multiple, then impure), answer hash, seven opportunity counts, four score rows and H/G gate flags. Opportunity counts are length difference 1–3, one substitution, admissible, in training, m≥3, and relaxed per-letter oracle ceilings for admissible and m≥3. Score rows are [correct changes, incorrect changes, broken agreements, net, distinct correct inputs, changed folios, positive and nonzero folios, sign numerator and denominator, minimum net after dropping a comparable folio, ordered-net digest].

No original words, images, maps or slot-level predictions are included. Folds and transcriptions are not independent replications.
