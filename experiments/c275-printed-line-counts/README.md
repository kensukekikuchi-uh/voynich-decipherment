# C273-H/C274-L/C275-I: does the 2016 paper's example preserve letter counts?

**For the first-line example as extracted from the authors' PDF, no interpretation of its single ambiguous character makes it consistent with an exact one-to-one, one-symbol-per-letter rewriting plus rearrangement inside words.** This is a check on the PDF's text layer, **not** a claim that the original glyph has been identified, that Hebrew is excluded, or that the authors claimed a complete translation.

[Hauer & Kondrak (2016), §5, printed pp. 82–85](https://aclanthology.org/Q16-1006.pdf) compared languages on a default type-B corpus of 43 pages and 17,597 words transcribed with 35 Currier symbols. Their vocabulary experiment processed its first ten pages separately, containing 3,726 words in total. The reported mean fraction of in-vocabulary words is not the fraction whose meaning was independently verified. The authors also discussed a first-line example whose uncorrected output a native speaker did not find coherent and a separate 72-word herbal trial from which selected terms were discussed. The paper does not demonstrate that a frozen mapping recovered the meanings of unseen manuscript pages.

## A test that does not depend on reading direction

Two readers separately counted the ten source words and the ten proposed Hebrew output words from the text layer of printed p. 84, before the subsequent spelling corrections. **A Latin capital N appears inside one output token in this extraction.** A visual check of the original printed glyph was not available in this run. We do not silently replace it with a particular Hebrew letter. There are no recognizable Hebrew final-form letters elsewhere in this extracted target, so folding ordinary/final variants cannot change those other symbols.

| Text-layer counts | Words | Characters | Number of words of length 1, 2, 3, 4, 5 | Distinct characters |
|---|---:|---:|---|---:|
| Source groups | 10 | 36 | 1, 1, 2, 3, 3 | 14 |
| Output, known Hebrew letters only | 10 | 35 | 1, 1, 3, 2, 3 | 14 |
| Output, counting the unresolved slot as distinct | 10 | 36 | 1, 1, 2, 3, 3 | 15 |

Counting the slot as one letter restores the word-length histogram. But length agreement does not establish letter agreement. For each distinct symbol in a word, write down two numbers: its count in that word, and its count in the whole ten-word line. The sorted list of these pairs is a signature for that word. An exact one-to-one renaming of the symbols, even with unlimited rearrangement inside each word, preserves all ten signatures as a multiset. We also ignore the order of words: a right-to-left rendering or different line wrap cannot matter insofar as the word boundaries and symbol counts stay intact.

We considered each of the 14 observed target letters as the ambiguous slot, and a fifteenth case in which it denotes a different letter. A previously unseen letter's identity cannot change the counts. The multiset intersection contains 3 signatures in 2 cases, 4 in 3, 5 in 2, 6 in 1, 7 in 1 and 8 in 6. **None reaches the required ten.** The maximum of eight is *not* eight correctly translated words, a bound on how many words could match under a partial mapping, or proof that two particular words are wrong. Global counts couple the signatures. The check does not cover other extraction errors, changed word boundaries, omitted or inserted letters, several symbols for one sound, or spelling changes. The paper itself discusses noise. No Hebrew reading or correspondence key was fitted here.

[Earlier commentary by René Zandbergen](https://www.voynich.nu/misc/misc_01.html) already reports exceptions in a direct comparison of the same line. We do not claim to be the first to flag the issue. The signature test is our additional exploratory check following the initial inspection of the extracted example, not an experiment from the paper or a blinded test on a new manuscript passage. Two independently implemented calculations, from independently read text extractions of the same primary PDF, agreed on the 15-case histogram.

## Offline verification

Prepare a local UTF-8 two-line file from §5.4 on printed p. 84 in the linked PDF's text layer: line 1 is the ten uppercase/digit groups inside the parentheses giving the source; line 2 is the ten Hebrew output groups that follow, retaining the single rendered ASCII N in the text extraction, **before** any corrections or English translation. Do not include the surrounding sentence, verse numbering or footnote. Word order and order inside each word do not affect this test: the replay pins SHA-256 digests of the normalized word bags, preserving group boundaries and every character. A differing extraction should fail validation rather than being silently edited to fit. No original word strings, translation or images are reproduced in this package.

From this directory with Node.js 18+, Bash and sha256sum, set INPUT to that local two-line file:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$INPUT" | diff - expected.jsonl
```

The distributed program matched expected output when exercised with in-memory file/hash/stdout adapters; the shell pipeline itself was not run. Code and expected output contain only the counting rule, validation digests and aggregate counts.
