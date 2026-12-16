# C41-Q / C47-D | Can an optimized dictionary fit transfer?

**A dictionary fit is not a prediction.** With the original 31-symbol Arabic normalization, not one of 18 manuscript branches admits a single injection capable of matching 15% of the eligible types to the fixed dictionary. After the specified 19-symbol reduction, three admit such a table. They are a subset of the branches already tested; no condition reaches the threshold on all three transcriptions. C47 follows **every** qualifying table from these three branches without changing its assignments.

**None of the eight branch-specific tables transfers.** Counting all solutions rather than only the first one matters: two of the nine pairs of ZL and IT reverse-direction tables even give the same output for each of their ten shared units. Yet each of the eight tables fails *all three* further checks separately. These are overlapping tests on one manuscript, not eight independent ciphers.

## Material and receiver split

Use just pure lowercase groups in P0 text. Train on faces with an odd B value in the ZL headers and test on the even ones. Never let a directed character pair cross a word. R uses individual ASCII characters, G combines ckh/cth/cph/cfh/ch/sh, P further combines iiin/iin/in/eee/ee (greedy in that order). A minus sign reverses the units of each word **after** segmentation. Choose the ten most frequent training units of each branch, breaking ties by ASCII. Test once per distinct held-out type absent in training that is at least three units long and uses only the selected ten units. Other types are outside the assessment, not decoded words.

Use [Arabic and Latin Corpus 0.4.0](https://doi.org/10.5281/zenodo.21065898), Hasse, Bornholdt, Büttner and Galynina (eds.). Use only the book divisions of these XML files in the original archive:

* Avic_Canon_ar: Ibn Sīnā’s *Canon*, book 4 for dictionary membership and book 5 for a known-answer control.
* Aver_Colliget_ar: Ibn Rushd’s *Colliget*, all seven books concatenated, for the second control.
* Rhaz_Alman_ar (C47 only): al-Rāzī's *Kitāb al-Manṣūrī fī al-ṭibb*, ed. Ḥāzim al-Bakrī al-Ṣiddīqī, Kuwait 1987, for an external lexicon.

The scripts check the archive and XML digests, take corrected readings, join line breaks explicitly marked as unbroken, drop notes, strip combining marks and the Arabic elongation character, and use logical Unicode order. A retains the 31 characters specified by the code; D groups characters using a fixed mechanical reduction inspired by [Al-Shaibani and Ahmad, fig. 4](https://aclanthology.org/2025.cl-2.5.pdf#page=9), including nonfinal rules for nūn, yāʾ and qāf. D is not a reconstruction of historical writing or the original authors' algorithm. Book 4 yields 23,876 A types or 20,957 D types. The external dictionary has 15,528 D types from 102,301 extracted tokens. Merging letters can merge different words. Membership does not imply a shared sense.

For controls, encode each normalized letter with y = (7x + 3) mod n in its own n-letter alphabet. Use even-numbered blocks of 256 words for training and odd for evaluation, starting at zero; do not reset the block index on transitions between books of the *Colliget*. Recompute the ten most frequent symbols and eligibility on the recoded sequence. These controls have known true inverses; they did not undergo a blind reconstruction in this test.

## C41-Q | Existence, not estimation

For each spelling of the held types h, collect all same-length dictionary entries with the same pattern of first occurrences. This is necessary and sufficient for that **individual** word to admit an injective letter mapping. A full table must work across all words in its branch. Choose a separate table in each branch, with the dictionary and h visible. Test whether the same table achieves at least ceil(3|h|/20) matches. One verified witness is sufficient for existence. On negative results prove coverage of all 31P10 = 160,945,136,352,000 or 19P10 = 335,221,286,400 injections in that branch.

Every partial injection gives a safe upper bound: count all h words still admitting any locally compatible output. It may overestimate a completion by ignoring conflicts among undecided letters. The implementation decrements that bound once, at the last compatible candidate’s removal. Parallel integer lanes evaluate possible extensions without borrowing. A pruned depth d in an n-letter alphabet covers (n-d)P(10-d) disjoint completions. Recomputing the weighted sum from the proof rows verifies that every negative branch is completely covered.

|Receiver|A witness|D witness|
|:--|--:|--:|
|Canon 5, known inverse|84/154|402/704|
|Colliget, known inverse|59/211|493/1,208|
|ZL P+|none|62/410|
|ZL P−|none|62/410|
|IT P−|none|69/456|
|All other manuscript branches|none|none|

The witnesses above are first solutions, **not** maxima. Both implementations agree on all 40 candidate signatures, the four controls, the three manuscript witnesses and the complete coverage of the 33 negative manuscript branches. Neither phase reuses the fitted keys from C40.

## C47-D | Joint transfer

For each surviving manuscript branch enumerate **all** injections meeting the D4 threshold and verify each by direct substitution, including ties. Count every pruned subtree and verify that the sum of excluded injections and enumerated witnesses is exactly 19P10. Repeat the enumeration and verify the complete sorted list digests before any transfer scores are calculated.

q contains the converse types: present in training but not in testing, using the same ten symbols and the same minimum length of three. Thus h and q are disjoint. q is not blind to top-ten selection; it was outside the dictionary objective but belongs to the side used to select symbols. Each branch requires at least 50 types on each side. For one and the same table compare h and q against book 4 and the new al-Rāzī lexicon. All four rates must independently reach 15%. Only the original inverse is tested on each positive control. Comparing the C47 manuscript branches against each other accounts for actual input identities rather than the frequency ranks. Having visited these three branches after C41, the follow-up cannot create an independent result on the whole manuscript.

|Branch|Types h / q|Tables|h → book 4|q → book 4|h → al-Rāzī|q → al-Rāzī|
|:--|--:|--:|--:|--:|--:|--:|
|Canon 5|704 / 719|1 known|402|399|359|335|
|Colliget|1,208 / 1,214|1 known|493|450|414|399|
|ZL P+|410 / 415|2|62|34–44|54|24–38|
|ZL P−|410 / 415|3|62|33–42|44–53|23–41|
|IT P−|456 / 476|3|69–71|45–57|49–56|33–52|

Ranges are extrema in each column. They need not be realized by the same table. The three IT scores in the fit column are 69, 69 and 71. The controls meet the 15% requirement in every column. On the manuscript, even taking the best table separately in each column, the three transfers do not. Agreement of assignments on the nine reverse-direction table pairs was 3, 3, 3, 4, 6, 6, 8, 10, 10 out of ten. No pair remains after applying the test.

Independent checking reproduced all three exhaustive key-set digests, the direct-substitution histograms, each ordered transfer signature including the controls, the pair counts and every decision. The distinction matters: cross-transcription stability on the selected words alone did not establish lexical validity.

## Reproduce offline

Use Python 3.12 with assertions enabled. Supply the three matching [transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw) in an external INPUTS directory as ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt. Supply the AlCorpus ZIP separately. These single-process runs include exact enumeration and may take considerable time. From this directory:

```sh
sha256sum -c SHA256SUMS
python3 -I -B existence.py "$INPUTS" "$ALCORPUS_ZIP" | cmp existence.json -
python3 -I -B transfer.py "$INPUTS" "$ALCORPUS_ZIP" | cmp transfer.jsonl -
```

The existence record holds, per branch: eligible count, threshold, nonempty local lists, total candidate pairs, local-list SHA, decision, witness count and table SHA if found, pruned weight, nodes and cuts at each depth, and an internal projection counter. The final object contains the joint edition decisions.

The first transfer line records the same five candidate fields, table count and digest, score-list digest, minimum and maximum score, number achieving the maximum, histogram and coverage receipt. The second line records per-table vector count and digest, minima, maxima, counts over threshold and the count and digest of surviving tables. Columns are [h→D4, q→D4, h→external, q→external, h→both, q→both]. The last two are descriptive, not conditions. The end of the line gives cross-edition shared letters and agreement histograms before/after the screen, and the combined decision. SHA256 signatures use compact, sorted ASCII JSON with a terminal LF. No source texts, candidate strings or individual keys are included.

These are finite tests with a specific normalization, fixed segmentation and exact dictionary threshold. They do not identify the manuscript language, its sounds, historical spelling or meaning.
