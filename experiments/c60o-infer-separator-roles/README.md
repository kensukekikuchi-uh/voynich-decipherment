# C60-O | Inferring the separators as well as the cipher letters

The historical test **did not pass the full registered criterion**, even though it retained many recognizable words. This is a calibration on Copiale, not a claim about MS 408.

I withheld the separator inventory during learning and prediction. Of 27 reference types present in the selected inventory, the solver classified 20 as separators, all 20 in the reference. This is one type short of 75% recall (20/27 = 74.07%). By occurrence 3,787 of 4,326 were covered and all 3,787 predicted occurrences used a reference type. These labels refer to the published *roles*, not a verified character-by-character alignment.

|Input|All predictions|Matched in order|New spellings predicted|Matched in order|Full pass|
|:---|---:|---:|---:|---:|:---|
|One-to-one control|3,143|3,143|798|798|Yes|
|Multiple aliases control|3,142|3,142|1,762|1,762|Yes|
|Historical cipher|2,764|1,720|1,626|813|No|

Matching permits skips in the predicted sequence and published German, but stays on the same line and uses positions in increasing order. The historical proportions, 62.2% and 50%, are not accuracy over the full document. The controls recovered 27/27 and 77/77 selected values. The separation test changes which words count as eligible: these percentages are not a paired contrast to C57-C. The reference here still comes from other pages of the same document.

## Inputs and checks

Use Stockholm University's [Copiale project](https://www.su.se/english/research/research-catalogue/research-projects/d/decipherment-of-historical-manuscripts/the-copiale-cipher): [cipher](https://www.su.se/download/18.4347052c19c47d1ff802df4/1771944422949/copiale-transcription%20%281%29.txt) and [deciphered German](https://www.su.se/download/18.4347052c19c47d1ff802df0/1771943955387/copiale-deciphered.txt). Input byte lengths and digests are checked by the script. The separator convention is informed by the key figures in [Knight, Megyesi & Schaefer (2011)](https://aclanthology.org/W11-1202.pdf) and the positional checks in C53–C54. A role label does not disambiguate a symbol at every occurrence.

The script aligns all 1,769 rows from 105 pages. Split by (page number minus one) modulo 3. Use the German on split 0 as the reference for character transitions with a 27th character between words. Use split 1 to infer one of those 27 outputs per selected input type. Split 2 is for forecasts. In constructing the two positive controls only, German on splits 1 and 2 also supplies the words to encipher. For historical text, retain runs of the declared transcription alphabet, respecting gaps. Do not provide any separator types to the search.

Rank input types by training frequency then first occurrence. Keep at most 96, without collapsing over dropped symbols. Fit the integer transition score with the alias penalty and all 64 deterministic starts, 48 sweeps, alternating update order. Record the entire history digest, not a claim of a global maximum. Use the same table to identify words delimited on both sides by predicted spaces; require length at least two. A symbol outside the inventory invalidates its containing interval. “New” excludes pre-translation symbol sequences found inside predicted training boundaries. Reproduce the table and forecasts before checking German or class labels.

For each predicted row, compare the length of the longest common subsequence of exact words to the published German. Rank the sum among every combination of cyclic line shifts within the 35 evaluation pages. All six comparisons had only one arrangement reaching the observed count, with a positive observed-minus-mean difference after omitting any single page. This is a conditional test, not a posterior probability of decipherment. All requires at least 1,500 predictions and 30% matches; New requires 600 and 10%. Both need a tie-inclusive upper fraction at most .001 and positive differences on all page omissions. Require separator precision and recall each at least 75%, both for types and occurrences, plus at least 80% of known control values. All three branches must pass. The independent implementation agreed on positions, selected and all-history digests, all six forecasts and both classification and alignment decisions. Comparison digest: 0de6affb170c0fa19bb0265e9adb60ed0382e1038423ed4361b6d6e25bf050ee.

## Offline replay

With Python 3.12 and NumPy 2.3, assertions enabled, point COPIALE and GERMAN at the original files. The script uses no network, and records neither the original nor per-word predictions or symbol mappings.

```sh
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B replay.py "$COPIALE" "$GERMAN" | cmp summary.jsonl -
```

The three lines contain input checks, fits and predictions, and evaluation. The last line contains [correct symbol count or null, separator types, separator occurrences, [All, New], decision] by branch. Both separator fields give [intersection, predicted, reference]. Each evaluation contains [predicted count, matched count, inclusive upper numerator, denominator, minimum page-omission difference numerator, denominator, shifts digest, distribution digest, decision]. Combined SHA-256: bccca59fd1689b1a74feb38fe9406bf20a044a50b15d2cc9b3df3ecdc75c2c13.
