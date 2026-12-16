# C57-C | Reading a known multi-symbol cipher in pages withheld from training

**This is a positive control on the Copiale cipher, not a reading of the Voynich manuscript.** With a supplied set of likely separators, the solver recovered a long, order-preserving sequence of exact word matches to the published German on other pages. It had no individual cipher-letter values. It did use the language of the same document and plain text from other pages of that document.

|Source of anonymous tokens|Training types, then selected|Held group|Eligible|Predicted|In-order matches|
|:---|---:|:---|---:|---:|---:|
|A: one symbol per letter|26 → 26|All|4,283|4,283|4,283|
|A| |New|1,093|1,093|1,093|
|B: two aliases per letter|52 → 48|All|4,283|4,261|4,261|
|B| |New|2,435|2,416|2,416|
|C: historical cipher|65 → 48|All|3,173|2,955|2,020 (68.4%)|
|C| |New|1,694|1,503|880 (58.5%)|

“New” is a **cipher spelling** absent from the training ciphertext. The same plain word can recur under different spellings and was not excluded from the reference. The percentages condition on a prediction being possible. Including unpredicted eligible words, the C proportions are 63.7% and 51.9%. Neither number measures accuracy across all words of the source. The historical cipher was not aligned character-for-character. For both constructed controls all selected symbol values were correct, and all predicted words were exactly correct in their actual positions. The three branches share a document and are not independent texts.

## Data and roles

Use Stockholm University's [Copiale project](https://www.su.se/english/research/research-catalogue/research-projects/d/decipherment-of-historical-manuscripts/the-copiale-cipher): [cipher](https://www.su.se/download/18.4347052c19c47d1ff802df4/1771944422949/copiale-transcription%20%281%29.txt) and [deciphered German](https://www.su.se/download/18.4347052c19c47d1ff802df0/1771943955387/copiale-deciphered.txt). Input byte lengths and digests are checked by the script. The separator convention is informed by the key figures in [Knight, Megyesi & Schaefer (2011)](https://aclanthology.org/W11-1202.pdf) and the positional checks in C53–C54. A role label does not disambiguate a symbol at every occurrence.

1. Pair the two transcriptions by page and line after removing comment and empty lines. This gives 105 pages and 1,769 paired lines. For page p, take (p−1) modulo three: 0 for the German reference (4,478 words), 1 to learn the anonymous mapping, 2 to assess it. Lowercase German, turn ß into ss and long s into s, use NFKD, remove combining marks and take lowercase ASCII letter runs.
2. In C, only count nonempty groups enclosed on both sides by a designated separator **within one line**, with no ineligible token inside. Exclude both bare edges. Use 22 of the 26 single lowercase letters (not d,g,j,z) and the five designated variants. Include ambiguous f. A symbol inside must consist of lowercase letters with at most two terminal full stops. In A and B use the full German word list on the target pages, converted to anonymous integers. B chooses between two aliases by the low bit of the first byte of SHA-256 on C57B|page|line|word|letter, one-based throughout. The estimating function sees counts, not character names or truth.
3. Take up to 48 training symbols by descending frequency, ties by first appearance. Count directed pairs within each word including start and end; omit edges touching an out-of-set symbol, never close the hole. Reference N is the corresponding 27 by 27 array for 26 letters plus one boundary in each direction. Its integer field is floor(64 log₂((Nᵢⱼ+1)²/((rowᵢ+27)(columnⱼ+27)))). Allow arbitrary many-to-one letter outputs. The quantity maximized locally is the sum of mapped pair fields minus a merger penalty ΣF(mₐ) − ΣF(nᵢ), where nᵢ is a selected symbol count and mₐ the sum of counts assigned to a letter. F(n) sums floor(128 log₂ r) for r from 1 to n. All these floors use integer powers and comparisons.
4. Use 64 deterministic restarts. SHAKE256 on C57C| plus the single branch letter generates an initial byte per restart and symbol (modulo 26), then bytes indexed by sweep, visit order, restart and candidate. Sweep through symbols forward and backward alternately. Replace one output at a time by the exact best among 26 choices, ties to the lowest letter. In sweeps e=0…31 add floor(byte·8·(32−e)·nᵢ/256) to each trial score only. The last 16 sweeps have no perturbation. Among initial and 48 end-of-sweep states, take the best unperturbed score, then lexicographically first. This is **not** an upper bound or a global-optimality guarantee.
5. Seal predictions for complete held words of two or more selected symbols. Rebuild the full search history and predictions before consulting held German for scoring. Count matches by word-level longest common subsequence (LCS) within each corresponding line, not by independent dictionary hits. This permits skips on either side, but not reuse of the same position within a line. Compare against every cyclic shift of the German lines within each page. Convolve page distributions with exact integers, retaining ties and including zero rotation. In all six comparisons only the unshifted configuration attained the observed count among 3,032,284,064,792,450,685,257,353,476,270,645,766,520,832 configurations. This is a conditional ranking, not an unconditional probability for a language or decipherment.

The registered thresholds for each group were at least 300 predictions, coverage at least one half, LCS fraction at least 30% for All and 10% for New, inclusive upper fraction at most .001, and positive observed-minus-expected count after removing any one page. A and B also required at least 80% of selected letter values and 70% of all covered words exactly right. All three branches passed. Both implementations agreed on the 9,408-state search history signatures, predictions and all six evaluations (independent comparison digest db1af74836a68ab45d1cc47cebd04c7a6a3fab3a419e8a9c34dfb7b7e4240d19).

## Offline reproduction

Run with Python 3.12 and NumPy 2.3, assertions on. Put the two source paths in COPIALE and GERMAN. The project preserves no source text, mappings, individual predictions or keyed rows.

```sh
sha256sum -c SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I -B replay.py "$COPIALE" "$GERMAN" | cmp summary.jsonl -
```

The lines are positions and synthetic checks, search/forecast, and held evaluation; the combined digest is 4ec6ca48a9179156ca7520084ee22d1298a20064ae4b45f4658bc2a27cdadf73. A held row contains the number of correct letter values (null for C), the All and New arrays, and overall decision. Each array gives eligible, predicted, known exactly correct or null, LCS, rotation upper numerator and denominator, least leave-one-page advantage numerator and denominator, page and distribution digests, and pass flag. The test uses existing published material, not a newly discovered historical witness.