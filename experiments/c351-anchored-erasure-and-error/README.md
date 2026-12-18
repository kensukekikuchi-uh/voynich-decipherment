# C351–C352: a robust reference location still leaves an uncertain reading

**Repair allowances locate all 45 reference passages in this synthetic control. Location alone does not determine the next word.** With one marked erasure or one unmarked wrong character in the preceding four headings, we can fully recover only **3 of 45** next-heading letter bags from their *observed encoded forms*, compared with **4 of 45** without a planted error. A result about reference location is not a recovered plaintext.

## Distinguish discovery, held encoded input, and held reference answer

Use the same [pinned historical Latin Macer chapter names](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json) and 45 held indices as C348. Each name is artificially encoded by a fixed one-to-one renaming of the 26-letter alphabet and reversing within each heading. After corrupting only the prior observation, locate a unique prefix and learn any forced correspondences from its four previous encoded headings. Only then reveal the next **encoded** name as test input, keeping its Latin reference hidden until grading. Recover a bag of letters, not their order or meaning. No computation predicts a next word before seeing its encoded input. The procedure does not receive the true permutation.

- **C351, marked erasure:** in the second of four training headings replace its first encoded character by a known-position blank. Try all 26 fills. The synthetic `!` placeholder here is an experimental display choice, **not** a claim about the symbol in a historical interlinear file.
- **C352, unmarked substitution:** change that same training character to the next alphabetical symbol, but do not tell the solver where. Strict lookup takes the corrupted prefix literally. The repair-inclusive mode considers it as-is and tests all single-position replacements by any different letter in any of the four headings, deduplicating ordered lists of word bags. No additional edits or changes to word boundaries are allowed.

For a candidate to survive, the multiset of its characters' count vectors across the four headings must match that of some explored input. A particular letter is forced only if it has the same one-to-one assignment in every compatible repair and every incidence-equivalent correspondence. An unobserved or ambiguous character is not guessed. Numbered reference locations and alternative filled or edited forms are different denominators.

| Hypothetical case | Exact location from prefix | Candidate repair records across 45 queries | Fully recovered next bags | Forced next letter positions, of 325 |
| --- | ---: | ---: | ---: | ---: |
| No corruption (C348) | 45/45 | 45 unaltered | 4/45 | 188 |
| Known-position single erasure, all fills | 45/45 | 95 location–fill records | 3/45 | 182 |
| Unmarked wrong letter, strict lookup | 2/45 | No repairs; 43 empty lookups | Not scored | Not scored |
| Unmarked wrong letter, allow ≤1 repair | 45/45 | 241 location–repaired-bag records | 3/45 | 173 |

All successful location results here were unique. In the erasure case 31 queries had just one feasible fill; 14 had several. One query could take 16 fills without losing location uniqueness. Under unmarked corruption only 16 queries had one compatible repaired prefix bag even though the location was still unique in all 45. Held letter positions declared forced matched the known letter bags; the unforced ones do not count as predictions. The true reference is in the candidate set whenever the planted error is admitted, by construction. Its uniqueness, and the residual uncertainty on the held encoded word, are empirical on this one edition and manufactured corruption protocol.

This is a positive-control design with known Latin reference wording, not a paleographic claim, a language diagnosis, a translation, or even recovery of literal word order. Comparable Voynich analysis would first need verified written anchors of independent meaning and form.

## Offline verification

With Node.js 18+, Bash and sha256sum:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$MACER_JSON" | diff - expected.jsonl
```

The exact source digest and length are checked before parsing. Transfer arrays report [tested, complete, partial, no forced symbols, exact complete bags, forced letters, overlap letters, uncertain letters]. C352 location arrays are [unique, ambiguous, empty, true position absent]; shape-record totals are not counts of separate trials. The wrapper was exercised via in-memory file/hash/stdout adapters. There are no original headings, reconstructions, location-specific results, symbol mappings or source texts in this package.
