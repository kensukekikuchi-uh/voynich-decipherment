# C95-Q | Can five units distinguish two placements that four cannot?

**The short answer is that this test did not establish it.** None of the three transcription rows passed both criteria. The known-text controls did not validate this harder test either: GA fell short and MA had too little total weight. This does not show that longer dependencies are absent.

| Primary Y5 | Pairs | 2M | Weighted accuracy | Normalized gain (bit) | Positive groups V / D | Outcome |
|---|---:|---:|---:|---:|---:|---|
| ZL G | 2,087 | 497.36 | 53.23% | 0.05234 | 8 / 8 | failed |
| IT G | 3,289 | 727.78 | 52.40% | 0.00776 | 8 / 7 | failed |
| RF G | 2,990 | 681.39 | 53.14% | 0.04836 | 5 / 9 | failed |
| MA | 136 | 81.80 | 68.70% | 0.51731 | 21 / 22 | insufficient weight |
| GA | 230 | 172.12 | 51.24% | 0.13227 | 36 / 40 | failed |

## Design

Use the fixed C91-N A choices, not its edit-filtered primary subset. Choose unequal intact internal words of at least three units from the same face (in controls, the same predefined block), with identical lengths, initials and finals. For each pair, place the two candidates in ranked or reversed order at the two sites, masking both before reading any neighboring internal units. Other positions and run ends stay fixed. Never join two runs. This is a relative placement test with both spellings supplied, not a prediction of text or meaning.

**X** requires identical four-unit counts in the two options. This holds exactly if (the preceding words end alike OR the candidates agree at their second unit) AND (the following words start alike OR the candidates agree at their penultimate unit). We checked this equivalence numerically on all A pairs by comparing the two multisets, including adjacent sites. In each run join words with one separator, prepend four start markers and append one end marker. Do not score start markers. Combine multiset counts across runs. Cancel occurrences common to both options. **Y5** retains only X pairs with a nonempty difference in their five-unit counts. **F5** also excludes a candidate identical or one edit away from any immediate neighbor at either site. X and F5 are diagnostics only.

Train a left-context predictor on the fixed training runs. The unconditional estimate uses add-one smoothing over observed symbols plus out-of-alphabet and end. For each history length 1–4, add eight times the shorter estimate to the count, and divide by the history total plus eight. Each position costs the ceiling of −65536 log₂(probability), determined by integer intervals. Compare sums over the remaining five-unit differences; tied scores get half credit.

Give each pair weight 1/n, where n is the size of the original C90 class including duplicate occurrences. Let M be total weight, V the weighted sum of +1 for correct, 0 for a tie, −1 for wrong, D the weighted cost of the alternative minus the original (1/65536 bit). The accuracy is (M+V)/(2M); the normalized gain is D/(2M·65536). Require 2M ≥ 100 and at least 12 nonzero groups per metric before interpreting a failure. For each metric the total must stay positive on dropping any one group, the nominal one-sided sign tail must be ≤ 1/200, and accuracy must reach 52.5% or gain 0.05 bit respectively. Require all five primary rows to pass both tests. Removing four- and five-unit ties changes M but not V or D.

The grouping and 1/n weights do not guarantee exchangeability. Pair choices overlap; a quire with many comparisons may have a large effect and counts are not independent replicates. We used already studied data and replayed C91 before prediction. This design neither decides how words are formed nor tests how a scribe treated the space between them.

## Verification

Second implementation: identical common input (excluding synthetic wrapper), predictions and scores. All 33 strata and their 66 metric rows were checked, including exact signs, rational comparisons and tie invariants. Protocol, three primary manifests and comparison manifest, SHA-256:

```
da91a7c18cc87cb49e3cfda7d84c56c1691e5c5b91a04f13bb3a7346496894e0
7b17f553090e31577d8e7812b91de7283cda27c46bc3388f3d875d38f05eb1a1
13967dd1a2655d9746aebc34dbf9324cc43823136a60919af3e6c131d23350d8
ed68590057e4b25b7cc2a22bc5ce28da158158d998bd1e63403703955ceb83fa
2e74ffb3425166e3e5a0f173b951417db2135425d533f13377c29bfd99d8e7ae
```

## Inputs and offline replay

Use a private directory with authorized copies. Do not redistribute the texts.

- [Three pinned MS transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) (the same manuscript, not independent corpora): place ZL3b-n.txt at the root of INPUTS, IT2a-n.txt under structure/ and RF1b-er.txt under calendar/. Source-specific signs and transcription conventions are not asserted to be authorial.
- [Promptuarium medicinae](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm), Magdeburg 1483, Seidensticker edition, hosted by Gießen. Personal, research, non-commercial use only. Keep the full header. HTML wrapping can vary, but the preformatted witness and parsed sequences must match.
- [Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0), [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data). Pinned checks of the source and parsed divisions are in the script.

Python 3.12 standard library, assertions enabled; Bash in this directory. No network or file writes.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B forced95.py "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

The three lines are the synthetic and position checks, prior replay and prediction hashes, then the score ledger. Each target has X, Y5, F5 rows. Score fields: correct/tied/wrong pair counts, answer and grouped-value digests, rational M/V/D, V and D test rows, joint flag. Each test row contains positive/zero/negative groups, unreduced sign numerator and denominator, worst deleted-group sum and flag. Only aggregates and checksums are retained.

The research run used in-memory retrieval with stage gates. This offline copy reads authorized files and checks the fixed commitments instead of asking for them on stdin. Its syntax, receipt hashes, integer sign tests, tie handling and flags were checked separately. The local-file command is a reproduction recipe, not a claim of another full archived run.
