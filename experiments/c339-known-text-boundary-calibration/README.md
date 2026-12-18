# C338–C340: how much does one misplaced word boundary affect exact retrieval of known text?

**In one historical Latin edition, a single planted one-letter boundary shift makes all 77 four-word queries fail strict lookup.** Repairing one boundary or erasing one corresponding boundary restores the correct location uniquely for all 77. With just two or three words, the same repair admits alternatives, and a strict lookup of a shifted two-word query often returns the wrong location. None of this matches Voynich words to Latin.

## Why use a known-text control?

[Hauer & Kondrak (2016), §§3.1–3.2 and 4.3–4.4](https://aclanthology.org/Q16-1006.pdf#page=7) tested synthetic one-to-one letter changes and within-word anagramming on known-language passages, with a separate condition removing vowels. Their five-language calibration extracted ten 500-character passages per language from Wikipedia and used Europarl training. The first stage identified the correct language for 49 of 50 test passages; the later token scores of 93.8%, or 73.1% with removed vowels, used the true language as input. Those scores do not represent complete sentence accuracy or an end-to-end unknown-language recovery. The paper's character-frequency method can operate without boundaries for language ranking, but the evaluated word-recovery conditions did not explicitly plant displaced word boundaries or arbitrary transcription errors. This check adds one controlled kind of boundary noise and does not run their solver.

## A fixed authentic source, an artificial error (C339-P)

We used the exact [digital edition of the Latin Macer herbal poem](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json) previously checked in C247/C248. Lowercase; decompose accented characters and strip combining marks; map j→i and v→u; take ASCII letter runs. Exclude edition material after its explicit footer marker if present. Remove the first normalized body word of each of 77 chapters to avoid indexing a possible duplicated heading. 13,901 body words remain. Build every candidate window of the stated length without crossing a chapter. The gold query is the first full, post-removal window per chapter, with a fixed exact location.

We compare ordered word bags under an arbitrary but consistent one-to-one relabeling of characters. For each distinct character, count its occurrences in each successive word and sort these vectors as a multiset. Two signatures match exactly when a globally injective character renaming can map the bags, with any within-word reordering and no deletion of letters. The index therefore does not need to plant a particular alphabet permutation to test this invariance. The candidate still includes the literal true passage.

- **E, clean:** use those unmodified word divisions.
- **N, planted shift:** move the first right-hand letter across the central boundary to the left; if that side would empty, move the final left letter to the right instead if possible. Use the same strict matcher afterward.
- **S, repair:** also allow any one boundary shift by a single donor character to an adjacent query word without emptying a word; take the union of every resulting candidate location.
- **M, merge:** also allow deleting any single boundary at the same numbered boundary in both query and candidate. Take the union across choices.

The true location must be reachable by S and M because their definitions include the inverse or absorption of the injected error. **Uniqueness and false candidates are not guaranteed.** All 77 query windows at lengths 4 and 10 allowed planting. For 4 words, 13,670 candidate locations were searched; for 10, 13,208. At both lengths E, S and M each yielded 77 unique correct positions and zero other positions; N yielded no position on all 77. This quantifies an exact rule under one literal, known-edition error mechanism, not natural text variation, non-injective writing or proof of any common language.

## What if the observation is shorter? (C340-T)

This sensitivity analysis was specified after the four- and ten-word output, before looking at the shorter classes. The central boundary for odd lengths is the one to the left of the middle word. There is no boundary trial at one word: the JSON records zero eligible planted queries and omits the N/S/M methods.

| Words | Unique correct position E | Unique correct position S | Unique correct position M | Wrong candidate locations, E / S / M |
| --- | ---: | ---: | ---: | --- |
| 1 | 0/77 | Not applicable | Not applicable | 69,872 / n/a / n/a |
| 2 | 10/77 | 6/77 | 1/77 | 991 / 3,835 / 15,286 |
| 3 | 72/77 | 66/77 | 34/77 | 9 / 25 / 157 |
| 4 or 10, each | 77/77 | 77/77 | 77/77 | 0 / 0 / 0 |

N gave wrong-only *positions* in **62** two-word queries (15 empty) and **3** three-word queries (74 empty). Nine of the two-word N queries included the true chapter but never the correct position, alongside other chapters. The code counts the true chapter separately instead of calling those correct location predictions. Other-window totals count a location once within each query and can exceed the size of the source when summed across 77 queries. Neither the shortest brief match nor chapter-level overlap alone is a substitute for the correct location. This exercise provides no accuracy estimate for unknown medieval text, letters, or glyphs.

## Offline reproduction

In Bash with Node.js 18+ and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$MACER_JSON" | diff - expected.jsonl
```

The replay requires the same 127299-byte pinned edition and exact SHA-256 before parsing. Aggregate arrays are [correct alone, correct with alternatives, wrong only, none, total wrong candidates], for positions and chapters separately. Separately authored routines matched the headline and all underlying aggregate cells on the exact checked bytes; the wrapper ran in memory via file/hash/stdout adapters, not a shell. No Latin passages, words, target identities, or manuscript data are distributed.
