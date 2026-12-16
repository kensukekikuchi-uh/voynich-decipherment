# C71-A/B/C | Finding an abbreviation is not reading it

A purely spelling-based rule often selected **words that needed an expansion**, but nearly always chose the wrong expansion. Removing the eligibility filter would have kept far more correct candidates. This is a calibration on medieval Latin, not a result on MS 408.

## Data, unit and split

Source: [Burchards Dekret Digital](https://burchards-dekret-digital.de/html/project.html), Akademie der Wissenschaften und der Literatur, Mainz, [TEI data](https://gitlab.rlp.net/adwmainz/projekte/burchards-dekret-digital/data/-/tree/8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8/tei/mss), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Book I of the same eleventh-century Latin canon law collection in Bamberg (B), Frankfurt (F) and Vatican Pal. lat. 585 (Va). These are three witnesses, **not three independent works**. Only derived counts, hashes and our own code are included. The editor's expansion is a reference transcription, not a pixel-level measurement or guarantee of a historical reading.

C71-A admits only chapter triples whose six reciprocal links each specify exactly the corresponding chapter among the other two witnesses. Order by B: 233 triples, alternate 117 training T and 116 held Y. Normalize each text fragment to lowercase NFD; use individual letters, combining marks and private-use code points as units. Align diplomatic a and expanded e within the same word slot via vetted TEI choices, not string alignment. Keep shared text on both sides. Unknown markup blocks the slot. Paragraphs do not join. The programs specify the exact whitelist and exclusions. Hash the exposure and annotated slots separately. No cross-witness word matching.

## C71-B: unlabelled spellings only

From T's set V of distinct a, collect distinct frames (u,v) such that uxv and uyv both occur, |u|+|v| >= 3, x is one unit, y contains 1 to 4 units and no x. Let m count these frames, h and k the numbers of V types containing x and y respectively. Require m >= 4, at least two distinct immediate neighbors on each side (an edge is a neighbor), k >= 2h and 20m >= h. For each x take the unique maximum of m^2/k among eligible y; abstain on ties. The primary S changes words containing just one occurrence of a registered unit, the secondary F changes all registered occurrences simultaneously, and R rotates outputs once on the ordered x list and applies the S mask. R is vacuous for a single registered unit.

Score only occurrences of held spellings absent from training V of the same witness. All predicted strings are hashed and replayed before the held expansions are checked. In the table, "needed among changed" is the number whose raw spelling differed from e, not the number of correct predictions.

| Witness | Valid T / Y | Unseen Y | Needed overall | Needed among changed | Correct S | Wrong S | Previously correct ruined |
|---|---:|---:|---:|---:|---:|---:|---:|
| B | 10,226 / 10,554 | 3,379 | 1,167 | 602 / 602 | 0 | 602 | 0 |
| F | 9,182 / 9,676 | 3,068 | 1,131 | 584 / 584 | 12 | 572 | 0 |
| Va | 9,918 / 10,105 | 3,192 | 939 | 521 / 528 | 0 | 528 | 7 |

Neither S nor F passes in any witness. The rule requires at least two registered units, at least 30 exact corrections and at least as many corrections as wrong changes, coverage of at least 5% of all changes needed, and net correct gain J (corrections minus ruined) exceeding R and positive upon any single chapter deletion. Also require >= 12 nonzero chapters with inclusive one-sided chapter sign tail <= 1/200. On unambiguous held a types require at least ten exact corrections and no more wrong changes than corrections. The sign calculation is a reference model, not a proven sampling law. For the Frankfurt witness the net gain of 12 for S is spread over just eleven nonzero chapters.

## C71-C: post hoc diagnosis using labels

Keep the S mask. A strict replacement is an exact correction confined to that one location, with a legal y as above. L0 takes the most frequent strict expansion by x from **annotated** T; L2 conditions on its two nearest neighbors with at least three strict observations, falling back to L0. Lexicographic ties; abstain if no label. The ceilings use Y answers and are not forecasts.

| Witness | Strictly fixable | True y proposed | Still eligible | L0 exact | L2 exact | Y ceiling L0 / L2 |
|---|---:|---:|---:|---:|---:|---:|
| B | 503 | 464 | 0 | 460 | 490 | 460 / 501 |
| F | 484 | 481 | 12 | 480 | 481 | 480 / 484 |
| Va | 461 | 460 | 0 | 420 | 453 | 420 / 460 |

Both labelled rules ruined zero already-correct words. The original filter, not a missed tie after filtering, lost 464, 469 and 460 strict answers that were present in the candidates. C does not upgrade B or establish that the editor's readings can be found without labels.

## Offline reproduction

Use the three files named in `ids` in `census71.py` (URLs and expected SHA-256 pinned there). Supply their containing directory as BDD_DIR. From this folder with CPython 3.12.16, Unicode 15.0.0, assertions enabled, standard library only:

```sh
sha256sum -c SHA256SUMS
cat census71.py learn71.py diagnostic71.py | python3 -I -B - "$BDD_DIR" | cmp - expected.jsonl
```

The scripts share one namespace, read only those three files, verify before parsing, do not access the network, and emit eight lines of compact sorted ASCII JSON with LF. Expected aggregate output: 5,107 bytes, SHA-256 ef2359705dcc193d238b4f2e543893c6964f8c5f98116f82dfcab7a10e26de35. The verification run supplied the same checked inputs in memory. The three frozen stages were also implemented independently; replay here is not an additional experiment.

1. A synthetic checks and Unicode version.
2. A triplet-order digest and T/Y rows: chapters, paragraphs, slots, valid, distinct a, lengths a/e, annotated, a!=e, unseen, unseen requiring change, input and annotation digests.
3. B synthetic checks and exposure rows: V size and digest, unseen count, unseen type count, ordered slot digest.
4. B fit rows: candidate count and digest, eligible and registered counts, registration and prediction digests.
5. B held: S/F/R rows then two pass flags. Row = position digest, N, needed, correct, wrong, ruined, J, minimum leave-one-chapter J, positive/zero/negative chapters, sign-tail numerator/denominator, unambiguous/ambiguous type counts, unambiguous correct/wrong/ruined.
6. C checks, proposal, registration and mask digests.
7. C fit: fired T, strict T, distinct strict mappings, strict observation and prediction digests.
8. C held: row digest, N, totals [needed, fired, relaxed, strict, proposed, eligible, S/L0/L2 correct, L0/L2 ruined], L0/L2 ceilings, diagnostic flags [detection, strict feasibility, L0, L2]. Relaxed permits any replacement length including zero, but disallows overlapping unchanged flanks. Detection means at least 30 fired, >=90% needed among fired and >=1/3 recall. Each other flag requires at least half of fired-and-needed instances, with strictly fewer ruined than correct for the two predictors.

## Audit receipts

Rule, pretest, fit if applicable, outcome and independent comparison SHA-256 respectively:

```
A
5f031ff0034ec3153fbf0741aa75252a0a8cc628780a3a88fb8ace366a7c0552
7c902fd3ff26f1f8f457543321a62e54a9988d66b600892cec1a3e384ac286d4
440663fa9a14cf30c3f4432e75825bbc8dbc2605ec20fd091d24a2184c3de041
bc63135ab099b51a82164e558221188a0fe3a36ee9946a18861c63b15c070853
```

```
B
f47bea2adef527a853e1722d34f1192b0597d9e3d9782d0daaa0adb3fe68bcba
e49ac8bcb4be17c8a95d3c6d32b5601309db923995b242d98e37f301b825a73c
3137129db66e8f9c43569ad44a5625a9d271c79c33a5193b68113d77a892f9a3
6c295c386701426f299e761fa2fed1e497470f236c57e80be7fb16ee5d2126b6
64eca0b53943c0590c31106f5490efcc33143807ecc64a396a9d6f84c309509d
```

```
C
823e3b7ea8e88e07475b73598c6dd913c658b5c7858e7c41e24e338aec828131
d94770854538d30dbee40246218e9301825b1bd8bd9c04fa0e8ad91b7febd910
a5f8bb0b418df6aac0aae20c8ff8c12fcae27ccc19c4f80a0bf176ada6f15434
491aff3d79600fe5df548a5fa98ca031519a60376b31bdd3bf60ff15334db180
8acf4511af8f98e47628daa343899c541b69d1eee07d680c2d3d7b97e6a6fdf7
```

The C held row and fit matched byte-for-byte; mask-only digests were not stored separately on the second side, but firing is part of the common position digest. No equivalence claim is made for arbitrary TEI beyond these pinned inputs.
