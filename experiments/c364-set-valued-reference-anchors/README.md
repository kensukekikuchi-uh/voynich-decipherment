# C354, C363–C365: recoverable letter bags with ambiguous anchors

**Several plausible reference names can sometimes be narrowed by requiring one shared character mapping, but correcting the anchors is not enough to read the next word.** In a clean, planted Latin control, four preceding heading references narrow all 14 of the fully ambiguous shortlist cases to their intended combination. Yet the next *observed encoded* heading's whole letter bag is recovered in only **1 of those 14**. This is an experimental constraint on evidence, not a source for Voynich translations.

## Why some letters can be recovered without a complete key

Work with the same 77 normalized indexed names in the [pinned Macer digital edition](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json) and the same 45 held chapter targets as C348. Query headings are generated with a fixed synthetic one-to-one alphabet permutation and reversal within each word. The solver cannot use the planted inverse. Select the reference prefix and allowed character relations before exposing the next encoded word; use its hidden plaintext only to check the result. No words are predicted without seeing their encoded forms, and a letter bag is not the ordered word or its meaning.

Each character's vector of counts across the known prefix word bags defines an equivalence class. Character correspondence must match equal vectors between sides. An observed character may map to any letter in a class of size greater than one. Include all 26 letters in the synthetic alphabet, including the unobserved zero-vector class. Once the next encoded word is visible, the minimum count among all characters in a class is guaranteed for **each** corresponding reference character. If every count in the class is the same, its contribution to the next plaintext bag is fixed even when no character-by-character assignment is unique. More generally, take the per-letter minima. The whole letter bag is guaranteed only when these lower counts sum to the observed length.

With a known-location oracle and the uniquely retrieved 45 locations for four or more clean anchors, this raises the complete bag count from **4 to 5 of 45** at four anchors, with the number of letters guaranteed in the bag rising from **188 to 209 of 325**. At 16 or 32 anchors it does not increase the complete bags. The same held outcomes can be tested after allowing known-position erasure or unknown-position substitutions in synthetic prefixes (C351–352): compute per-letter minima over every compatible repair and correspondence, not the minimum of the *total* counts. This raises the cleanly warranted next bags from **3 to 4 of 45** in either noise condition, with guaranteed letters in the bags rising from 182 to 202 and 173 to 195 respectively.

## Four uncertain anchor words (C364-P)

The candidate anchor *positions* are supplied by an oracle. For each of the four preceding reference titles, give the true name and up to two alternatives from a fixed reserve of the first 32 chapter names. Each alternative is a different spelling with the same anonymous single-word frequency shape, so one isolated clue cannot discriminate between it and the true reference under a one-to-one letter permutation. This is a favorable scenario with the real word explicitly in its shortlist. The next encoded and plain word are not used to make a shortlist or choose the combination.

Enumerate the product of the four shortlists, keep only those compatible with the **same** one-to-one letter relation across the four observed name bags, and recover only the guaranteed bag from the next encoded word over the compatible options.

| Group | Queries | Shortlist combinations before full-prefix check | Combinations after check | Unique correct combinations | Complete held letter bags |
| --- | ---: | ---: | ---: | ---: | ---: |
| All queries | 45 | 982 | 46 | 44 | 5 |
| All four anchors have multiple candidates | 14 | 606 | 14 | 14 | 1 |

Of the full set's 180 anchor lists, 52 have only the true spelling, 49 have two candidates and 79 have three. The all-multiple subset avoids counting a query with any single-entry shortlist as if it were a four-way ambiguous decision. In the full set, giving the true anchor names separately would guarantee 209 letters in the held bags; the shortlists guarantee 208. The true combination's inclusion is built into the test. Its discrimination and the much lower next-bag coverage are measured, but neither predicts field accuracy.

## If the correct wording is missing (C365-T)

On every C364 anchor that actually had a comparison choice, remove its true reference from that **one** anchor and keep the rest fixed. Do not read the next encoded word or plaintext for this check. Of **128** such one-anchor removals, **127** give no compatible shared mapping, and one leaves a unique **wrong** combination. In the all-four-multiple subset all 56 such tests give no fit. This is a diagnostic on the same candidate lists, not a second independent manuscript or a guarantee of detecting a bad candidate list. Shapes and reference names externally grounded in archaeology need not have this favourable structure.

## Offline reproduction

With Bash, Node.js 18+ and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$MACER_JSON" | diff - expected.jsonl
```

The wrapper verifies exact raw-source length and SHA-256, and was exercised through in-memory file/hash/stdout adapters. It outputs only aggregates across fixed training lengths, repairs, shortlist sizes and known-target coverage. No indexed source names, actual encoded snippets, assignments, or manuscript transcriptions are distributed.
