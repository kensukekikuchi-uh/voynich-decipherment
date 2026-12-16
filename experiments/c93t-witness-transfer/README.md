# C93-T | Do growth rules transfer between Latin witnesses?

**Yes, partially, within this edition of one book.** The intersection of the two other training dictionaries met all three predeclared conditions for every recipient. The raw spelling of each test word is absent from all three training vocabularies. There are still 240 incorrect changes across the three tests. These are neither three independent works nor a proposed reading of MS 408.

| Recipient | Test occurrences | True increases Z | Rule inputs / outputs | Correct / wrong changes | Correct / Z | Frequency control correct / wrong | Own-dictionary correct / wrong |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bamberg | 3,174 | 616 | 4 / 3 | 153 / 95 | 24.8% | 38 / 210 | 162 / 116 |
| Frankfurt | 2,834 | 571 | 5 / 4 | 129 / 86 | 22.6% | 30 / 185 | 133 / 81 |
| Vatican | 2,998 | 438 | 5 / 4 | 86 / 59 | 19.6% | 12 / 133 | 88 / 71 |

The primary rule did not damage any originally correct spellings. Its least net gains after leaving out one chapter were 140, 118 and 80. In the separate channel using expanded text as both input and target, none of the methods changed any of 3,026 / 2,727 / 2,860 test occurrences. The two channels do not have the same populations. The result does not show superiority to the recipient's own training dictionary. It does not reverse the failure in C89-P, which intersected sources of a different kind and used different exclusions.

## Data and method

Use the three Book I XML witnesses B (Bamberg), F (Frankfurt), Va (Vatican) from [Burchards Dekret Digital, Akademie der Wissenschaften und der Literatur, Mainz](https://gitlab.rlp.net/adwmainz/projekte/burchards-dekret-digital/data/-/tree/8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8), CC BY 4.0. The first records in the script give exact names, source URLs and SHA-256. Only aggregate features and digests are distributed here. This is a calibration on an edited eleventh-century Latin source, not on images. Use the mutually linked 233 chapters in B document order. Alternate chapters, 117 for training and 116 for testing. Use the C71-A editorial filters, including invalidating words with unresolved markup, but exclude test occurrences seen in *any* training witness (within each channel). Length means NFD code points, not pen strokes.

For a training substring of one to four code points, its frames are the distinct left/right string pairs around it in the training vocabulary, retaining at least three other code points in total. Let N be the size of their union. For each single input x and replacement y not containing x, let a, b be their frame counts and m the intersection size. Consider every m ≥ 1. Rank by the exact hypergeometric upper tail for m or more, not as a calibrated significance probability. H takes the single best y per x, abstaining on exact ties, then requires length 2–4, m ≥ 3, 10m ≥ a and Nm ≥ 4ab. Never select a runner-up. Apply at exactly one eligible location per word; otherwise abstain. H uses only distinct observed strings, no output labels.


In each channel, train on the 117 chapters only. For each recipient infer the rules from the other two witnesses in B, F, Va order excluding that recipient. For controls only, also infer a dictionary from the recipient's training material. X is the exact intersection of the two donors. J combines them and drops all conflicts. L and R are the individual donor tables. F keeps the inputs of X but chooses among all length 2–4 hypotheses with m ≥ 1 in either donor by maximum sum of b, counted in a donor only if that pair is a candidate there, breaking ties lexicographically. O uses the recipient's own table. X and F have identical change masks. The evaluation-side forms are used for filtering and application, not to choose rules.

Gate I requires at least two distinct inputs and two outputs, at least 30 correct changes, at least as many correct changes as errors, at least 5% of all positive increases recovered, positive net gain (correct minus damaged original) after any one chapter is removed, at least 12 nonzero chapters, one-sided chapter sign tail at most 1/200, and among single-output types at least ten correct and at least as many correct as errors. Gate II requires both populations nonempty, at least two inputs and outputs on the raw side, at least 30 raw changes, and the raw change rate strictly above twice the expanded rate. Gate III requires net gain strictly greater than F. All three gates are required for X in all three witnesses. The chapter sign tail is nominal; the edition, linked chapters and past analysis are shared. This is a follow-up with known data, not an unseen-book trial.

## Offline replay

Use authorized local copies in a private directory with their original filenames. Python 3.12, Unicode 15.0, assertions enabled, standard library. Run from this folder, no network or file writes:

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B replicate93.py "$BDD_XML_DIR" | cmp - expected.jsonl
```

Line 1: synthetic checks and six summaries of the union vocabulary and filtered population. Line 2: six rows per channel, in order X, J, L, R, F, O: number of inputs, number of distinct outputs, rule digest, output digest. Line 3: the same methods per recipient, each with raw metrics, Z, expanded metrics and gates I, II, III. Each metric row stores a digest, total, all discrepancies, correct and wrong changes, previously correct damage, net gain, least leave-one-out gain, positive/zero/negative chapter counts, sign numerator and denominator, single- and multi-output type counts, then correct/wrong/damaged counts on the single-output types. Use arbitrary-precision integers.

The staged run used one RAM read per pinned XML, confirming the first two line digests before continuing. The offline wrapper substitutes the two recorded digests for manual confirmations and the three local files for the RAM input adapter. It was compiled and the digests checked against the staged outputs; no new execution on local originals is claimed. No words, keys, or individual positions are distributed.

A second implementation agreed on 900 common fields: 36 pre-fit, 144 prediction, 720 evaluation. Common pre-fit data agreed after excluding separate synthetic wrappers. Both later outputs agreed byte for byte.

SHA-256 of the protocol, three primary manifests and independent comparison:
```
de0be560ebaf09e102d68718ba6e7aa5af51cb8476413ba017d18e94bb6742d7
63b23d67c171ed85753a35e75dcae88ee56e50d255994afe2abe373460309e0a
859c3b5bf65389f06a01e6d20bc9de1b6b4f7ee79885e13c50815c4fbb7f94ac
1f344e12dd3a9d9462b9162a78b326491728b02bb6813e4cf2cb3c87451b0e50
8f2ebadc14134b2b4b7d2ee0012905f2c955f2ae2a786d8e39797c4013abf9bf
```
