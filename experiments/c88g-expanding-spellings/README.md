# C88-G | Can a raw spelling inventory predict genuine length increases?

**Result.** The H rule made 175, 149 and 101 correct length-increasing changes on unfamiliar spellings in three Latin witnesses. Each passed the registered calibration. This is neither a new language identification nor evidence that MS 408 uses this system. The manuscripts transmit the same work. Their annotations had been studied previously, so the follow-up is exploratory.

| Witness | Unseen occurrences | Length increases needed | Correct H | Wrong changes | Previously correct damaged | Correct frequency control | Best possible in T3, optimistic |
|:--|--:|--:|--:|--:|--:|--:|--:|
| B | 3379 | 683 | 175 | 140 | 0 | 49 | 337 |
| F | 3068 | 654 | 149 | 96 | 0 | 38 | 221 |
| Va | 3192 | 505 | 101 | 83 | 0 | 17 | 166 |

H changed 315, 245 and 184 spellings respectively. The table's errors were incorrect changes to forms needing some correction; they are not additional losses of a previously correct form. H was correct on 54.9–60.8% of its changes and on 20.0–25.6% of all length increases. It did not solve most abbreviations. These totals concern Unicode code points after lowercase and NFD normalization, not physical glyph counts. The wider-only diagnostic G added one correct and one incorrect change in B; it did not change aggregate scores in F or Va.

## Data and method

Use the three Book I XML witnesses B (Bamberg), F (Frankfurt), Va (Vatican) from [Burchards Dekret Digital, Akademie der Wissenschaften und der Literatur, Mainz](https://gitlab.rlp.net/adwmainz/projekte/burchards-dekret-digital/data/-/tree/8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8), CC BY 4.0. The first records in the script give exact names, source URLs and SHA-256. Only aggregate features and digests are distributed here. This is a calibration on an edited eleventh-century Latin source, not on images. Use the mutually linked 233 chapters in B document order. Alternate chapters, 117 for training and 116 for testing. Use the C71-A editorial filters, including invalidating words with unresolved markup, and the same C71-B held-out occurrences whose raw spelling did not occur in training.

For a training substring of one to four code points, its frames are the distinct left/right string pairs around it in the training vocabulary, retaining at least three other code points in total. Let N be the size of their union. For each single input x and replacement y not containing x, let a, b be their frame counts and m the intersection size. Consider every m ≥ 1. Rank by the exact hypergeometric upper tail for m or more, not as a calibrated significance probability. H takes the single best y per x, abstaining on exact ties, then requires length 2–4, m ≥ 3, 10m ≥ a and Nm ≥ 4ab. Never select a runner-up. G restricts to length 2–4 before ranking. For their two controls select the length 2–4 candidate with greatest b for each registered x, breaking ties by code-point order. The controls use all length 2–4 candidates with m ≥ 1, not just the top lengths. Predict a replacement only if a registered input occurs at exactly one location in the word. Label information is not used to choose the substitutions.

D includes every true increase expressible by an allowed single replacement at one location; M and T3 additionally require m ≥ 1 or m ≥ 3. Each reports the number of eligible occurrences, distinct x, and the sum of the most frequent true y counts per x. This last number permits perfect selection of when to abstain and is only an upper bound, not an achievable dictionary result. The gate requires at least two registered inputs, at least 30 correct changes C, C no smaller than all wrong changes W, C at least 5% of all true length increases, a net gain (C less damaged correct forms) strictly above its frequency control and positive with any one chapter removed, at least twelve nonzero chapters and a nominal one-sided sign tail at most 1/200. Among raw types having just one annotated output, at least ten correct changes and at least as many correct as wrong are required too. All three witnesses must pass H. Group independence and cross-work performance are unverified.

## Offline replay

Use authorized local copies in a private directory with their original filenames. Python 3.12, Unicode 15.0, assertions enabled, standard library. Run from this folder, no network or file writes:

```bash
set -o pipefail
sha256sum -c SHA256SUMS
python3 -I -B expand88.py "$BDD_XML_DIR" | cmp - expected.jsonl
```

The three lines are synthetic and input checks, fitted and prediction receipts, and evaluation. Each witness on line three has method rows H, FH, G, FG, the length-increase count, D/M/T3 triples and two gate booleans. A row stores a digest, total, all discrepancies, correct and wrong changes, previously correct damage, net gain, least leave-one-out gain, positive/zero/negative chapter counts, sign numerator and denominator, single- and multi-output type counts, then correct/wrong/damaged counts on the single-output types. Use arbitrary-precision integers.

An independent implementation reproduced all 291 shared fields: 15 inputs, 24 fit fields and 252 held-out fields. Its input block matched after removing the main synthetic wrapper; its two other lines matched byte-for-byte. A read-only RAM adapter for the three pinned XML files reproduced all 3,593 output bytes with the noninteractive verifier. The command above operates on separately obtained files. No literal word list, deciphering table or position-level votes are included.

SHA-256 of the protocol, three primary stage manifests, independent comparison manifest:
```
136afd235e5f018cdf45a98e9e679ecfc496044af3b64115610b98f9002e4536
f8e8b17ed7a838b383f5afa4f2ec52c26b5493c5d31fe57f24931c485634dca8
da9aa025f6d2bdd82629479628b35316b630cc3cbdff5b1a3ef36d9ad3b23162
5006c977afdd6805e9354ae8923bbad2c8b7ecca7517c824c19997f4e00f1209
a5b70a5b1aa992aabdb80a61495fa953ec6e43e24423d2f7b5353ada5cefece1
```
