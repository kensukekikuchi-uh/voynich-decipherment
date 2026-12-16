# C84-T | All-key exclusion for one order-three branch

**No allowed mapping on this branch can beat the manuscript's direct model.** The lower bound is 3,525,482,931 units against a direct cost of 3,149,012,472. Even the bound costs **0.34921 bit more per position**. There is no claim that it is attainable.

| Bound after | Integer units (1/65,536 bit) |
| --- | ---: |
| C82-Q, prior single-variable redistribution | 2,556,186,715 |
| First triple stage | 2,849,649,349 |
| Following pair stage | 3,254,538,373 |
| First full round | 3,322,970,222 |
| Eighth full round | 3,525,482,931 |

The crossing at the pair stage is cumulative. This is not a test of pair-only redistribution. Neither the earlier inconclusive lower bound nor the eight iterations count as separate samples.

## Scope

This is a diagnostic on **one** previously studied branch, GZLG+ U of C61-L. The [G reference](https://hdl.handle.net/21.11113/4gssq.0) is Grimmelshausen's *Simplicissimus*, Borcherdt edition, [TextGrid metadata](https://textgridrep.de/browse/4gss0.0), first three books, 92,845 retained words. [ZL3b-n.txt](https://github.com/tobrien6/voynich-manuscript-research/blob/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw/ZL3b-n.txt) supplies ZL P0 words, G grouped units in forward order, training on odd B, evaluating even B. U contains the 2,400 held word occurrences of length at least two not in training and using only the 30 training symbols; 16,450 positions including one terminal event per word. Neither the other branches nor a natural-language prior is adjudicated.

The target words are held out of the **direct** model. We give the outside model every advantage: any of 26^30 functions, many-to-one allowed, no key cost, and even context-independent alias probabilities chosen *after seeing the target*. One source unit always emits one reference letter. Among inputs sharing a letter, the optimal proportions are their observed frequencies normalized within the group. The proof does not extend to deletions, multi-letter codes, changed boundaries, a different reference, context-dependent aliasing, or any language in general.

## What was proved

The replay starts from C78-L2 and C82-Q on these very inputs. Their local lower bounds on true continuous negative log-likelihood use directed rounding and incorporate the target-informed alias optimum. They share the assignments of symbols appearing in a three-unit history and a selected next symbol. Here we reuse their final factors and strengthen the **consistency** of their minima.

A factor has up to four distinct input variables. For every nonempty subset of at most three variables contained in at least two factors, form a shared face. There are 311 qualifying triples, 198 pairs and 28 singletons. For each assignment to a face, calculate each participating factor's minimum on that slice and sum them to b. If d factors participate, set their target slice minima to floor(b/d), plus one for the first b mod d in original order. Add the difference between each target and previous slice minimum to that entire slice.

For every full key these shifts cancel exactly. The factors stay nonnegative, and the sum of the participating factor minima cannot decrease: each new slice minimum is monotone in b and all achieve their minimum at a common minimizing assignment. The sum of unrestricted factor minima is therefore a valid global lower bound at every step. All eight rounds take triples, pairs and then singletons, alternating the within-size order. The final bound exceeds even the sum of the separately rounded-up direct costs.

## Replay

Python 3 with NumPy, assertions on, one CPU. Supply authorized copies of the two files above, not a tree of unrelated transcriptions. In this directory, Bash:

```bash
set -o pipefail
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B faces84.py "$ZL_FILE" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

No network or file writes. The first JSON line records synthetic checks and face memberships by digest. The second verifies the prior direct costs and all C78 and C82 results by digest. The third records prior sum, eight rounds of three totals apiece, final bound and the strict comparison. Offline replay reproduces all 996 bytes from the two authorized inputs. The original three stages were frozen before advancing; the combined script enforces the same checks automatically. Small-domain tests checked 66,896 assignment-level conservation cases, including permuted axes and integer width promotion. A separate implementation matched all 24 totals. No source texts, keys or actual potential arrays are included.

Rule, pretest, replay, score and comparison manifest SHA-256:
```
1ae34f622b2af1cd37d56539631375c43c4c28cb0f786a20a3785f20d6d4ed4b
e1b2d0ae27b91f627a81a26677e35d8def58e7cd9b1bbea6344e0aa68a8a1cc9
c5cd1eec9077c9a421b49c345b3a27d80773b764784c87095b2f42cddf301a51
29fba7dd921626f2b8d6119260262937fcaa5d577388781958082ad469c73cb0
a29c1b03abee11859ddd6de3aec3cd528552b50109fd2e4d46ca3783ef316d3e
```
