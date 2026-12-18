# C371–C373: a decisive-looking match depends on how much the source list assumes

**In a controlled Latin test, widening the allowed reconstruction by just one character creates unique wrong answers.** And a reference dictionary that is guaranteed to contain the intended word gives 45/45 unique ordered-name recoveries under exact structural constraints, whereas the ordinary-text dictionary from other chapters gives only 8/45. The gap is about reference coverage, not evidence that a manuscript fragment is Latin.

## Known source, artificial rewriting

Use the same 45 held next headings and verified [Macer digital edition](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json), previous four heading locations given for this control. The observed query uses a planted one-to-one substitution and within-heading reversal. We do not use the inverse. The prior headings constrain the mapping, and only then is the next encoded word exposed to the lookup. Its true Latin spelling is kept for evaluating the outcome, not for selection.

## When the list of anchor descriptions is wrong (C371-C)

Reuse precisely the shape-matched shortlists chosen in C364 and the one-authentic-option removal trials in C365. Require **one shared** injective map across the four observed anchor words. Compare exact fitting with allowing just one character replacement anywhere in those four words collectively, not one per word. Within-word order is otherwise unconstrained. Nobody changes or reads the held next word in this experiment.

| Shortlist protocol | Trials | Strict compatible combinations | At most one edit, compatible combinations | At most one edit, unique / multiple / no solution |
| --- | ---: | ---: | ---: | ---: |
| Includes known true words | 45 | 46 | 59 | 32 / 13 / 0 |
| Includes true words, all four sets have alternatives | 14 | 14 | 18 | 11 / 3 / 0 |
| Remove exactly one true word from a shortlist | 128 | 1 | 15 | 13 / 1 / 114 |
| Same removal, all four sets originally had alternatives | 56 | 0 | 4 | 2 / 1 / 53 |

In a removal trial all compatible answers are wrong **by construction**. The drop in rejection from 127 of 128 to 114 of 128 warns against treating a one-edit fit as confirmation of an assumed wording. The multiple variants used here reuse the same 45 known prefixes; they are not independent manuscripts or an estimate of a general false-positive rate.

## Search for the next ordered name without assuming it is in the dictionary (C372-L)

Given the four correctly matched prior headings, each character is confined to an occurrence-vector equivalence class across the headings. The next **encoded** word is observed after that setup. Search without privileging the title of the selected chapter or any candidate rank:

- **G:** match length and all guaranteed per-character count lower bounds. Many candidates can meet these bounds while failing the exact same class relation.
- **E:** require the full multiset of counts within each class, including zero for unobserved letters, to match the observed encoded counts. This exactly tests whether some mapping still allowed by the prefix can produce the candidate's bag. A dictionary combines those bags with stored word spellings; ordered word retrieval is not free from bag evidence alone.

D1 is the list of all distinct chapter names, with correct word inclusion by construction, but without ordering or chapter identifiers in the candidate filter. D2 is the ordinary body vocabulary **outside the target chapter**, after omitting first words of all chapters. It contains the authentic name in just ten of 45 cases. A target absent from D2 cannot be recovered by dictionary lookup.

| Dictionary and criterion | True word present in dictionary | Correct only | Correct with rivals | Wrong candidates only | No results |
| --- | ---: | ---: | ---: | ---: | ---: |
| D1 chapter names, G | 45 | 36 | 9 | 0 | 0 |
| D1 chapter names, E | 45 | 45 | 0 | 0 | 0 |
| D2 other chapters' body words, G | 10 | 4 | 6 | 22 | 13 |
| D2 other chapters' body words, E | 10 | 8 | 2 | 4 | 31 |

Thus “matches one dictionary word” is not sufficient. Even E returns a wrong set of candidates for four targets when the correct name is outside the dictionary. The E rule has ten wrong query/word pairs total for D2, compared to 1,698 for G, but a small number of false matches remains consequential when no independently established anchor says which name is correct.

## Keep lexical availability separate from anchor digitization (C373-N)

Apply E after the C351 known erasure or C352 unknown-position one-character error in the prefix. The prior reference locations are given. Keep all compatible anchor fills/repairs before unblinding the next encoded word; the dictionary candidate may agree with **any** surviving mapping. With the authentic title in D1, the two noise conditions each yield 44 unique correct words and one correct-with-rival, instead of 45 clean unique words. In D2 the true word remains absent in 35 cases; wrong-only stays at four with either type of noise, and of the ten present cases, eight (known erasure) or seven (unmarked error) are unique. This is different from recovering guaranteed letters without a dictionary and different from classifying a manuscript language.

None of these tests validates actual plants, historical language choices, dictionary membership for the manuscript, or translations of an unknown page. The model is aimed at the failure mode “small edit plus plausible list gives a decisive looking answer,” so true-reference availability must be documented separately.

## Offline reproduction

With Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$MACER_JSON" | diff - expected.jsonl
```

The wrapper hashes the fixed 127299-byte digital edition, and was exercised via in-memory file/hash/stdout adapters. Data arrays count cases plus aggregate wrong candidates, not source excerpts. No names, trial reference combinations, mappings, manual edit positions, original texts or manuscript material are distributed.
