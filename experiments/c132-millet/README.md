# C132-Q | Reconstructing the two September foxtail millet targets

**The first published 135-letter target is reproducible, including all characters in two transcriptions. The runner-up is not reproduced in this test.** Neither the retrieved strings nor the program's first choice authenticate a translation. A character-level match is distinct from a word-level alignment.

[J. Stolfi, Voynich Ninja, 18 September 2026, post 854](https://www.voynich.ninja/thread-4746-post-91270.html) supplies the shortened 25-character source, two target layouts and the q0r0 description. We used the publicly indexed text, not member-only files or figures. The comparison uses the three [fixed IVTFF files](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw). This tests recovery of the reported strings at named starts; it does not reconstruct the author's paragraph inventory, proprietary decisions, or ranking algorithm.

## Primary, one to seven rows from each named start

| Transcription | f107v.20 raw → normalized edit distance | f116r.4 raw → normalized | Optimistic normalized distance, second |
|---|---:|---:|---:|
| ZL | 11 → 0 | 12 → 3 | 2 |
| IT | 12 → 1 | 14 → 5 | 4 |
| RF | 11 → 0 | 14 → 5 | 4 |

Rows are the minima across tested widths, not necessarily at the same width. Under the registered normalization (LJX), the first target's four marker spans and five gaps all agree in every transcription. The second's do not agree in any. No tested configuration gives both exact target strings. Across all 90 configurations × 7 widths per candidate, the second's best literal distance remains three, or two even when # matches anything. A different editorial reading or omission could change that result.

For the first target, 24 configurations (not independent observations) give the literal 135-letter text. In word-preserving settings with the reported gaps, **at most one of the four markers is a complete word** in the resulting transcription. None of those matching windows has exactly 25 resulting words. This challenges strict one-character/one-observed-word grouping; it does not disprove an approximate average or a model permitting incorrect spaces.

## Definitions

The four proposed source markers leave 4,2,6,2,7 ordinary characters. Reported English-alphabet gap counts are 18,12,34,10,41 (first) and 17,12,34,14,53 (second); the four selected spans each occupy five letters. These are the author's inputs, not our reading of the manuscript.

Keep P0 as in C127, on one face at a time. L/R selects the first/last alternatives. J concatenates first; D splits at dots and line boundaries; C also splits at commas. Explicit diagram breaks separate tokens. D/C transform each token and discard empty tokens. N leaves the input unchanged. Q removes all nonoverlapping qo, R changes all nonoverlapping ir, is or m to iin in a single pass, X applies Q then R, Y reverses those operations. This is an explicit interpretation of q0r0, not code obtained from the author. Repeat variants are sensitivity checks.

Literal Levenshtein distance charges one per insertion, deletion or substitution. Optimistic distance lets # on either side match any one character. The separate exact marker check fixes all four strings and positions and the full span length without wildcard substitutions. A single independent marker word has the same two token boundaries and no internal boundary. Only when all four are whole words can we compare the five intervening token counts to the five source counts.

## Replay offline

From this folder with Python 3, NumPy, lxml and the hash-checked C127 sibling and its dependencies:

```sh
sha256sum -c SHA256SUMS
python -B millet.py --toys
python -B millet.py --aggregates
python -B millet.py FOXM_LINES IVTFF_DIR
```

FOXM_LINES has three nonempty lines: shortened 25-Han form; first 135-letter row; second 150-letter row. For each target concatenate the five terminal letter runs of the table rows, including each row's marker **before** its terminal run. Replace the single question mark with #. Do not include labels or punctuation. Original material not included. IVTFF_DIR contains ZL3b-n.txt, IT2a-n.txt, RF1b-er.txt unchanged. Both CLI smoke paths passed in memory.

Expected JSONL line 1 contains three raw and three C127 window digests and the ordered position-ledger digests. Keys concatenate F/S, version, alternative, segmentation and transformation. Line 2 fields: width-row digest; width count; literal minimum and zeros; optimistic minimum and zeros; reported-layout count; count with all four whole markers; count with all five source counts matched; count with the layout and 25 words; maximum whole markers; maximum matched source gaps; minimum token-count absolute error sum. Undefined values are −1. Raw strings omit LF; typed digest inputs are compact sorted ASCII JSON with final LF.

Primary registration SHA-256 `90db10097d96d30916f9707d9e55c8382d683d6507f6051ad4715d662601c63a`. Independent comparison `54c8e97324a11fcbc1a8b1814a78b138ef0c140fcbd1c83255b7b60c8a727dcf`. Both ledgers identical, including all 180 digests; verification includes 3,200 short edit comparisons and separate boundary and ordering checks.
