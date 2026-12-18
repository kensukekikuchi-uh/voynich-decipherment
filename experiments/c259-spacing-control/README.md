# C259-B/C260-F/C261-D: is the f116v string hidden by different word spacing?

**Not in its written order in the admitted text.** The two words of the f116v locus, joined without a space, had no exact character-string occurrence anywhere in the clean running-text segments of ZL or RF. Reversing the two words as a control produced a different result: one hit in ZL and two in RF. Every reversed hit was written as **three** tokens. There is no contradiction with C256, which found no matching adjacent *two* tokens in either order. Neither reversal nor a differently placed space supplies a translation.

## C259-B: test the sequence, not just the tokenization

Use C256's single numeric Lx locus of two pure words on f116v. Call them a and b in their actual written order; we do not publish their spellings. IT lacks the required locus and is not evaluated. On all other numeric faces consider complete numeric P0 loci, stripping editorial comments and paragraph tags and respecting explicit internal breaks and impure tokens. Form a letter string from each uninterrupted run of whole lowercase ASCII tokens. Find every occurrence of a+b and b+a (including overlaps); record alignments of the start, original internal division and end with token boundaries. The within-run search also admits substrings in the middle of a token.

Only b+a occurred. In every hit b was a whole token; a was represented by exactly two consecutive tokens u and v whose letters joined to a. Thus the three-token pattern was b,u,v, with one extra boundary in a and none in b. No hit started or finished inside a token. This is a control direction picked before this search, not a proposal to read the manuscript backwards. The two transcriptions concern the same physical manuscript.

## C260-F: how selective is this observation?

This comparison was added **after** seeing the three-token pattern. Fix b. Find all alternative P0 types w (not a or b) with the same length in transcription characters and exactly the same whole-token frequency as a, excluding words that directly follow b as whole tokens. Count appearances of b,u,v such that u+v=w.

| Edition | Whole-token count of a | Hits for actual a | Alternative w | Alternatives with a hit | Descriptive tie-inclusive rank fraction |
|---|---:|---:|---:|---:|---:|
| ZL | 3 | 1 | 25 | 0 | 1/26 |
| RF | 1 | 2 | 321 | 0 | 1/322 |

**These fractions are not p-values.** Most comparison words never materialize as two adjacent whole tokens at all. Words are not exchangeable, the extra-cut test was motivated by the observed data, and transcriptions share sites. A rare whole word need not be a rare sequence of smaller pieces.

## C261-D: condition also on the opportunity to split

For each candidate w, let d count adjacent pure pairs u,v with u+v=w anywhere, e count those with a preceding pure token in the same run, and h count those preceded by b. Include all possible internal dividing positions. For a, [d,e,h] was [1,1,1] in ZL and [3,3,2] in RF.

| Additional comparison criterion | ZL alternatives | RF alternatives |
|---|---:|---:|
| Any observed split, d >= 1 | 4 | 19 |
| Same split count d as actual a | 3 | 0 |
| Same d and e as actual a | 3 | 0 |

No alternative in these surviving sets had h at least as large as the actual h. **With the closest matching criteria there are no comparison words in RF, and only three in ZL.** The first rank fractions do not establish a general anomaly, still less a meaning. C261-D is a second sensitivity analysis, not an independent confirmation of an observational hypothesis.

## Replay

Use the same [pinned transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw). From this directory in Bash with Node.js 18+ and sha256sum available, with DIR set to the directory containing the three already obtained inputs:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs --toys
for f in ZL3b-n.txt IT2a-n.txt RF1b-er.txt; do node replay.cjs "$DIR/$f"; done | diff - expected.jsonl
```

Each line is [edition, shapes by orientation, actual d/e/h, C260 summary, adjusted controls]. A missing query is [edition,null]. Each orientation lists [boundary-pattern counts, number of hit faces]. A pattern key contains: start/middle/end boundary flags, extra boundary count inside the first half and inside the second half. The C260 fields are whole-token frequency for a, direct b,a observed, number of alternative types, alternatives with h>0, sum h among alternatives, number with h at least actual, and the descriptive rank numerator and denominator. The three C261 comparison rows list [number of alternatives, number at least actual h]. No original script words or locations of individual hits are included. C259 and C260 were independently computed on the approved inputs. For C261, the lead ran separately authored verification code on the lead's already-held inputs; its author did not run that check on the source bytes. The wrapper and synthetic tests were exercised in memory with file/hash/stdout adapters, not as a shell session.
