# C110-N | Removing unsupported spellings from the token-budget test

The [C107](../c107-budgets/) test still excludes a deterministic 3% cap if **only spellings also recorded in both other transcriptions** are constrained. Requiring support from just one other transcription also excludes 5%, narrowly for IT. These are sensitivity tests on the same manuscript, not three independent observations.

## Which occurrences are constrained?

Use the same input digests, P0 records, pure groups, token assumptions and bounds as C107. For one spelling in one exact (face, locus) string pair, let c be its multiplicity in the base transcription, a and b its multiplicities in the others. An absent row counts as zero. Keep min(c,max(a,b)) for D (primary) and min(c,a,b) for S. Order within a row does not matter. There is no assumption of a unique physical alignment. This is corroboration of a recorded spelling, not proof of a correct reading.

All other groups, including impure ones, have zero cost, while the denominator N still counts *all* observed groups in the base transcription. The three S spelling histograms are identical: one relaxation, three denominators. D is not a pooled histogram.

| Filter | Base | Constrained occurrences | Distinct spellings | N | L | L / (N + L) |
|---|---|---:|---:|---:|---:|---:|
| D | ZL | 27,883 | 5,748 | 31,585 | 1,700 | 5.1074% |
| D | IT | 29,617 | 5,873 | 33,455 | 1,761 | 5.0006% |
| D | RF | 29,960 | 6,096 | 33,002 | 1,916 | 5.4871% |
| S | ZL | 25,642 | 5,054 | 31,585 | 1,291 | 3.9269% |
| S | IT | 25,642 | 5,054 | 33,455 | 1,291 | 3.7155% |
| S | RF | 25,642 | 5,054 | 33,002 | 1,291 | 3.7646% |

## Proof and limits

Apply C107-B with all splits, occurrence weights, 156 slots per role and exact integer primal/dual feasibility checks. L lower-bounds constrained occurrences that require more than a single generated token. Each needs at least one deleted boundary. At d deletions there were N+d tokens, hence at most N+d eligible within-line boundaries, so d/(N+d) ≥ L/(N+L). For ITD, 100L − 5(N+L) = 20, or only 0.20 deletion above that comparison at N+L. The S bound does not settle the 5% question.

A hard cap is not a probability. With independent 0.03 deletion probability, C107-C's monotone binomial bound at n=N+L, k=L is below 1/200 for every row; even the largest such upper tail (ITS) is below 2.455×10⁻¹⁴. This is a bound for that generative operation, not a p-value for the manuscript or evidence against statistical imitation. Do not multiply the tails.

## Replay

Use the [C107 inputs and environment](../c107-budgets/README.md) and keep its pinned necessary.py in place. No downloads or raw data in this package. From this directory run:

```
sha256sum -c SHA256SUMS
python3 -I -B corroboration.py --toys
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B corroboration.py "$IVTFF_DIR"
```

expected.jsonl contains (1) the earlier input digest and six row/multiplicity/incidence summaries; (2) the primary and (3) the nonauthor's outputs. Each output consists of four C107-B envelope records and six [N,L,excludes3,excludes5,tail≤1/200] decisions. The envelope for S uses the largest N; decisions use the original denominators. Different solver witnesses are allowed. All integer intervals must be no wider than 0.01, overlap, and agree on the ceilings and decisions. The independent checks are computational replications on the same sources. No physical glyph, segmentation, language or meaning is inferred.
