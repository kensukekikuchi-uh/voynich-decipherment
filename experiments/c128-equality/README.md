# C128-E | A spacing fit and a fixed spelling fit are different

In the [8 September rooster example, post 834](https://voynich.ninja/thread-4746-page-84.html), accounting for all 361 target letters while giving each repeated source character an unchanged spelling is possible **only with looser gap fits than the closest one**. The unique placement with squared gap error 106 supports at most six of the eight repeated pairs simultaneously, even without an effective upper length limit. The three placements with at most two absolute gap errors of 5 or more also support at most six pairs each. The least squared gap error permitting all eight is 361. These are tests of a specified emission model, not the author's full hypothesis.

| Max letters per non-marker | Length-feasible choices | Most pairs simultaneous | Choices with all eight |
|---:|---:|---:|---:|
| 6 | 2 | 1 | 0 |
| 8 | 10 | 5 | 0 |
| 12 | 150 | 7 | 0 |
| 361 (unrestricted) | 2,686 | 8 | 228 |

Of those 228, 50 have exactly four canonical markers. None of the 228 has been established as an actual reading. The unrestricted setting permits very long segments and short ambiguous ones. It does not imply that a conventional codebook works.

## Method

Take the exact two inputs of C126-B. Choose eight of the fifteen possible spans in order, with each marker allowed its own spelling. Remove the selected marker spans and their source counterparts to make nine gaps. The other 64 source occurrences are 48 singletons and eight distinct pairs. Fill all gaps without insertion, deletion or reordering. A source occurrence emits 1 to W contiguous letters. Distinct source symbols may emit identical strings, share prefixes and collide with markers. There are no word-boundary constraints. Squared error S uses the nine residuals e−5h from C126.

For each pairing constraint, candidate identical substrings must fit the free space between already fixed neighbors in each gap. If both occurrences lie in the same free span, the intervening region must also fit. Recursively enforce one pair for each possible shared substring and placement, or decline to constrain it. Prune by the number of remaining individually feasible pairs. A skipped pair is free, not forced unequal. The resulting upper bound is valid because further constraints can only remove choices. Direct reconstruction checks a witness at each recorded optimum. This computes an exact maximum, not a count of all partitions.

## Replay

With Python 3 and NumPy and the verified C126 sibling directory, from this directory, offline:

```sh
sha256sum -c SHA256SUMS
python -B repeats.py --toys
python -B repeats.py --aggregates
python -B repeats.py LOCAL_TWO_LINES
```

The input format is identical to C126-B. The first two CLI paths were smoke-tested in memory. Synthetic checks used 840 small cases and 15,287 explicit partitions. A separate implementation agreed on all 2,848 length-feasible choice/width cases. Registration SHA-256 `069f6813c7356cbcbd450a154e770ed4bcb3abdf50beaadc3990e979e947f9e5`, comparison `37e55b3d4a16ed893af97e9652f9e9983ebedd6897187aac59d49495645023bf`.

Expected JSONL line 1: C126 preflight and residual-list digests, first-appearance ID ledger digest, counts of single and double types, digest of the ordered [four-canonical flag,S,number of absolute residuals ≥5,length flags] ledger, length-feasible totals. Line 2: digest of the ordered 6,435 × 4 maximum scores and aggregate tables. A all, B exactly four canonical, O unrestricted by fit, T at most two large errors, S squared sum 106. Each width row is [choices including length failures,histogram for −1 (impossible),0,…,8,maximum,number attaining a nonnegative maximum,least S among maxima or −1]. No raw text, positions or solutions are included.
