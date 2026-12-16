# C87-X | Exchanging intact words with all nearest contacts fixed

**Result.** The two one-sided tests each failed the joint criterion. In the grouped transcription all six rates favored the original order, and the German controls passed. But IT missed the sign criterion on both sides, and ZL missed it on the left. The joint-flank diagnostic S passed for all three grouped transcriptions and both controls. It was not the primary test.

| Target | L pairs, Δ4 | L rate, +groups | R pairs, Δ4 | R rate, +groups | S pairs, Δ4 | S rate, +groups |
|:--|--:|--:|--:|--:|--:|--:|
| ZLGN+ | 3809, 6101 | 0.0968, 11/13* | 3485, 5419 | 0.1109, 13/13 | 3229, 5460 | 0.1086, 13/13 |
| ITGN+ | 5554, 9492 | 0.1134, 11/13* | 5147, 8402 | 0.0967, 11/13* | 4695, 8450 | 0.0970, 12/13 |
| RFGN+ | 5203, 8869 | 0.1172, 12/13 | 4856, 7867 | 0.1412, 13/13 | 4371, 7874 | 0.1260, 13/13 |
| MA | 2074, 5424 | 0.3811, 32/32 | 1398, 3375 | 0.2612, 32/32 | 1299, 3328 | 0.2868, 31/32 |
| GA | 4564, 10015 | 0.2060, 70/75 | 2897, 7083 | 0.1273, 63/75 | 2863, 6972 | 0.1682, 68/75 |

Δ4 is the sum of the positive parts of the original minus the swapped four-gram multisets, *pooling the two runs within each pair before taking positive parts*. Rates are bits of extra order-three cost per changed four-gram; positive favors the recorded order. An asterisk marks failure: 11 positive and 2 negative quire sums give a nominal sign tail of 92/8192, above 1/200. Group counts are not a guarantee of exchangeability. The three transcriptions do not constitute independent manuscripts. This is a follow-up on familiar data, not a fresh blind reading.

## Design

Use the C79 training split and test runs, including runs with fewer than four words. Only internal words can move. Keep all words intact. Let b be the preceding word's final unit, c and e the movable word's first and last units, and f the following word's first unit. Within a group match by (b,e) for L, (c,f) for R, and (c,e) for S. In original run and word order, pair the first half to the last half in sequence, skipping an odd center. Reject in order: the same run; identical words; a swapped run shorter than 16 units; a swapped run already seen in training. Do not rematch. Each substitution starts from the unmodified runs. Equal length is an additional diagnostic, never a substitute for the full test.

Each pair preserves the combined multiset of words, all directed last-to-first contacts and every one-, two- and three-gram count. Hence costs at orders one and two tie exactly. At order three the only possible differences across a separator are the predictions of a first unit from the preceding last two units and separator (left component), and of a second unit from the preceding final, separator and first unit (right component). A one-unit word uses the exterior separator or run boundary where needed. L isolates the left component and R the right; S can change both. These are different pair selections, so their rates cannot be subtracted to isolate a mechanism. The script verifies the decomposition, the ties and the held-input constraints. It uses observed order as the baseline, add-one unigrams, suffix backoff mass eight and per-event costs rounded up in 1/65536 bit.

Each gate requires ≥100 pairs, ≥100 changed four-grams, ≥12 nonzero groups, a positive sum even after removing any one group, a nominal one-sided group sign tail ≤1/200 and ≥0.05 bit per changed four-gram. Both all-pair flank conditions must each pass for all three grouped transcriptions and both controls. The comparison does not hold topic or position on the physical page fixed; overlapping pairs and differences between scribes can affect it. It assigns no reading direction, sounds, meanings or language.

## Inputs and offline replay

Use a private directory with authorized copies. Do not redistribute the texts.

- [Three pinned MS transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) (the same manuscript, not independent corpora): place ZL3b-n.txt at the root of INPUTS, IT2a-n.txt under structure/ and RF1b-er.txt under calendar/. Source-specific signs and transcription conventions are not asserted to be authorial.
- [Promptuarium medicinae](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm), Magdeburg 1483, Seidensticker edition, hosted by Gießen. Personal, research, non-commercial use only. Keep the full header. HTML wrapping can vary, but the preformatted witness and parsed sequences must match.
- [Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0), [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data). Pinned checks of the source and parsed divisions are in the script.

Python 3.12 standard library, assertions enabled; Bash in this directory. No network or file writes.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B swap87.py "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

The three lines give (1) toy tests and the exposure by target, (2) three C79 checksums and (3) aggregate contrasts. In (1), each target stores the previous position digest, number of movable words and three rows L/R/S. Each row holds number of classes, initial pairs, four exclusions, retained pairs and Δ4, same-length retained pairs and Δ4, and a receipt digest. In (3), each L/R/S row has all-pair and same-length summaries. Each summary includes a receipt digest and three series (total, left, right); a series contains positive/zero/negative pair counts and a group record [positive, zero, negative, integer sum, minimum leave-one-group-out sum, sign-tail numerator, denominator, passed]. Integers can exceed safe JavaScript numeric precision.

The independent code matched the common input block, all three legacy receipts and the unmodified score bytes (33 position digests and 198 series). The offline wrapper replaces two interactive hash comparisons with the frozen values. A RAM-only adapter supplied the pinned inputs on one CPU and reproduced all 20,150 expected bytes.

SHA-256 of protocol, three stage manifests, independent comparison manifest:
```
3ee0d54c83ce7cab21f451a996fb97a04deca7de404fc177b2efcaae25995524
301507fa6a3bc40392b72acf59cc0eb25983dd03ad7d4969e50a710cfa7734aa
58b01a14a4b70833986c9257b70902926a393c8ded280c58bc466a4d4898622a
ef55d7fb8fdacd7676f369373fc2bbb70c658173cc256075a9f382c378a2c78d
f244cef3a3eeb82a02e9b18546d5a213749030164e8464df41d37ba20d1a4a19
```
