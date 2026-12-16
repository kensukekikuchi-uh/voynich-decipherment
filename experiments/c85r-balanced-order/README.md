# C85-R | Reversing the interior words while holding a binary boundary rule fixed

**Result.** The order-three model preferred the transcribed order even on reversals that keep the complete 2×2 contact table from C83-M unchanged. Both known-text controls and all three grouped renderings passed the primary gate. A finer order-two model also passed for all three renderings. Only RF passed the incremental test there. The binary rule alone is inadequate; a distinctly longer-context or semantic explanation is not established.

| Target | Pairs | Changed four-grams | d2 | d3 | d3−d2 | Positive d3 groups |
|:---|---:|---:|---:|---:|---:|---:|
| ZLGN+ | 719 | 4605 | 0.1198 | 0.1702 | 0.0503 | 13/13 |
| ITGN+ | 625 | 5725 | 0.1388 | 0.1895 | 0.0506 | 13/13 |
| RFGN+ | 672 | 5686 | 0.1441 | 0.2262 | 0.0821 | 13/13 |
| MA | 429 | 4791 | 0.0303 | 0.2695 | 0.2392 | 32/32 |
| GA | 1018 | 12081 | 0.0401 | 0.1728 | 0.1327 | 74/75 |

The table is for T0 only. Units: bits per changed four-gram. Sums and differences were computed before rounding the displayed rates. ZL, IT and RF are alternative renderings of the same MS; MA and GA use separate German text controls. This is a new restriction of the C79-W sample, not new blind material.

## Design

Keep the first and last word of each eligible test run fixed. Reverse the intervening words without changing any spelling. Use runs of at least 16 retained units and at least four words. Exclude unchanged reversals and runs whose original or reversed sequence occurs in training. For the manuscript use odd B labels to train, even B to test, and Q labels to group. Given the training-only B1 rule, classify each adjacent-word contact by membership of the preceding final and following initial in its two selected subsets. Both margins are fixed. T0 requires the (1,1) count to agree; assert equality of all four cells. T+ and T− have greater and smaller observed counts respectively.

The predictive costs use the previous j units at order j. Start with add-one symbol frequencies, back off to the suffix distribution with mass eight at each step, and round up each event cost in multiples of 1/65536 bit. Subtract the observed cost from the reversed cost. At order two, only predicting the initial from the previous final and separator contributes. At order three, a further unit on either side can matter. The paired difference d3−d2 is a difference of contrasts, not a likelihood or a causal effect.

Require at least 100 pairs, 100 changed four-grams (positive multiset difference), 12 nonzero groups, a positive sum after removing any group, a one-sided group sign tail at most 1/200 and at least 0.05 bit per changed four-gram. The sign comparison assumes sign exchangeability; physical group independence is unproved. ZL and IT each miss the increment gate despite a mean just above 0.05: only 10 and 11 of 13 groups are positive.

Diagnostic TN cancels the common directed whole-word pair multiset of the two orders. Keep T0 only when something remains and every remaining pair is absent in either direction in training. Of the three grouped versions only RF passes d3 there. MA has only 28 TN pairs, so the diagnostic lacks a complete calibration. This test does not control all detailed contacts, writing geometry, or within-source repetitions; it assigns no language, sounds or meanings.

## Inputs and offline replay

Use a private directory with authorized copies. Do not redistribute the texts.

- [Three pinned MS transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) (the same manuscript, not independent corpora): place ZL3b-n.txt at the root of INPUTS, IT2a-n.txt under structure/ and RF1b-er.txt under calendar/. Source-specific signs and transcription conventions are not asserted to be authorial.
- [Promptuarium medicinae](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm), Magdeburg 1483, Seidensticker edition, hosted by Gießen. Personal, research, non-commercial use only. Keep the full header. HTML wrapping can vary, but the preformatted witness and parsed sequences must match.
- [Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0), [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data). Pinned checks of the source and parsed divisions are in the script.

Python 3.12 standard library, assertions enabled; Bash in this directory. No network or file writes.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B strata85.py "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

The three lines give (1) toy checks, input and stratum summaries, (2) earlier replay digests, and (3) aggregate scores. Strata are T0, T+, T−, TN, TW (all W). Each input stratum has pair count, number of changed four-grams, occupied groups, counts with a familiar residual, no residual, or entirely new residuals, then an order digest. Each score stratum has a row digest followed by d2, d3 and d3−d2. Each series reports positive/zero/negative pairs, then positive/zero/negative groups, sum, minimum leave-one-group-out sum, sign numerator and denominator, and gate. TW reproduces all earlier W values. The script retains the predecessor's help text but uses the command above.

An independent implementation reproduced all stratum digests and both complete replay and result lines byte-for-byte; its C83 learning receipt included the wrapper rather than just the training dictionary. That scope distinction was reconciled separately. The offline verifier hardcodes the two stage receipts rather than asking interactively; an in-memory input adapter reproduced all 18,704 output bytes. No underlying text, literal key, or per-position scores are distributed.

Protocol, primary checkpoints and independent comparison SHA-256:
```
2f4b74cf1aa8d0c22e9ff4613a921fe11bb6a92d3d769cc2d8fed7fdd7831c44
688383ad0ef9159c9d4de7eda0f36021232ca959ce61d197d93dc23a6f37b569
846efedd9afe92e9bed4ee2783339715639d3f90f22bfae3d0d6a7416a8401b2
bb15f6b68d121493c23b514d2686fd35569de95dbb27aafd31c30f043bf46d95
1380dc91c9b5355c36c93069bd05c629fa0f0c31fe653d12d462e5f3d20c41c0
```
