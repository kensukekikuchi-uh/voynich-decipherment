# C116-D | Token dictionaries that actually cover every constrained spelling

For the three [C107](../c107-budgets/) transcriptions separately, **a within-line separator loss budget of 10% suffices** for literal coverage with three small dictionaries. Two independent searches found different constructions and each passed this threshold in all three cases. C107 already ruled out a 3% hard cap. We bracket the minimum below; we have not identified a key or read any text.

## Bounds

| Version | Observed groups N | Nonempty rows R | L | Primary C / D | Independent C / D | Lower bound | Attained rate (primary / independent) |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL | 31,585 | 3,885 | 1,875 | 2,142 / 2,213 | 2,111 / 2,223 | 6.340% | 7.398% / 7.429% |
| IT | 33,455 | 3,884 | 2,437 | 2,788 / 2,917 | 2,709 / 2,862 | 7.614% | 8.979% / 8.824% |
| RF | 33,002 | 3,885 | 2,611 | 2,987 / 3,132 | 2,904 / 3,102 | 8.229% | 9.712% / 9.628% |

Percentages are rounded for display only. We tested 3%, 5%, 7.5%, 8%, 9% and 10% using integer comparisons. The only undecided cases on that grid are 8% on IT and 9% on RF. Neither the fitted dictionaries nor the three transcriptions are independent samples.

## What counts as a deletion?

We reuse C107's W population, including the original purity rules, on P0 rows. A token is either one entry from U or one concatenation of a prefix in P and a suffix in S. Each role has at most 156 different spellings. The empty string can use one slot in each of P and S, never in U; no whole token may be empty. Roles may overlap. Every pure observed spelling must equal a concatenation of tokens, with no insertion, exception or cross-row join. Every impure observed group is charged one unconstrained token, **not** reconstructed. Those groups still count toward N.

Let t(w) be the fewest tokens needed for w under the specific dictionary, and n(w) its multiplicity. Then C counts occurrences needing multiple tokens and D counts lost separators:

    C = sum n(w) [t(w)>1] ; D = sum n(w) (t(w)-1).

C107's rigorously bounded W shortfall L is imported, not re-estimated: L ≤ C ≤ D. A row with k observed groups and d deletions started with k+d tokens and k+d−1 separators. Across nonempty rows there were N−R+D eligible separators. Thus L/(N−R+L) is a lower bound; D/(N−R+D) is an achieved upper bound. This sharper denominator replaces the conservative N+D denominator of C107 for this fixed, within-line question only.

## Construction and checks

The primary search rounds a fractional solution of the C107 LP to seed P and S, alternately reselects pieces by weighted marginal coverage and fills the residual single-token role. It tests promising seeds with alphabet coverage guaranteed, adds entries by a one-new-token marginal improvement and tries local exchanges. Floating-point optimization and shortlists are **only heuristics** for proposing dictionaries. After each completed search the verifier checks the literal role sizes, spelling restrictions and coverage. For every distinct spelling it constructs the full product and runs a shortest-path DP on prefixes; separately it checks permitted splits directly by a suffix DP, reconstructs the path and verifies the concatenated string. Both counts must agree exactly. The independent implementation had the same fixed inputs and requirements, not the same seed, path or dictionary. Its count histograms and digests are recorded for comparison. No physical separation marks, unknown group contents, or historical erasures are inferred.

This is a deliberately permissive, in-sample coverage test motivated by [Greshko's Naibbe cipher](https://doi.org/10.1080/01611194.2025.2566408). The paper models resemblance, not a decipherment; the author's [code](https://github.com/greshko/naibbe-cipher/tree/5145f526b52741a6dca14201147f687e62c7162e) uses 0.03 as a probability, not a hard cap. We neither enforce its detailed key structure nor claim these constructions are realizations of that generator.

## Replay

Run in this directory with Python 3.12, NumPy 2.3.5 and SciPy 1.17.0 (HiGHS); do not disable assertions. The sibling C107 tool is required even for toys, and its bytes are pinned in construct.py. For a fresh search use the local files named in C107: ZL3b-n.txt, IT2a-n.txt and RF1b-er.txt. No network or output files are needed.

```sh
sha256sum -c SHA256SUMS
python3 -I -B construct.py --toys
python3 -I -B construct.py --aggregates
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B construct.py "$IVTFF_DIR"
```

The small checks include 2,560 word/dictionary cases with 9,728 possible segmentations, empty pieces and rows, and exact threshold ties. The aggregate mode also checks the two stored count vectors, histograms and grid results, not their hidden dictionaries. Full search reconstructs and validates fresh **primary** dictionaries; solver ties can change witnesses. A failed reconstruction would not establish impossibility. The full calculation used the verified raw bytes in memory; the offline entry point was tested with synthetic and aggregate checks, not a second disk copy of those inputs.

The three records of expected.jsonl are the input inventory, the primary results and the independent results. The inventory gives the C107 pre-digest and, by version, [N, R, N−R, pure occurrences, pure forms, alphabet size, maximum length, distinct substrings including empty, their sorted-list digest]. Each result row gives [L, |U|, |P|, |S|, empty P present, empty S present, distinct nonempty tokens, C, D, pure occurrences by t starting at 1, excluded grid flags, attained grid flags, sorted role digest, sorted form/minimum-count digest]. Digests use compact sorted-key ASCII JSON with a final LF. No raw transcription, role entries, or word-by-word paths are included.
