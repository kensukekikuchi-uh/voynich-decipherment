# C83-M | A two-by-two boundary rule captures part, not most, of the order contrast

**Result.** A rule chosen from training counts alone retained 41–46% of the order-two contact margin on eligible grouped-unit runs. All 13 quire sums were positive per rendering. None reached the requirement of more than half the full margin with stability under removal of any one quire. This contrasts two arrangements of the same transcribed words. It is neither a decipherment nor a prediction of the historical script's reading direction.

| Target | Reversals | Full d2 | Singleton dS | Subset dB | dB/d2 |
|:---|---:|---:|---:|---:|---:|
| ZLGN+ | 1598 | 220865591 | 87798620 | 101293335 | 45.86% |
| ITGN+ | 1707 | 334896037 | 115648734 | 137600688 | 41.09% |
| RFGN+ | 1729 | 318364586 | 114419790 | 135432702 | 42.54% |
| MA | 1021 | 24675882 | 806544 | 3276240 | 13.28% |
| GA | 2385 | 89137727 | 16991940 | 9344985 | 10.48% |

The middle columns use units of 1/65,536 bit. MA and GA are known-text controls under the same order manipulation. The aim is not to impose a large binary fraction on ordinary writing. R and P are alternative segmentations, not extra documents. The subset can differ between renderings. It maximizes training excess, not held-out code-length contrast. This result does not upper-bound every possible binary classifier.

## Design

Use the C79-W contrast, with the same training sequences and held-out runs. For MS408 use odd B labels for training and even B for comparison. Each held sequence contains at least 16 ranked units, occurs outside the training sequence set, and uses only the retained alphabet. Reverse the interior words between fixed first and last words in a run of at least four words. Exclude unchanged or previously seen reverse sequences. The spelling and the word multiset do not change. With a fixed boundary marker between words, the entire order-two difference (reverse cost minus observed cost) comes from predicting each new initial unit from the preceding final unit and boundary marker. The checks also reproduce all earlier order contrasts, not just this one.

Form training contact counts C(a,b) and row/column totals R,S with grand total N. Select a non-empty subset X of the twelve most frequent final units. For each X, include initial b in Y iff N C(X,b) > R(X) S(b). Maximize the sum of the positive differences over b. S1 restricts X to one item; B1 permits all masks. Break ties by first mask. Train two binary conditional probabilities with add-one smoothing. Round each negative base-two log up to the next integer in scaled units. The reversal preserves both margins, so the binary cost difference is exactly the change of the (1,1) count multiplied by the cross-difference of the four costs. The same identity does **not** generally hold after filtering individual contacts for novelty; the latter report counts only.

The preregistered gate also requires at least 100 pairs and 100 changed four-grams, 12 nonzero groups, a positive sum after omitting any group, a one-sided sign tail at most 1/200, and a mean at least 0.05 bit per changed four-gram. The sign calculation is descriptive under group sign exchangeability, not a proof that quires are independent. B1 passed this gate for all three grouped renderings but the additional half-margin requirement failed. Within-run writing geometry, transcription rules and repeated material are not controlled away.

## Inputs and offline replay

Use a private directory with authorized copies. Do not redistribute the texts.

- [Three pinned MS transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) (the same manuscript, not independent corpora): place ZL3b-n.txt at the root of INPUTS, IT2a-n.txt under structure/ and RF1b-er.txt under calendar/. Source-specific signs and transcription conventions are not asserted to be authorial.
- [Promptuarium medicinae](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm), Magdeburg 1483, Seidensticker edition, hosted by Gießen. Personal, research, non-commercial use only. Keep the full header. HTML wrapping can vary, but the preformatted witness and parsed sequences must match.
- [Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0), [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data). Pinned checks of the source and parsed divisions are in the script.

Python 3.12 standard library, assertions enabled; Bash in this directory. No network or file writes.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B binary83.py "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

The three JSON lines are the synthetic checks and input digests, the prior digests and training-only choices, and the aggregate held-out results. Each score record lists a per-pair row digest, two five-integer totals (cost contrast, observed and reversed 11 counts, then unseen-pair 11 counts), and seven series: d2, dS, dB, 2dS−d2, 2dB−d2, d2−dS, d2−dB. Series list positive/tied/negative pairs, then positive/tied/negative groups, sum, minimum leave-one-group-out sum, sign numerator and denominator, gate. No texts, literal assignments, per-position results or raw matrices are included. Byte replay reproduced 13,517 bytes. A separate implementation matched the choices, cost signatures, held-out series and gates; a tuple/list checkpoint comparison was fixed before that implementation's training, without changing its input.

Protocol, primary stages and comparison SHA-256:
```
fddd3bc96fc6916e6105eb27aabcbb09d2b8eaa4bc745bd3f5917923fdd6c442
f56849e0f2bf3e0fa070cf156264547b8c74b5e848c775e0c5be176a6972120d
7448e0ba0d2b140ee7f14d8ab88ff0b6a7fdb81de0e54ac4029c8c596944fdcd
683e2c6562d1a9635efc6d18f87e3a23e8eedc9e65946da4f124c82415229f60
7754f9cda91e39268ec493e068e06363922fe2b700a9bc7bc2941c04f1d857db
```
