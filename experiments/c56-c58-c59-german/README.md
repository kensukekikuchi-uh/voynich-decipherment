# C56-G / C58-G / C59-T | German references and two different tests

**The strongest manuscript result was 40 distinct dictionary words for 2,521 eligible input types (1.59%).** None of the 36 MS 408 trials reached the registered 15%. On a known historical cipher, with its separator inventory supplied, an external German novel was enough to recover many words in order. That is a separate positive control. Neither result identifies the language of MS 408.

## Sources

* M: [Promptuarium medicinae](https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm), Magdeburg, 1483; Middle Low German. Use the Giessen-hosted transcription associated with the Seidensticker edition (1990) for personal, scholarly, noncommercial work only, keeping its header intact. HTML wrappers differ; the reader checks the complete preformatted block **including** the notice, then the lines and their original labels. There are 11,342 lines and 65,051 word positions on leaves 1–72. M is not Macer.
* G: [Grimmelshausen, Simplicissimus](https://hdl.handle.net/21.11113/4gssq.0), 1669, via the Borcherdt edition of 1921. [TextGrid TEI](https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data); [record](https://textgridrep.de/browse/4gss0.0) under CC BY 4.0, TEI referring to CC BY 3.0. Count 751 paragraphs across six books, 190,608 word positions. Neither the edition nor the language is treated as contemporary with the manuscript.

Use normalized letter sequences and keep unusable words as null positions. The split is M leaves 1–36 / 37–54 / 55–72 and G books I–III / IV–V / VI. The three blocks have 32,187 / 16,504 / 16,360 and 92,845 / 59,483 / 38,280 positions. G's final block includes two null positions. Both readers pin the entire sequence per block and do not use the second and third blocks to select the reference model.

* [Three MS 408 transcriptions](https://github.com/tobrien6/voynich-manuscript-research/tree/7e90e9c7859c07f55db4b62c1afc4e69b07b8460/data/raw): arrange ZL3b-n.txt, structure/IT2a-n.txt and calendar/RF1b-er.txt under INPUTS. The three files are different readings of one manuscript. The P0 selection retains unambiguous lowercase words. R uses individual letters, G groups the specified compound symbols, and P additionally groups the listed recurrent suffix-like strings. Each is evaluated in the given and reversed order of units within a word; neither direction is asserted to be historical.

Use Stockholm University's [Copiale project](https://www.su.se/english/research/research-catalogue/research-projects/d/decipherment-of-historical-manuscripts/the-copiale-cipher): [cipher](https://www.su.se/download/18.4347052c19c47d1ff802df4/1771944422949/copiale-transcription%20%281%29.txt) and [deciphered German](https://www.su.se/download/18.4347052c19c47d1ff802df0/1771943955387/copiale-deciphered.txt). Input byte lengths and digests are checked by the script. The separator convention is informed by the key figures in [Knight, Megyesi & Schaefer (2011)](https://aclanthology.org/W11-1202.pdf) and the positional checks in C53–C54. A role label does not disambiguate a symbol at every occurrence.

## A shared mapping search

Use beginning and end symbols and a 26-letter output alphabet. Retain at most the 48 most frequent inputs, with ties decided by first occurrence in training, and skip edges touching a dropped symbol without closing the gap. Compute the directed pair score from the reference as floor(64 log2 ((count+1)^2 / ((row total+27)(column total+27)))). Use the integer score for the observed training edges and subtract the merger cost: within each output letter, charge f(total frequency) minus the sum of f(input frequency), with f(n) the sum of floor(128 log2 j) for j from 1 to n. Multiple input types may take the same value. The exact deterministic restart schedule, hashing and tie-breaking appear in the supplied offline readers. Each fit uses 64 starts and 48 sweeps. They store digests for every checkpoint including initialization. This is not proof of a global optimum. Reproduce every fit and prediction before comparing against the reserved dictionary or German lines.

## C58-G: dictionary transfer

Build a model from block 1, reserve block 2 as a vocabulary, and construct two inputs from block 3 in alternating 256-position groups, including nulls in the numbering. A is a one-to-one control and B assigns two possible aliases per letter. Learn from even-indexed groups and test on odd-indexed groups, indices starting at zero. On MS 408, use the odd and even B groups from the ZL header for training and testing respectively. Eligible test types are absent from training, in the selected inventory, and at least three units long. Count distinct dictionary outputs, not repeated matches or synonymous encodings of the same output.

|Model / target|One-to-one|Two aliases|Selected values correct|
|:---|---:|---:|:---|
|M / M|282/930|907/3,471|26/26; 48/48|
|G / G|947/2,707|2,531/8,762|26/26; 48/48|
|M / G|21/2,707|107/8,762|14/26; 29/48|
|G / M|49/930|104/3,471|15/26; 26/48|

All four within-work controls recovered all eligible spellings. All four across-work controls failed; even their true mappings gave only 0.81–4.95% distinct dictionary matches. Vocabulary shift limits the test's scope. The external-model screen requires at least 100 eligible types, at least 15% distinct hits, and at most .005 in an inclusive reassignment tail with a +1 correction over 1,023 fixed permutations. MS 408 passed the rank condition alone in **31/36** trials. For the strongest proportion, G / RF P+, 42 inputs hit 40 different outputs, with no permutation reaching 40. The required absolute proportion still failed. For each reference, both within-work controls must reach the dictionary screen and recover ≥80% of selected values and ≥50% of eligible words. Joint manuscript acceptance additionally requires three passing editions and ≥80% and at least ten equal values among the shared input symbols in every edition pair. No edition-spanning condition passed (0/12). These editions are not independent replications. The independent check agreed on 1,496 shared fields, all 36 edition-pair comparisons and 12 joint decisions (comparison SHA-256 28cf260dac4f43fa2eba96a667a4b6643de56109eb3657b1502b3911837c3047).

## C59-T: same-line transfer on Copiale

Use the C57-C page split, fixed separators and training/test positions. Do **not** use the published German from page group 0 as a reference. Estimate from group 1 with only M or G block 1 as linguistic evidence. German on the target pages is used to construct artificial inputs and later to score the reserved group 2. The real-cipher input uses the original transcription and designated separator classes. “New” excludes cipher spellings seen in training, not necessarily plaintext already seen under another spelling.

|External model|Real cipher: matched / predicted|New: matched / predicted|A and B correct values|All three tests|
|:---|---:|---:|:---|:---|
|M|436/2,955|84/1,503|13/26; 27/48|Fail|
|G|1,958/2,955|851/1,503|24/26; 45/48|Pass|

The matched counts are longest common subsequences of words, confined to the corresponding original line. Skips are allowed. Eligible counts before filtering by the selected inventory are 3,173 and 1,694. The comparisons cover every cyclic rotation of the German lines within each test page, with exact integer convolution across pages. Rotation rank alone would not have established enough matches under M. G passed both the amount and rank tests, and its synthetic A/B predictions got 4,167/4,283 and 4,150/4,261 words exactly right at their original positions. The C57-C criteria are unchanged: at least 300 predictions and 50% coverage in each group, in-order matches at least 30% (All) and 10% (New), an inclusive rotation tail at most .001 and positive advantage after omitting any page. Both known controls additionally require at least 80% selected values and 70% of All predicted words exactly correct at the original positions. No literal translation or per-symbol historical key is inferred. Independent comparison: 175af46f83ba7b0a8fa39f4e87e1462c83ac9ec75c0011fed486df4f205de8af.

## Offline replay

Bash, Python 3.12 with NumPy 2.3, assertions enabled. Supply the indicated source paths. The offline scripts make no external requests. No source transcriptions, per-token predictions or individual mappings are included in the audit outputs.

```sh
sha256sum -c SHA256SUMS
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I -B replay58.py "$INPUTS" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" | cmp <(cat input58.json fit58.json transfer58.json) -
python3 -I -B replay59.py "$COPIALE" "$GERMAN" "$PROMPTUARIUM_HTML" "$TEXTGRID_TEI" | cmp summary59.jsonl -
```

For C58 use the three files in order: input checks, training and reserved comparison. Concatenation SHA-256 237f009045d7480a125ca8ad51cae85a04382858b57364527e28f7a7bbc14271. C59 has the same three lines in one file: 51756ec0a0a82dd7c0f2b09adcbb9d1c78b98f2c9da8efd254556369a638d529. Each JSON is compact, sorted by key and LF terminated. C58 evaluation gives two dictionaries: [dictionary size, digest, eligible, input hits, distinct hits, total permuted hits, ties, inclusive upper count, permutation digest, known symbol matches, known word matches, distinct hits using the true mapping, transfer flag, truth flag, joint flag]; then [edition-pair common and equal counts, component flags, joint decision]. C59 evaluation gives [known symbol matches or null, [All, New], pass flag]. Its rows give eligible, predicted, exact matches or null, in-order count, inclusive upper numerator, denominator, leave-one-page minimum numerator and denominator, shifts digest, distribution digest and pass flag.
