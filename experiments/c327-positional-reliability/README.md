# C327-W: freeze seven position-rule pairs and test more historical records

**Two pairs contradict the position rule somewhere in these additional comparisons; the remaining five lack observations to test both roles in every witness.** Zero pairs survive the joint eligibility rule, but this is **not** seven rejections.

This supplement freezes the seven floor-five pairs learned in C323 on legacy f75r H and V. Each hypothetical standing transcription character occurred nonfinally in at least five distinct words and never finally in both training witnesses; each hypothetical sitting character met the converse condition. The population is anonymous single ASCII characters, not identified manuscript glyphs or sounds. C326 did not find a fixed standard-transcription correspondence in the searchable prose of the [Cheshire paper](https://research-information.bris.ac.uk/ws/files/201563069/Full_text_PDF_accepted_author_manuscript_.pdf#page=14). We neither refit the seven choices nor infer what the drawn forms are.

## Extension, not independent manuscripts

Evaluate the old seven candidates on C and F from [f75r](https://voynich.nu/q13/f075r_tr.txt), using the same strict, internally dot-bounded words inside a single owned physical fragment. C and F yield 107 and 99 distinct words. Additional star-label records U and R from [f68r1](https://www.voynich.nu/q09/f068r1_tr.txt), [f68r2](https://www.voynich.nu/q09/f068r2_tr.txt), and [f68r3](https://www.voynich.nu/q09/f068r3_tr.txt) yield 51 and 20 distinct words. The test set remains the same 63 individual-star locations, excluding X.1 and X.2. R has records only on r2; absence of R on r1/r3 is not a reading or a contradiction.

Count contradictions first. If none, require that **each** role occurs in at least one distinct word in **every** included witness, rather than pooling observations. Count separately the subset seen in at least three words per role/witness.

| Records scored | Contradicted | No contradiction, but exposure missing | Survive ≥1 | Of survivors, ≥3 |
| --- | ---: | ---: | ---: | ---: |
| f75r C and F | 1 | 0 | 6 | 6 |
| f68r U | 1 | 1 | 5 | 0 |
| f68r R | 0 | 7 | 0 | 0 |
| f68r U and R | 1 | 6 | 0 | 0 |
| f75r C/F and f68r H/V/U/R jointly | 2 | 5 | 0 | 0 |

This is a sensitivity analysis across different historical representations of two physical leaves, not a balanced witness experiment. A role unobserved in R cannot confirm or refute the writing convention. The result does not identify a particular letter, establish alternation, select a language, or claim interpretation of a manuscript word.

## Reproduce offline

With Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$DIR/f075r_tr.txt" "$DIR/f068r1_tr.txt" "$DIR/f068r2_tr.txt" "$DIR/f068r3_tr.txt" | diff - expected.jsonl
```

Canonical source-record and fragment digests are checked before scoring. After reattachment, the four exact permitted discrete source URLs were read again; the canonical digests were unchanged. The wrapper and a separately authored routine agreed on all reported cells. The wrapper ran in memory through file/hash/stdout adapters rather than a launched shell. The output arrays follow the four table columns. No manuscript word strings, source images or transcriptions are included.
