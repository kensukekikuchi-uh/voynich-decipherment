# C96-B | Can abbreviation rules travel to a new volume and witness?

**Partial transfer succeeded in this fixed Latin edition.** The primary target was Cologne, Book VI of Burchard's Decretum. Neither the manuscript nor this book contributed to the rule set. Of 432 test occurrences whose editorial expansion is longer than the input in NFD code points, the frozen rules restored 174 exactly (40.3%). They also made 83 wrong changes. The frequency comparator restored 4 of the same 257 changed positions. The rules do not recover the whole text.

| Book VI witness | Eligible raw occurrences | Need any change | Need length increase | Exactly corrected | Wrongly changed | Correct / increases | Correct by frequency | Least net gain if one chapter left out |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Cologne K (primary) | 1,742 | 730 | 432 | 174 | 83 | 40.3% | 4 | 153 |
| Bamberg B | 1,692 | 558 | 326 | 74 | 66 | 22.7% | 26 | 62 |
| Frankfurt F | 1,630 | 686 | 405 | 111 | 65 | 27.4% | 33 | 99 |
| Vatican Va | 1,627 | 648 | 380 | 105 | 54 | 27.6% | 28 | 92 |

None of the changed positions broke a previously correct form. Applied separately to expanded text with its own training and eligibility filter, the rules made no changes among 1,620 / 1,594 / 1,605 / 1,592 occurrences in the same witness order. Not every discrepancy is a length increase. There were 33 / 26 / 27 / 27 chapters with positive net gain and none with negative net gain, out of 49 per witness. The sign calculation is nominal. Chapters share source material; distinct manuscripts do not make these independent works.

## Data and method

[Burchards Dekret Digital, Akademie der Wissenschaften und der Literatur, Mainz](https://gitlab.rlp.net/adwmainz/projekte/burchards-dekret-digital/data/-/tree/8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8), CC BY 4.0. [Cologne record](https://burchards-dekret-digital.de/html/ms-item.html?document=K). Use the seven unmodified XML files specified in `files1` and `files6` of the script, sorted B/F/Va and B/F/K/Va respectively. Check lengths and Git blob identifiers; the Book VI raw SHA-256 digests are in line 3 of the expected output. The 117 odd-ranked chapters in B document order out of 233 mutually linked Book I chapter triples provide the training vocabularies, one per witness. Normalize to lower case and NFD, use C71-A's paired TEI filters, and separate original and expanded channels. No expansion targets are used to learn mappings on the original side. In Book VI use every paragraph in a chapter, dropping invalid slots and previously seen *whole input forms* in the union of all three training vocabularies, separately for each channel.

For a training substring of one to four code points, its frames are the distinct left/right string pairs around it in the training vocabulary, retaining at least three other code points in total. Let N be the size of their union. For each single input x and replacement y not containing x, let a, b be their frame counts and m the intersection size. Consider every m ≥ 1. Rank by the exact hypergeometric upper tail for m or more, not as a calibrated significance probability. H takes the single best y per x, abstaining on exact ties, then requires length 2–4, m ≥ 3, 10m ≥ a and Nm ≥ 4ab. Never select a runner-up. Apply at exactly one eligible location per word; otherwise abstain. H uses only distinct observed strings, no output labels.

The primary consensus X uses two or more registering witnesses with no dissent. A third abstention is allowed; a conflicting third vote disqualifies. Five distinct inputs map to four distinct outputs. J requires one or more registering witnesses without dissent; L requires three. F uses X's inputs but chooses the candidate with largest summed b in donors where that growth pair has at least one shared frame, breaking ties lexicographically. The three single-witness methods are diagnostics. The code verifies that X and F change exactly the same positions.

Gate I requires at least two distinct inputs and two outputs, at least 30 correct changes, at least as many correct changes as errors, at least 5% of all positive increases recovered, positive net gain (correct minus damaged original) after any one chapter is removed, at least 12 nonzero chapters, one-sided chapter sign tail at most 1/200, and among single-output types at least ten correct and at least as many correct as errors. Gate II requires both populations nonempty, at least two inputs and outputs on the raw side, at least 30 raw changes, and the raw change rate strictly above twice the expanded rate. Gate III requires net gain strictly greater than F. X must meet all three gates on K and on at least two of B/F/Va. All four witnesses met them. The design does **not** establish that pooling improves on any particular donor, or that the ranking recovers the historical act of writing. These are editorial transcriptions of one work, with possible quotation overlap, shared tagging and untested textual relatedness. This is not evidence of the language, meaning or abbreviation conventions of MS 408.

## Offline replay

Bash in this directory, Python 3.12 with Unicode 15.0, standard library, assertions enabled. Set BDD_XML_DIR to the directory containing the seven flat original filenames, not their parent folders. No downloads, source changes, individual readings or rule tables in the output.

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B transfer96.py "$BDD_XML_DIR" | cmp - expected.jsonl
```

Four compact JSON lines, sorted keys, ASCII plus LF. (1) Book I input digests and vocabulary counts and digests. (2) Two seven-method arrays (including six single-witness rows validated against earlier training checks) in X, J, L, F, B, Fra, Va order: input count, distinct output count, rule digest. (3) Book VI raw digests, chapter/paragraph/slot counts and channel summaries: eligible types, occurrences and chapters, input digest and seven prediction digests. (4) Census and seven per-witness assessments, each with raw metrics, number of true length increases, expanded metrics and gates I, II, III. Each metric row stores a digest, total, all discrepancies, correct and wrong changes, previously correct damage, net gain, least leave-one-out gain, positive/zero/negative chapter counts, sign numerator and denominator, single- and multi-output type counts, then correct/wrong/damaged counts on the single-output types. Use arbitrary-precision integers.

Both calculation teams locked their independent Book I fits before either requested Book VI. These were designated unseen Book VI files for this project; the study itself was not prospectively registered with any external body. The calculation uses RAM-only source input. The offline wrapper checks the three staged pre-evaluation digests directly in place of manual confirmations. Its syntax, serialized digests and gates were rechecked; the local-file command is not a separate execution on the original XML files. No individual readings or source documents are included.

The independent checker initially stopped at a combined licence-validation predicate on K before extracting the target text. The exact failed subcondition was not logged. It retained that stop receipt, separately locked an amended header check, regenerated the identical training input and rules, and confirmed the CC BY 4.0 URI in both the licence target and its nested reference target for all four Book VI XMLs. The four common outputs matched byte for byte in the two implementations, covering 1,340 fields (18 input, 42 fitted, 108 predicted, 1,172 assessed).

Protocol, inventory, four primary manifests, independent stop, amendment and comparison SHA-256, in that order:
```
b8d2973bf8c568d51f825417ff00305223a49326a1b337e4e3a8739863d4513c
bbfc23a1077e58cae402b11ba8f7575a70c25a9809789f4a1a1ed6ebf3f0af78
e0b3d51388b237afe6746c00be6f1451fc280fd5c2e16648e29ae540cbd3ce81
13fa106b7dba181f1def6c42c6d886f97b0a96bbd69b4c832940d0edd9facc85
77edc426b742231072af84184320affe292b108d579798b346e863fa7fc31058
ae9767f648907b071fe65cae0fc992305d55d5bced01b41e63d42c909233bdb0
b0cccc3b0027e8f30b3135b69c7e4d9ede013d25bb98ed584fc6b83821f45146
f28035298e87179620fa454ff597258079a2d0d013a6f3c8067b21547b3b51b9
72c4dff7bf5516591db6473aa9f6c7c1be2a6b1b91d4cd9cb7aa014850686966
```
