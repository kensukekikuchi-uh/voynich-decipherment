# C89-P | Do the same expansion rules recur in other chapters?

**The joint test failed.** In two witnesses, selecting the same substitutions independently from the two chapter vocabularies retained nearly all the correct changes seen in C88-G. In Frankfurt, two input characters survived but both got the same expansion; correct changes dropped from 149 to 44, below the 64 errors. This is a follow-up on edited Latin, **not** evidence of how to read MS 408.

| Witness | Unseen raw occurrences | True increases | HT correct / wrong | S inputs / outputs | S correct / wrong | N correct / wrong | S passes both gates? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| B | 3379 | 683 | 175 / 140 | 5 / 4 | 170 / 111 | 0 / 0 | yes |
| F | 3068 | 654 | 149 / 96 | 2 / 1 | 44 / 64 | 0 / 0 | no |
| Va | 3192 | 505 | 101 / 83 | 5 / 4 | 101 / 81 | 81 / 13 | yes |

No originally correct spelling was damaged. For the separate control consisting of the editor's expanded forms, no dictionary made any change among 3,086 / 2,868 / 2,928 unseen occurrences. This does not mean all of those forms are complete historical spellings. The raw and expanded populations differ.

## Data and method

Use the three Book I XML witnesses B (Bamberg), F (Frankfurt), Va (Vatican) from [Burchards Dekret Digital, Akademie der Wissenschaften und der Literatur, Mainz](https://gitlab.rlp.net/adwmainz/projekte/burchards-dekret-digital/data/-/tree/8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8), CC BY 4.0. The first records in the script give exact names, source URLs and SHA-256. Only aggregate features and digests are distributed here. This is a calibration on an edited eleventh-century Latin source, not on images. Use the mutually linked 233 chapters in B document order. Alternate chapters, 117 for training and 116 for testing. Use the C71-A editorial filters, including invalidating words with unresolved markup, and the same C71-B held-out occurrences whose raw spelling did not occur in training.

For a training substring of one to four code points, its frames are the distinct left/right string pairs around it in the training vocabulary, retaining at least three other code points in total. Let N be the size of their union. For each single input x and replacement y not containing x, let a, b be their frame counts and m the intersection size. Consider every m ≥ 1. Rank by the exact hypergeometric upper tail for m or more, not as a calibrated significance probability. H takes the single best y per x, abstaining on exact ties, then requires length 2–4, m ≥ 3, 10m ≥ a and Nm ≥ 4ab. Never select a runner-up. Apply at exactly one eligible location per word; otherwise abstain. H uses only distinct observed strings, no output labels.

Let T and Y be the observed vocabularies of the 117 and 116 chapters. Infer H separately on T, Y, and Y minus T. HT uses the training dictionary alone. The primary S intersects the first two dictionaries by exact input and output. N intersects the first and third instead. Predictions are always evaluated on Y occurrences absent from T. S and N use spellings on the evaluation side, so this measures recurrence, not blind extrapolation. Dropping a rule can resolve ambiguity, so S need not be a strict subset of HT changes. Repeat in a separate channel using expanded forms alone.

Gate I requires at least two distinct inputs and two outputs, at least 30 correct changes, at least as many correct changes as errors, at least 5% of all positive increases recovered, positive net gain (correct minus damaged original) after any one chapter is removed, at least 12 nonzero chapters, one-sided chapter sign tail at most 1/200, and among single-output types at least ten correct and at least as many correct as errors. Gate II requires both populations nonempty, at least two inputs and outputs on the raw side, at least 30 raw changes, and the raw change rate strictly above twice the expanded rate. Both gates are required in S for all three witnesses. The sign test is nominal. The three witnesses transmit the same text, and earlier analysis has used its labels. HT passes in all three and N only in Va; neither rescues S.

## Offline replay

Use authorized local copies in a private directory with their original filenames. Python 3.12, Unicode 15.0, assertions enabled, standard library. Run from this folder, no network or file writes:

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B replicate89.py "$BDD_XML_DIR" | cmp - expected.jsonl
```

Line 1: synthetic checks and six input summaries. Line 2: counts and digests for HT, HY, H(Y minus T), S and N, joint prediction digests, and distinct output counts for S and N. Line 3: HT, S and N in order, each with raw metrics, true increase count, expanded metrics, gate I, gate II. Each metric row stores a digest, total, all discrepancies, correct and wrong changes, previously correct damage, net gain, least leave-one-out gain, positive/zero/negative chapter counts, sign numerator and denominator, single- and multi-output type counts, then correct/wrong/damaged counts on the single-output types. Use arbitrary-precision integers.

The staged run used one RAM read per pinned XML, confirming the first two line digests before continuing. The offline wrapper substitutes the two recorded digests for manual confirmations and the three local files for the RAM input adapter. It was compiled and the digests checked against the staged outputs; no new execution on local originals is claimed. No words, keys, or individual positions are distributed.

A second implementation agreed on 465 shared fields: 36 input, 78 prediction and 351 evaluation. The shared input agreed after excluding the separate synthetic wrapper; prediction and evaluation outputs agreed byte for byte.

SHA-256 of the protocol, three primary manifests, and independent comparison:
```
ac7ebb4545c7f555f633ea58b1d4d4db3edd6ec40b60ac5c9862afcaba8dd2a3
8b06aa7165bafc1790a159dc2361cb53c9e659ea7c176f1acbcb3dca7ba37bf9
e53dbc6a5bc5449a6b3b83ea4cbfa9986c467b2b38b20a825ad329b475bca9e7
784207a36d9eff57c34e586f1bb155998b32bec334f37991c1ef8f7dd2b7c6da
d8529dfc57595e2505d0a02fd25245e871147a57c6e946beeeb957a1145f113b
```
