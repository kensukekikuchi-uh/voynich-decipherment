# C91-N | Can local context choose between two legal word placements?

**Registered result: the primary joint criterion was not met.** Two transcriptions and the two controls passed; ZL did not. This is a within-witness placement task with two choices supplied, not a prediction of a spelling, assignment of sounds, or decipherment.

Following C90-L, consider two distinct intact internal words (at least three units) on the same face with identical initial unit, final unit and length. Keep each run's ends fixed. The two words can occupy their own sites or exchange them; the unigram, bigram and trigram counts, lengths and word inventory cannot distinguish the placements. A predictor using three preceding units, fitted in the training partition only, scores the two assignments via the only variable terms at the left and right edges. The two candidate forms are given in rank order, separately from their original labels.

- A: all such unequal pairs. The eligible runs may have appeared in training. In known-text controls a predefined block replaces a manuscript face.
- F (primary): neither candidate word is identical to, or a single unit insertion, deletion or substitution away from, **any** of the four immediate neighbor words. This excludes adjacent sites. The screen is invariant to exchanging the candidates.
- C: A minus F. W: a stricter diagnostic requiring F, different runs, and the same exclusion out to two neighbors within each run.
- Give each pair weight 1/n, where n is the size of the original C90 class including duplicate occurrences. Let M be total weight, V the weighted sum of +1 for correct, 0 for a tie, −1 for wrong, D the weighted cost of the alternative minus the original (1/65536 bit). The accuracy is (M+V)/(2M); the normalized gain is D/(2M·65536). In A, 2M and D exactly recover the expected changed sites and cost difference in C90, respectively. These are not new independent data.

| Primary F | Pairs (unweighted) | Weighted accuracy | Normalized gain (bit) | Positive groups, V / D | Both pass |
|---|---:|---:|---:|---:|---|
| ZL G | 6,271 | 55.09% | 0.07960 | 11 / 11 | No |
| IT G | 10,976 | 55.21% | 0.08726 | 12 / 13 | Yes |
| RF G | 9,736 | 56.10% | 0.09599 | 12 / 12 | Yes |
| MA | 1,560 | 63.67% | 0.44237 | 29 / 31 | Yes |
| GA | 1,261 | 57.40% | 0.13890 | 55 / 60 | Yes |

The joint rule requires these five rows. Each metric requires 2M ≥ 100 and at least 12 nonzero groups, positive total after removing any one group, nominal inclusive one-sided sign tail ≤ 1/200 over nonzero groups and accuracy ≥ 52.5% or gain ≥ 0.05 bit respectively. ZL has 11 positive and 2 negative quires for both metrics: 92/8192, above 1/200. W and other segmentations cannot rescue F. The comparisons overlap, and neither independence of quires nor exchangeability of the signs is established. This result neither rules out copying nor identifies the roles of topic, layout or more distant similarities.

## Evidence

- Prior protocol SHA-256: d69799a570d71c27702a2a7b4e7e015b761b0ac46c4b9254f4cb293f3c5e7c0f.
- Primary position, prediction and assessment manifests, respectively: 289ace845e93cfa7e2a27196abced8ace2f8503cb6b651c453707359af3c7309, 825aaed936b4dbe987f141ab14977ab5cebaa157f33850acd3f1c8d3d8969820, 13709e1115a6b0cbd0a3f3a71565cd2b12a8c0781708370ad6577564b1c46b2d.
- Common input receipt excluding toys: 4cc79e76039b211ce41a322e2867b26f43ea95aad1979924d9024706eb289ac4. Independent implementation matched the common input, prediction and assessment byte streams. Its comparison manifest: 9eaaf21441be0bff4bbafb9b43bc0fbc8ee8aeb252fed1ceed496764541082fb. Different synthetic tests are not counted as common observations.
- Replaying C90 before this assessment entails earlier exposure to the data. The staged checks concern algorithmic ordering; this was not fresh, human-blind data.

## Inputs and offline replay

Use a private directory with authorized copies. Do not redistribute the texts.

- [Three pinned MS transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) (the same manuscript, not independent corpora): place ZL3b-n.txt at the root of INPUTS, IT2a-n.txt under structure/ and RF1b-er.txt under calendar/. Source-specific signs and transcription conventions are not asserted to be authorial.
- [Promptuarium medicinae](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm), Magdeburg 1483, Seidensticker edition, hosted by Gießen. Personal, research, non-commercial use only. Keep the full header. HTML wrapping can vary, but the preformatted witness and parsed sequences must match.
- [Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0), [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data). Pinned checks of the source and parsed divisions are in the script.

Python 3.12 standard library, assertions enabled; Bash in this directory. No network or file writes.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B choice91.py "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" | cmp - expected.jsonl
```

The three lines are the synthetic and position checks, prior replay and prediction hashes, then the score ledger. Each target has A, F, C, W rows. Score fields: correct/tied/wrong pair counts, answer and grouped-value digests, rational M/V/D, V and D test rows, joint flag. Each test row contains positive/zero/negative groups, unreduced sign numerator and denominator, worst deleted-group sum and flag. Only aggregates and checksums are retained.

The research run used in-memory retrieval with stage gates. This offline copy reads authorized files and checks the fixed commitments instead of asking for them on stdin. Its syntax, receipt hashes, integer sign tests, additivity and flags were checked separately. The local-file command is a reproduction recipe, not a claim of another full archived run.
