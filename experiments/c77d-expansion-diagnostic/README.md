# C77-D | What did the apparent abbreviation success recover?

Only **12 of 1,842 required length increases** were recovered. Of the 1,360 correct changes made by the frozen C76-U predictor H, 1,348 used one and the same combining-mark to one-letter mapping across witnesses. This is not general abbreviation expansion. Lengths count Unicode code points after NFD normalization, not visible glyphs, pen strokes, sounds or semantic units. It is an after-the-fact diagnostic, not another independent successful calibration.

Source: [Burchards Dekret Digital](https://burchards-dekret-digital.de/html/project.html), Akademie der Wissenschaften und der Literatur, Mainz, [TEI data](https://gitlab.rlp.net/adwmainz/projekte/burchards-dekret-digital/data/-/tree/8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8/tei/mss), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Book I of the same eleventh-century Latin canon law collection in Bamberg (B), Frankfurt (F) and Vatican Pal. lat. 585 (Va). These are three witnesses, **not three independent works**. Only derived counts, hashes and our own code are included. The editor's expansion is a reference transcription, not a pixel-level measurement or guarantee of a historical reading.

## Evidence

| Witness | Required longer / same / shorter | Correct longer / same / shorter | Strong recurrence types | Correct / occurrences with strong recurrence | After dropping largest slot (types) |
| --- | --- | --- | ---: | ---: | ---: |
| B | 683 / 481 / 3 | 0 / 460 / 0 | 36 | 49 / 52 | 0 (one slot; exempt) |
| F | 654 / 476 / 1 | 12 / 468 / 0 | 20 | 28 / 33 | 2 |
| Va | 505 / 434 / 0 | 0 / 420 / 0 | 32 | 44 / 46 | 1 |

The five slots (B 1, F 2, Va 2) have three distinct source units, three distinct replacement strings and three distinct ordered pairs. Three slots are mark to single letter, one mark to two letters, one letter to one letter. These last two differ by source class or output length from each other and from all the single-letter mark replacements. The three remaining slots must therefore share the same pair. The letter-to-letter slot in Va damaged 7 correct forms and supplied no correct change.

## Is there an internal check without looking up editorial expansions?

For the unchanged C76-U slot choices, count distinct held source spellings absent from the training source vocabulary. Require a unique registered occurrence and at least three surrounding units in total. Weak recurrence means the hypothetical replacement spelling occurs in the union of training and held source vocabularies. Strong recurrence requires that spelling absent from training and present among the held sources. Repetitions do not inflate these counts; length was **not** used as a filter on the reference expansions.

The per-witness rule requires at least ten strong recurrences, at least five left after excluding the largest slot unless only one exists, H alone first for each recurring slot by raw strong count among **all** its candidates, and at least as many correct as incorrect recurring occurrences. Only B passed (with the exemption). In F one rival beats H in the first slot; H ties another candidate in the second. All three witnesses were required. We do **not** admit this check for use on unlabeled manuscripts. This does not cancel the separate plan to retest the fixed H rule on other material.

## Reproduction

In this directory on a POSIX machine with bash, Python and the same three verified XML files as in C71-A, set C71_DIR and C76_DIR to the earlier package directories (commits b083e0b and 9f41733); BDD_DIR points at the flat XML directory from C71-A. No network or write step. Earlier outputs are recomputed, not new observations. Only the three C77-D lines enter the comparison.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
cat "$C71_DIR/census71.py" "$C71_DIR/learn71.py" "$C76_DIR/frames76.py" diag77.py | python3 -I -B - "$BDD_DIR" | tail -n 3 | cmp - expected.jsonl
```

The assembled code, tested on the verified source bytes supplied in memory, matched all intermediate and final JSON lines. In the live staged calculation the exposure and recurrence receipts were frozen separately before checking the editorial labels. These labels had already been used in prior rounds. No original strings, substitutions or identifiers for individual occurrences are shipped.

1. Toy checks, then two prior hashes, witness slot arrays (source Unicode class L=0/M=1/Co=2/other=3, h, k, shared frames, output length and classes, equality to H for S/F/M/D/V/H), distinct source / output / pair counts.
2. Per witness: slot by S/F/M/D/V/H array of weak denominator and successes then strong denominator and successes; all-candidate digest; rival counts [better, tied including H, total].
3. Per witness: slot counts [fires, need, correct, incorrect, damaged, distinct, consistent, correct consistent, longer correct, equal correct, chapters with successes, largest success chapter], strong recurrence occurrence counts [fires, correct, incorrect, damaged], required changes [longer, equal, shorter].

Independent verification matched 293 shared values across three stages. It used all held source forms instead of only unseen forms when evaluating lookup: the training vocabulary enters the weak union and is excluded from the strong target, hence both give the same result.

Rule, exposure, recurrence, held and independent comparison SHA-256:
```
df61ad56f9734a98b0c8e1786969032eba72bc65ef68496a2c6956d208689456
155a54255d3327994d9b530c08a99771605119387a3f0ac4e2a69bd48e99c93f
b7b4460b8098fdd93e67c76f5df4310ac121c1cc05e4f7cf73750da60ee3d51d
ef7df7252083008fb5621d4b106c58e2108fdecbc21f527ede59d5510b69e30a
6202a43d90f0e8eee02a8940353b4ab1ec524cd95d1463440675c8cd5a2778cf
```
