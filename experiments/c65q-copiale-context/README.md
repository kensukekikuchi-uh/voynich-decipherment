# C65-Q | Recovering hidden separator roles from another book

**On the historical Copiale control, the German novel model recovered 23 of 27 separator types without being told their identities.** Of 2,898 proposed words, 1,825 matched in order within the corresponding plaintext line. For sequences of input symbols not predicted as words in training, 876 of 1,667 matched. This is a partial recovery of an already deciphered cipher, not a reading of MS 408.

## Why this is a follow-up

The original C62 trial used adjacent frequencies from an unrelated book. It missed its 75% separator-type criterion with 19/27. After seeing that failure we registered this second training procedure, keeping the samples and criteria unchanged. The same held pages were reused, so independent code agreement is not independent historical replication. No words of the historical plaintext were used to estimate the historical mapping. The German file supplies the synthetic controls and the answer check only.

| Historical C | Outside model | Matched types / proposed / reference | Matched occurrences / proposed / reference | In order / proposed | New, in order / proposed |
|---|---|---:|---:|---:|---:|
| C62 | G | 19 / 19 / 27 | 3,640 / 3,640 / 4,326 | 1,518 / 2,636 | 706 / 1,592 |
| C65 | G | 23 / 23 / 27 | 3,952 / 3,952 / 4,326 | 1,825 / 2,898 | 876 / 1,667 |
| C62 | M | 19 / 19 / 27 | 3,640 / 3,640 / 4,326 | 307 / 2,636 | 72 / 1,592 |
| C65 | M | 22 / 22 / 27 | 3,976 / 3,976 / 4,326 | 602 / 2,905 | 156 / 1,650 |

Under G, both rates increased: 57.59% to 62.97%, and 44.35% to 52.55%. Under M, many separator occurrences were also recovered but neither in-order fraction cleared its threshold on C. Reference-role matches count occurrences of a *type* in the inventory; they are not an adjudication of every historical use. In-order matches are longest common subsequences, not word-by-word alignments or percentages of the complete plaintext. The six C65 trials combine three overlapping inputs and two external books, not six independent manuscripts.

## Procedure and fixed checks

1. Hold out every third page starting at page 3. Fit on every third starting at page 2. Use C as the historical input, A and B as one-name and multiple-name controls derived from the corresponding German pages. Fit the outside text on groups of eight words from its first block, using a 27th character between words. In C the script sees cipher symbols, not role names. Verify the preceding C62 inputs and all six deterministic estimates with their prediction digests before refinement.
2. From each chosen assignment minimize training cost one input type at a time. At each update test all 27 possible outputs. Score the letter or end using up to three preceding output characters, interpolating each order with eight observations at the next shorter context and using add-one smoothing at order zero. Charge the cost of selecting an input alias by its training frequency plus one within the assigned letter. Round each component up separately in units of 1/65536 bit. An omitted input resets context without creating a new start marker. After eight alternating sweeps choose among the initial and eight end states by lowest cost, breaking ties lexicographically. This is not a global optimum claim.
3. Regenerate all estimates and predictions before consulting the answers. Keep pieces of at least two mapped letters between predicted separators; exclude pieces containing an unmapped input. For NEW, remove input sequences predicted as words during training. Require at least 1,500 and 600 predictions and at least 30% and 10% in-order agreement respectively. Both require an inclusive upper fraction <=1/1,000 over the exact product of within-page cyclic shifts and a positive margin when any single page is omitted. Require 75% precision and recall for both separator types and occurrences, and >=80% accurate symbol assignments on each synthetic input.
4. G passed 3/3, including A at 25/27 and B at 73/77 exact names. M passed 0/3: B passed both word criteria but reached only 61/77 names. Neither the comparison nor any statistic here identifies a language or confirms an unobserved mapping in another manuscript.

## Sources

* M: [Promptuarium medicinae](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm), Magdeburg, 1483; Middle Low German. Use the Giessen-hosted transcription associated with the Seidensticker edition (1990) for personal, scholarly, noncommercial work only, keeping its header intact. HTML wrappers differ; the reader checks the complete preformatted block **including** the notice, then the lines and their original labels. There are 11,342 lines and 65,051 word positions on leaves 1–72. M is not Macer.
* G: [Grimmelshausen, Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0), 1669, via the Borcherdt edition of 1921. [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data); [record](https://textgridrep.de/browse/4gss0.0) under CC BY 4.0, TEI referring to CC BY 3.0. Count 751 paragraphs across six books, 190,608 word positions. Neither the edition nor the language is treated as contemporary with the manuscript.

Use normalized letter sequences and keep unusable words as null positions. The split is M leaves 1–36 / 37–54 / 55–72 and G books I–III / IV–V / VI. The three blocks have 32,187 / 16,504 / 16,360 and 92,845 / 59,483 / 38,280 positions. G's final block includes two null positions. Both readers pin the entire sequence per block and do not use the second and third blocks to select the reference model.


Use Stockholm University's [Copiale project](https://www.su.se/english/research/research-catalogue/research-projects/d/decipherment-of-historical-manuscripts/the-copiale-cipher): [cipher](https://www.su.se/download/18.4347052c19c47d1ff802df4/1771944422949/copiale-transcription%20%281%29.txt) and [deciphered German](https://www.su.se/download/18.4347052c19c47d1ff802df0/1771943955387/copiale-deciphered.txt). Input byte lengths and digests are checked by the script. The separator convention is informed by the key figures in [Knight, Megyesi & Schaefer (2011)](https://aclanthology.org/W11-1202.pdf) and the positional checks in C53–C54. A role label does not disambiguate a symbol at every occurrence.


## Offline replay

From this directory with the cited inputs obtained separately and kept outside the repository, use CPython 3.12.16 and NumPy 2.3.5 on Linux. The script does not download or redistribute the inputs, save decoded text or write to the repository.

```bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum -c SHA256SUMS
python3 -I -B replay65.py "$COPIALE" "$GERMAN" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" | cmp summary65.jsonl -
```

Three lines, compact sorted JSON with LF: input and test checks; [best cost, output count, mapping and history digests, two prediction digests]; then [correct names or null, separator type counts, occurrence counts, two in-order rows, decision]. Each in-order row contains the number predicted, in-order matches, upper numerator and denominator, minimum page-deletion margin numerator and denominator, shift and distribution digests, decision. Keep arbitrary-precision integers.

* C65: 7486 bytes, SHA-256 4c7142c4aa313e9f30283660e8c24f96b8eb49a9aacd3968104447d832fe4ac3
  * Input, fit, assessment manifests: fc18ab7975f00e39337cd4381bd9617054feacd91e7f7ec9113435f1e0cc9e16, 6e41059f7b71d75618d7beb451167210008bfbea26dc147a2b5305d8927f18ac, b37f60d14c8bb7cdf000ba7ab1bb9d6c6e1b2319c4e0bf2db08aaac93321a1f1.
* Initial estimates: c3594ccc4d93c05bba55c598423fefa4f9a165c8c0614ee25e368b18b93c909a. Refined estimates: 5c95053aa3a9ad7c98585b73414b633c85a8b28d463ebc01b92e5ac2edea0f43. Assessment: 72bd68727879f28a43012fcc9268e528308ae936f256d361d5dda2def33fccfb.
* A separate implementation agreed on all six histories, twelve prediction digests, unbounded integer comparisons and decisions. Comparison-manifest SHA-256 ea2afdb7b5ac1175a068d7e4a26b825d18d3abd7dc324783eaade90da5e1afc5.
