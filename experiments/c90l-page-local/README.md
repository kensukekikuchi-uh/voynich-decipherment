# C90-L | Which parts of a word matter for its position on a page?

**Result.** When intact words of equal length and identical first and last units trade places on the same transcribed face, the original placement has lower expected prediction cost. The combined difference passed in the three grouped MS transcriptions and both known-text controls. Every one of the 13 eligible quire sums favored the original in each grouped version. The two components by themselves each missed the size threshold on those transcriptions. No word meaning, writer, language or direction follows from this result.

| Target | Classes | Positions | Expected changes | Total | Left term | Right term | Positive groups |
|:--|--:|--:|--:|--:|--:|--:|--:|
| ZLGN+ | 916 | 4013 | 2324.72 | 0.07264 | 0.04098 | 0.03166 | 13/13 |
| ITGN+ | 1292 | 5888 | 3481.91 | 0.08509 | 0.04623 | 0.03886 | 13/13 |
| RFGN+ | 1234 | 5460 | 3190.79 | 0.08787 | 0.04495 | 0.04292 | 13/13 |
| MA | 407 | 1471 | 648.99 | 0.43487 | 0.21449 | 0.22039 | 32/32 |
| GA | 713 | 1826 | 914.14 | 0.13558 | 0.08559 | 0.04999 | 59/75 |

Costs are excess bits for the shuffled placement per **expected position occupied by a different word**. This is a ratio of expectations, not the average over nontrivial permutations, and not bits per character. Repeated word instances are distinct when assigning them to slots. This is a follow-up on familiar samples. The three transcriptions are not three independent witnesses.

## Design

The order-three model is trained on disjoint runs using the C79 split. Use every eligible test run at least 16 units long in the retained inventory, including runs observed in training. Only internal words at least three units long can move. Treat external markers and the separator as fixed. Group internal positions by quire and face, word length and first and last unit. A class must have at least two different spellings. For written controls, the fixed text group substitutes for a face; it is not a physical page. The secondary mode drops the face restriction. The main result requires the first mode, grouped units, combined cost.

Every assignment preserves all word lengths, the bag of words, each boundary's last and first units and all pooled counts through three-grams. A four-gram can change its pooled contribution only across a boundary. For each slot and candidate word, the two variable terms are predicting the next word's first unit from the candidate's last two units plus separator (left term), and the candidate's second unit from the preceding last unit, separator and candidate's first unit (right term). The model backs off recursively with weight eight and uses 1/65536-bit ceilings. All terms depending only on a slot or only on a word cancel in sums. Neighbors can change simultaneously because endpoints are fixed.

In a class of n occurrences with counts f, expected changes are d = n − sum(f²)/n. For cost matrix A, the uniform permutation mean minus original is D = sum(A)/n − trace(A); its variance is sum((n² Aij − n rowSum_i − n colSum_j + sum(A))²) / (n⁴(n−1)). Recompute the variance for the summed matrix rather than adding component variances. Add D and variances over independently permuted classes. For every target and mode, cycling all classes at once reproduced the matrix cost difference from complete runs and left both lower-order scores tied. Toy permutations also verified the fractions directly.

Eligibility requires total d at least 100, positive variance and at least 12 nonzero group sums. Require positive total D, a strictly positive total after dropping any one group, at least 0.05 bit per expected change and a one-sided group sign tail at most 1/200 (drop tied groups). The three grouped MS versions and both written controls must pass. For the MS the nominal tail was 1/8192 in each. Quire independence and exchangeability are not established. Line position, immediate copying, layout and local subject matter can still differ.

## Inputs and offline replay

Use a private directory with authorized copies. Do not redistribute the texts.

- [Three pinned MS transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) (the same manuscript, not independent corpora): place ZL3b-n.txt at the root of INPUTS, IT2a-n.txt under structure/ and RF1b-er.txt under calendar/. Source-specific signs and transcription conventions are not asserted to be authorial.
- [Promptuarium medicinae](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm), Magdeburg 1483, Seidensticker edition, hosted by Gießen. Personal, research, non-commercial use only. Keep the full header. HTML wrapping can vary, but the preformatted witness and parsed sequences must match.
- [Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0), [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data). Pinned checks of the source and parsed divisions are in the script.

Python 3.12 standard library, assertions enabled; Bash in this directory. No network or file writes.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B local90.py "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

Three compact JSON lines: (1) synthetic checks and target exposure, with two modes per target (class count, positions, largest size, d and position digest); (2) three prior C79 digests and fitted baseline receipts; (3) cycle difference, class digest and three series per mode (total, left, right). A series is [D, variance, positive, zero, negative, upper numerator, denominator, least leave-one-out D, pass]. D, variance and d use arbitrary-precision rational pairs. Output keys and ordered arrays are canonical; avoid parsing large integers as doubles.

Two implementations agreed byte-for-byte after excluding independent toy wrappers on line 1. All 22 component sums and 66 tests were recomputed from the aggregate file. The staged computation used the five pinned sources in RAM. The offline wrapper substitutes recorded digests for the first two acknowledgements and local inputs for that adapter. It passed compilation and receipt checks, not a fresh run on a local archive. No original text, individual candidates or keyed predictions are distributed.

SHA-256 of the protocol, primary manifests and separate comparison manifest:
```
0ec0a921c11bedcea81ff6f7759ac30ada9f63771e3e1675800cd4e4c3434f3b
91089d6572c20b552caf3dd1d550b947cc09785d13c7583016f3335a6f3b7f89
af22f96378cc90a00d9e33b226b391be5e906978238f5b027585e91992e24bd2
3223866835274484a580d3a52c2283f0201b36980e8b00d2615c81282e0df130
7f8dd70ee46d2e6b2583990c17869207557656e7cea6ac2fabe89c84ea081be7
```
