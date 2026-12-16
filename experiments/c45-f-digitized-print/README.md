# C45-F | Blind check against a medical edition with an unusable text mapping

**This is a positive control, not a Voynich reading.** A pair model trained on a Latin text recovered the normalized labels of all ten frequent glyphs and all 88 eligible new word types in a digitized Italian pharmacopoeia. The Italian reference gave eight correct labels, but just 12 correct types. The better score does not identify the language. Unlike the recoded controls in C42, no deliberate ciphertext transformation was applied to this receiver. This is a modern character-encoding problem, not evidence of an early modern cipher.

|Reference model|Correct letters / 10|Correct held types / 88|Dictionary matches / 88|Reassignments at least as good / 4,095|
|:--|--:|--:|--:|--:|
|Latin (L)|10|88|19|0|
|Italian (I)|8|12|8|0|

Two wrong high-frequency assignments affected 76 of the 88 tested types. A low permutation rank and a large number of correct letters can coexist with a poor restoration. A correct spelling need not be a dictionary headword, and matching a dictionary is not a translation. The held types use only the ten selected glyphs; 2,204 other new types were outside this test. These are distinct extracted strings, not 88 independent attestations or a recovery of all pages.

## Receiver and independent ground truth

Olimpia Fittipaldi (ed.), [Il Nuovo Ricettario Fiorentino (1498)](https://www.pluteus.it/wp-content/uploads/2014/01/nuovo%20ricettario.pdf), Pluteus, edition dated 17 February 2011. The embedded TrueType subset is object 751. The extraction does **not** use Unicode character values or a lookup from font glyph IDs to letters. Use PDF ordinals 29–155, spans and character records in trace order. The script fixes bounds, font, orientation and size and consumes the glyph index only. Of 252,085 occurrences of 82 different indices, 42,291 zero-contour occurrences serve as separators. Break also at each span; do not remove numbers or punctuation by eye. The result is an extraction, not a diplomatic transcript.

Train on the 21,783 odd-page groups. Select the ten most frequent indices, breaking ties by ascending three-digit ID. Of 20,507 even-page groups, 2,292 types never occurred in training. Take the 88 types of length at least three consisting solely of the ten selected indices. No glyph shape, baseline or hidden true label was used for fitting. The sole geometric exception at input is deciding blank versus nonblank as specified above.

For an independent visual audit, lay out the ten outlines on one baseline without context, in ascending order of SHA256 of ASCII `C45-G|` followed by the three-digit ID (ID as tiebreak). Use object 751, the glyf coordinates at native relative sizes, and no frequency order. Record lowercase letters in display order, j→i, v→u, use * for a special letter, - for a symbol and ? if uncertain. The hash of these ten ASCII characters plus LF, agreed by three separate outline readings, was:

    804d3ea0d0ed8240c119a8264a056fd47eff49bf48f4c8742b41b11a786df33d

This receipt was fixed before scoring. Only the digest is distributed. For automatic verification, **after** fitting both models twice and checking the sorted optimum-set hashes, the replay checks if the L prediction in display order matches this independently established digest. It must abort on disagreement, not adopt a new answer. This is a post hoc checksum against the prior vote, not another blind assessment. Labels of all ten glyphs determine type correctness; the 88 types were not independently read as words.

## Reference corpora and scoring

* L: Latin *Canon*, [Arabic and Latin Corpus 0.4.0](https://doi.org/10.5281/zenodo.21065898), Hasse, Bornholdt, Büttner & Galynina (eds.). Books 1–3 supply pair counts, book 4 supplies 18,405 word types. Use the matching original ZIP.
* I: Maria Elena Ingianni (ed.), [Liber Serapionis aggregatus in medicinis simplicibus, Firenze, Biblioteca Medicea Laurenziana, Gaddiano 17](https://www.pluteus.it/wp-content/uploads/2013/10/serapione.pdf), Pluteus. Extract 254,943 tokens from the main-size text layer. Use the first 125,000 positions for pair counts and the next 75,000 for 6,681 dictionary types.
* See [Pluteus conditions](https://www.pluteus.it/testi/). Use the external editions with attribution for research; do not redistribute them. Neither source is the receiver. The two dictionaries differ in size and content, so this comparison does not isolate a language effect.

The models reuse C38-L and C42-I2. Normalize to 24 lowercase letters. Count directed adjacent pairs with word edges, with matrix N and margins R and C. Each pair has integer weight floor(64 log2((N[i,j]+1)^2 / ((R[i]+25)(C[j]+25)))). Maximize the total on odd-page groups over all ten-to-24 injections. Skip pairs touching unselected indices rather than bridging them. The two programs agree on 71,852 scored pair occurrences, both unique maxima and all held checks.

Require at least eight correct indices, half the eligible types correct, dictionary membership at least 15%, and upper rank (tail including ties + 1)/4,096 ≤ .005. For each of 4,095 reassignments of the same outputs the order is fixed by SHA256 of the indexed strings in the script. That rank is descriptive, not a probability that the letter table is correct. Both give 1/4,096; only L passes the combined screen.

## Reproduce offline

Python 3.12, NumPy 2.3, PyMuPDF 1.26.6 and fontTools. Supply external inputs; all source byte digests are checked. From this directory, with assertions enabled:

```sh
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B replay.py "$ALCORPUS_ZIP" "$SERAPIONE_PDF" "$RICETTARIO_PDF" | cmp proof.jsonl -
```

The first line groups [integer optimum, number of maxima, sorted table-list SHA] by reference. The second groups [dictionary size, eligible types, score rows, row digest, four checks, combined check]. Each score row contains dictionary hits, permutation sum, ties, upper tail including ties, permutation-sequence digest, correct letters, correct types. Only aggregate records and digests are stored, with compact sorted ASCII JSON and a terminal LF.
