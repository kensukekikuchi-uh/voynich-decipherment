# C247-M/C248-U: must an herb's chapter name recur unchanged in known Latin?

**No.** In this pinned digital edition, 49 of 77 normalized chapter names occur in their own body text, none in the immediately following chapter (cyclic order). If every chapter loses its first token, own-name matches fall to 43/77. The manuscript comparison cannot therefore require an unchanged plant name simply because a drawing and a passage concern the same subject.

## One known-text control

We used the same [pinned Macer JSON](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json) as C32. The JSON describes the source as De viribus herbarum and gives separate name and text fields, but this exercise does not verify how a historical title or an illustration caption entered the JSON. Nine bodies begin with the normalized title and six match nowhere else. The source alone cannot settle whether an opening token in a line duplicates editorial heading material. These are chapter metadata, not labels attached to separate physical drawings.

Lowercase, decompose Unicode to NFD, remove combining marks, map v to u and j to i, and take ASCII letter runs. Remove any digital-edition footer after its explicit marker. If present remove a first standalone de in a heading (none here). All 77 headings had exactly one token and the 77 chapters had 13978 body tokens. There are 76 different normalized headings; the item of analysis is the indexed chapter, not a distinct name. The 0/77 successor control is not a comparison to all unrelated chapters.

## Does allowing a changed ending uniquely retrieve the correct chapter?

Drop the first token of every chapter (13901 remain). For each of the 77 indexed names search all 77 chapter bodies. A chapter counts at most once per query. Exact E requires an identical normalized token. Relaxed S retains every E match and also accepts two tokens sharing an initial string of four or more letters with at most two unmatched final letters in **each** token. This is a spelling heuristic, not Latin morphological analysis. It was fixed for this follow-up before running the comparison.

| Rule | Own chapter only | Own plus other | Other only | No chapter | Incorrect query-chapter pairs |
|---|---:|---:|---:|---:|---:|
| E | 32 | 11 | 2 | 32 | 18 |
| S | 42 | 25 | 3 | 7 | 50 |

S retrieved the true chapter for 24 previously missed names (15 uniquely, 9 with alternatives). Five previously unique correct answers lost uniqueness. Thus unique retrieval improves by 10, not 24, and the number of incorrect pairs increases by 32. An unrelated chapter can mention the same plant in a recipe; 'incorrect' means not the indexed chapter, not that the plant is absent. Both rules were evaluated on one edition without a claim about the language or encoding of Beinecke MS 408. Odd/even results in the JSON split the **queries** only; candidate sets still contain every chapter.

## Offline replay

From this directory in Bash, with Node.js 18+ and the already obtained fixed 127299-byte JSON:

```bash
set -euo pipefail
sha256sum -c SHA256SUMS
node replay.cjs "$MACER_JSON" | diff - expected.jsonl
```

The wrapper reads only the named input, checks its SHA-256 before parsing and writes no files. expected.jsonl is one aggregate line: [C247 counts, C248 summaries]. The first four counts are own match, next match, first-token match, own match after discarding first tokens. Summaries are all, odd, even. Each has [two rule rows (E then S), newly included true chapters, lost unique true chapters]; each rule row uses the five numeric columns in the table above. Independent calculations agreed. The exported wrapper was exercised against the verified source in memory with input/hash/stdout adapters; it was not run in an end-to-end shell session. No source text, names or individual predictions are included.
