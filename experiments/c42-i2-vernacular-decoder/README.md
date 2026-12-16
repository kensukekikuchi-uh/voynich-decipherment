# C42-I2 | Does a medical lexicon distinguish Latin and Italian?

**The Italian decoder recovered all ten frequent letters of both recoded Italian texts. The Latin decoder also met the screening criteria on the Venetian collection.** Treating any such success as proof of language would have given a wrong answer even with known sources. On the Voynich tests the largest rates were 9/456 for the Italian model and 18/456 for Latin, neither close to the 15% screen. The second number is a replay of the earlier Latin result.

|Receiver, known language|Eligible new types|Italian model: letters / words / in dictionary|Latin model: letters / words / in dictionary|
|:--|--:|:--|:--|
|S, Tuscan vernacular|233|10 / 233 / 72|9 / 138 / 21|
|V, Venetian with some Latin|77|10 / 77 / 20|9 / 41 / 15|
|M, Latin|162|7 / 18 / 5|10 / 162 / 69|
|A5, Latin|295|0 / 0 / 5|10 / 295 / 186|

Correct letters are out of ten. Correct words are the eligible types restored to their known normalized plaintext, not necessarily present in the test dictionary. The last column within each triple measures exact dictionary membership whether correct or not. These are deliberately recoded controls with known answers, not historical ciphers. The two Italian controls are not language-pure, independent replications: S is a tail of the very text that supplies the model and dictionary; V is a separate work, with Latin material. This test does not establish what caused the cross-over.

## Sources and fixed extraction

* S: Maria Elena Ingianni (ed.), [Liber Serapionis aggregatus in medicinis simplicibus, Firenze, Biblioteca Medicea Laurenziana, Gaddiano 17](https://www.pluteus.it/wp-content/uploads/2013/10/serapione.pdf), Pluteus. See [publisher's terms](https://www.pluteus.it/testi/). Take main-size spans on PDF pages 2–764. The extractor checks 1497 in the colophon, but does not use this as a date for the Voynich material. The 254,943 extracted tokens include editorial structures such as headings; do not interpret this as an exact count of original words. Positions 0–124,999 train the pair model; positions 125,000–199,999 supply 6,681 dictionary entries; the remaining 54,943 form S. Empty normalized forms consume positions and are omitted from scoring.
* V: Claudia Lemme, [Il ricettario veneziano del ms MA 400 della Biblioteca Civica «A. Mai» di Bergamo (cc. 66r–98v)](https://edizionicafoscari.unive.it/media/pdf/article/quaderni-veneti/2024/1/art-10.30687-QV-1724-188X-2024-01-003.pdf), Quaderni Veneti 13, 2024, pp. 31–70, CC BY 4.0. Take the text size in section 5.2, printed pp. 43–66. Confirm the 66 face markers and all 112 numbered items in order, include the preface. Total 7,226 tokens.
* For both Italian sources use lowercase, NFKD, retain ASCII a–z only, v→u and j→i. Use the external editions with attribution for research, not for redistribution. The numerical implementations share this extraction method; matching results do not independently attest the editions or re-read the manuscripts.
* Training text for the letter model: books 1–3 of the Latin *Canon* in [Arabic and Latin Corpus 0.4.0](https://doi.org/10.5281/zenodo.21065898) (Hasse, Bornholdt, Büttner & Galynina, eds.; the XML header identifies the Latin witness as Venice 1507). Dictionary: 18,405 distinct normalized words of book 4. The replay fixes the XML treatment of corrected readings, notes and line joins, removes combining marks, normalizes j/v and expands the two specified ligatures. The recoded controls are the [Macer text](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json) (odd vs even chapters) and Latin *Canon* book 5 (alternating 256-word blocks). Both use an invertible affine alphabet permutation kept out of key estimation.

## Method

Use just pure lowercase groups in P0 text. Train on faces with an odd B value in the ZL headers and test on the even ones. Never let a directed character pair cross a word. R uses individual ASCII characters, G combines ckh/cth/cph/cfh/ch/sh, P further combines iiin/iin/in/eee/ee (greedy in that order). A minus sign reverses the units of each word **after** segmentation. Choose the ten most frequent training units of each branch, breaking ties by ASCII. Test once per distinct held-out type absent in training that is at least three units long and uses only the selected ten units. Other types are outside the assessment, not decoded words.

Each of the two new reference texts is separately recoded by the same alphabet permutation as the Latin controls, y = (7x+3) mod 24. Split each after recoding into alternating consecutive 256-token blocks, even-numbered blocks for training, odd for evaluation, starting at zero. For each of two language models and 22 receiver streams the script fits an unknown injective letter key, covering 24P10 possibilities. It does not consume known answers or compare against the evaluation dictionary in this step. For the reference-language training matrix N of adjacent counts with word edges, score a mapped pair i,j by floor(64 log2((N[i,j]+1)^2 / ((row[i]+25)(column[j]+25)))). Maximize the sum over all mapped adjacent pairs in the receiver's training data. Unknown units do not become joins. Integer bounds preserve all tied maxima. Fit twice, compare the sorted key-set signatures, then use the held types.

For each optimum require ≥50 eligible types, ≥15% dictionary hits and an adjusted upper rank of ≤.005 among 4,095 deterministic reassignments of its ten outputs, including ties and adding one to both numerator and denominator. Rank is a diagnostic, not a historical probability. A matched control must also have ≥8 correct letters and ≥50% correct words. Require both matched positives and neither contrast control to pass the membership/rank screen. Italian passed; Latin failed on V. A manuscript flag needs a discriminating model, all three editions under the same units and orientation to pass, and at least eight shared assignments consistent across each pair. No individual manuscript stream passed either model. This does not test languages in general, other spellings, alternate keys, or translation.

Two independent solvers agreed on the 22 input records and four reference matrix digests, all 44 optimum sets, their held scores with permutation digests, 36 edition comparisons and all decisions. The previously tested 20 Latin rows were verified, not counted again.

## Reproduce offline

Use Python 3.12 and NumPy 2.3 and PyMuPDF 1.26.6 with assertions enabled. Supply the three matching [transcription files](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) in an external directory with paths ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt. Supply the external Macer JSON and the original alcorpus_0.4.0.zip separately. All file and normalized textual digests are checked. Run from this directory; there are no network calls, corpus files, recovered keys, or image files in this packet. The last two arguments name the external Lemme and Ingianni PDFs above.

```sh
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B replay.py "$INPUTS" "$MACER_JSON" "$ALCORPUS_ZIP" "$LEMME_PDF" "$INGIANNI_PDF" | cmp proof.jsonl -
```

Line 1: model and branch → [integer optimum, number of solutions, SHA256 of sorted solution list]. Line 2: membership records, permutation signature, control and joint decisions. In each record lo and hi bound [hits, sum over permutations, ties, permutations at least as good, correctly recovered letters, correctly recovered types]. Unknown truth is null, never an assigned zero. Digests use compact sorted ASCII JSON followed by LF, except for explicitly defined file and extraction digests in the script.
